#!/usr/bin/env python3
"""Read-only PPTX inventory; optional byte-preserving media extraction. Python 3.10+."""
import argparse
import hashlib
import json
import posixpath
import sys
import zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship'


def safe_zip(z):
    entries = z.infolist()
    if len(entries) > 20000 or sum(i.file_size for i in entries) > 512 * 1024 * 1024:
        raise ValueError('Package exceeds inventory safety limits (20,000 entries / 512 MiB).')
    names = set()
    for i in entries:
        path = PurePosixPath(i.filename)
        if (path.is_absolute() or '..' in path.parts or '\\' in i.filename
                or ':' in i.filename or i.filename in names):
            raise ValueError('Unsafe or duplicate ZIP entry: ' + i.filename)
        names.add(i.filename)
        if i.file_size > 128 * 1024 * 1024:
            raise ValueError('Single entry exceeds 128 MiB: ' + i.filename)


def xml(z, name):
    raw = z.read(name)
    if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError('DTD/entity declarations are not accepted: ' + name)
    return ET.fromstring(raw)


def relationships(z, part):
    path = posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')
    if path not in z.namelist():
        return {}
    result = {}
    for r in xml(z, path).findall(REL):
        target = r.get('Target', '')
        external = r.get('TargetMode') == 'External'
        if not external:
            target = (target.lstrip('/') if target.startswith('/') else
                      posixpath.normpath(posixpath.join(posixpath.dirname(part), target)))
            if '..' in PurePosixPath(target).parts or '\\' in target:
                raise ValueError('Relationship escapes package: ' + target)
        result[r.get('Id')] = {'target': target, 'external': external, 'type': r.get('Type', '')}
    return result


def inventory(source, extract_to=None):
    with zipfile.ZipFile(source) as z:
        safe_zip(z)
        presentation = xml(z, 'ppt/presentation.xml')
        rels = relationships(z, 'ppt/presentation.xml')
        dims = presentation.find('p:sldSz', NS)
        slides = []
        for sid in presentation.findall('p:sldIdLst/p:sldId', NS):
            rel = rels[sid.get('{'+NS['r']+'}id')]
            if rel['external']:
                raise ValueError('External slide relationship is unsupported.')
            part = rel['target']
            tree = xml(z, part)
            slide_rels = relationships(z, part)
            objects = []
            for el in tree.iter():
                kind = el.tag.split('}')[-1]
                if el.tag not in {f'{{{NS["p"]}}}{t}' for t in ('sp', 'pic', 'graphicFrame', 'cxnSp')}:
                    continue
                cn = el.find('.//p:cNvPr', NS)
                xf = el.find('.//a:xfrm', NS)
                if xf is None:
                    xf = el.find('p:xfrm', NS)
                geometry = None
                if xf is not None:
                    off, ext = xf.find('a:off', NS), xf.find('a:ext', NS)
                    geometry = {'offset': dict(off.attrib) if off is not None else None,
                                'extent': dict(ext.attrib) if ext is not None else None,
                                'transform': dict(xf.attrib), 'units': 'local EMU; group transforms not resolved'}
                pics = []
                for blip in el.findall('.//a:blip', NS):
                    rid = blip.get('{'+NS['r']+'}embed') or blip.get('{'+NS['r']+'}link')
                    pics.append({'relationshipId': rid, **slide_rels.get(rid, {})})
                crop = el.find('.//a:srcRect', NS)
                objects.append({'type': kind, 'name': cn.get('name') if cn is not None else '',
                                'text': '\n'.join(''.join(t.text or '' for t in p.findall('.//a:t', NS))
                                          for p in el.findall('.//a:p', NS)),
                                'geometry': geometry, 'pictures': pics,
                                'crop': dict(crop.attrib) if crop is not None else None})
            slides.append({'number': len(slides)+1, 'part': part, 'objects': objects,
                           'relationships': slide_rels})
        media = []
        for name in sorted(z.namelist()):
            if name.startswith('ppt/media/') and not name.endswith('/'):
                data = z.read(name)
                media.append({'part': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
        notes = [n for n in z.namelist() if n.startswith('ppt/notesSlides/') and n.endswith('.xml') and '/_rels/' not in n]
        note_refs = [r['target'] for s in slides for r in s['relationships'].values()
                     if r['type'].endswith('/notesSlide')]
        result = {'sourceName': Path(source).name,
                  'slideSizeEmu': dict(dims.attrib) if dims is not None else None,
                  'slides': slides, 'media': media, 'notesParts': notes, 'notesReferences': note_refs,
                  'limitations': 'Structural inventory, not visual QA. Inherited/background/chart/SmartArt content and group global coordinates may be incomplete.'}
        if extract_to is not None:
            dest = Path(extract_to)
            if dest.exists():
                raise ValueError('Extraction destination already exists; choose a new directory.')
            dest.mkdir(parents=True)
            for item in media:
                relative = PurePosixPath(item['part']).relative_to('ppt/media')
                target = dest.joinpath(*relative.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(item['part']))
        return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pptx', type=Path)
    ap.add_argument('--extract-to', type=Path)
    ap.add_argument('--require-no-notes', action='store_true')
    args = ap.parse_args()
    try:
        data = inventory(args.pptx, args.extract_to)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 2 if args.require_no_notes and (data['notesParts'] or data['notesReferences']) else 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        print('Inventory failed: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
