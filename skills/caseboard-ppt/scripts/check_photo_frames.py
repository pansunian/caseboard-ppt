"""Audit declared top-level photo objects without altering the deck or images."""
import argparse
import hashlib
import io
import json
import posixpath
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'


def check(deck, manifest):
    manifest = Path(manifest)
    items = json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(items, list) or not items:
        raise ValueError('Expected a nonempty photo list')
    results, seen = [], set()
    with zipfile.ZipFile(deck) as z:
        size = ET.fromstring(z.read('ppt/presentation.xml')).find('./{*}sldSz')
        sw, sh = (int(size.get(k)) for k in ('cx', 'cy'))
        planes = {}
        for item in items:
            page, name = item['slide'], item['name']
            role = item['role']
            if (type(page) is not int or page < 1 or not name or
                    role not in ('hero', 'support') or (page, name) in seen):
                raise ValueError('Invalid or duplicate photo entry')
            backdrop = item.get('backdrop', False)
            if type(backdrop) is not bool or (backdrop and role != 'hero'):
                raise ValueError('Only a hero can be declared a backdrop')
            seen.add((page, name))
            slide = ET.fromstring(z.read(f'ppt/slides/slide{page}.xml'))
            pics = [p for p in slide.findall('./{*}cSld/{*}spTree/{*}pic')
                    if p.find('./{*}nvPicPr/{*}cNvPr').get('name') == name]
            if len(pics) != 1:
                raise ValueError(f'Expected one top-level image on slide {page}: {name}')
            pic = pics[0]
            order = list(slide.find('./{*}cSld/{*}spTree')).index(pic)
            planes[page, name] = (order, backdrop)
            fill = pic.find('./{*}blipFill')
            blip = fill.find('./{*}blip')
            rels = ET.fromstring(z.read(f'ppt/slides/_rels/slide{page}.xml.rels'))
            targets = [r.get('Target') for r in rels if r.get('Id') == blip.get(REL)
                       and r.get('TargetMode') != 'External' and r.get('Type','').endswith('/image')]
            if len(targets) != 1:
                raise ValueError('Expected embedded image')
            media = posixpath.normpath(posixpath.join('ppt/slides', targets[0])).lstrip('/')
            content = z.read(media)
            raw = (manifest.parent / item['source']).read_bytes()
            errors = []
            if content != raw:
                errors.append('different_source')
            with Image.open(io.BytesIO(content)) as im:
                w, h = im.size
                if im.convert('RGBA').getchannel('A').getextrema()[0] != 255:
                    errors.append('transparent_pixels')
            prop = pic.find('./{*}spPr')
            geom = prop.find('./{*}prstGeom')
            xf = prop.find('./{*}xfrm')
            if geom is None or geom.get('prst') != 'rect' or int(xf.get('rot',0)):
                errors.append('non_rectangular_or_rotated')
            if (any(not e.tag.endswith('}extLst') for e in blip)
                    or prop.find('./{*}effectDag') is not None
                    or len(prop.findall('./{*}effectLst/*')) or fill.find('./{*}tile') is not None):
                errors.append('picture_effect')
            x,y = [int(xf.find('./{*}off').get(k)) for k in ('x','y')]
            dx,dy = [int(xf.find('./{*}ext').get(k)) for k in ('cx','cy')]
            c = fill.find('./{*}srcRect')
            l,t,r,b = [int(c.get(k,0)) if c is not None else 0 for k in 'ltrb']
            if min(l,t,r,b)<0 or l+r>=100000 or t+b>=100000 or min(dx,dy)<=0:
                errors.append('invalid_crop')
            elif abs((w*(100000-l-r)*dy)/(h*(100000-t-b)*dx)-1) > .003:
                errors.append('distorted_aspect')
            if backdrop and (x>2 or y>2 or x+dx<sw-2 or y+dy<sh-2):
                errors.append('backdrop_not_full_slide')
            if role == 'support' and (x < -2 or y < -2 or x+dx>sw+2 or y+dy>sh+2):
                errors.append('support_outside_slide')
            overlays = []
            for old in results:
                if old['slide'] != page:
                    continue
                a,v,u,q = old['box_emu']
                if min(x+dx,a+u)>max(x,a) and min(y+dy,v+q)>max(y,v):
                    prev_order, prev_bg = planes[page, old['name']]
                    if prev_bg and role == 'support' and prev_order < order:
                        old['review_overlays'].append(name)
                    elif backdrop and old['role'] == 'support' and order < prev_order:
                        overlays.append(old['name'])
                    else:
                        errors.append('overlaps:'+old['name'])
            results.append(dict(slide=page, name=name, role=role, media=media,
                                sha256=hashlib.sha256(content).hexdigest(), size=[w,h],
                                box_emu=[x,y,dx,dy], crop=[l,t,r,b], review_overlays=overlays, issues=errors))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck')
    parser.add_argument('manifest')
    args = parser.parse_args()
    try:
        rows = check(args.deck, args.manifest)
    except (ValueError, KeyError, OSError, AttributeError, TypeError, ET.ParseError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    raise SystemExit(int(any(row['issues'] for row in rows)))
