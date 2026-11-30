#!/usr/bin/env python3
"""Repository release checks; not official certification or visual QA."""
import argparse
import re
import sys
import json
from xml.etree import ElementTree as ET
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'skills'/'caseboard-ppt'


def validate(root=SKILL):
    root=Path(root).resolve()
    errors=[]
    text=(root/'SKILL.md').read_text(encoding='utf-8')
    match=re.match(r'^---\n(.*?)\n---(?:\n|$)',text,re.S)
    if not match:
        return ['Missing YAML frontmatter']
    fm=yaml.safe_load(match.group(1))
    if not isinstance(fm,dict):
        return ['Frontmatter must be a mapping']
    allowed={'name','description','license','compatibility','metadata','allowed-tools'}
    if set(fm)-allowed:
        errors.append('Unknown standard frontmatter fields: '+str(set(fm)-allowed))
    name=fm.get('name','')
    if not isinstance(name,str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',name) or len(name)>64 or name!=root.name:
        errors.append('Invalid name or folder mismatch')
    desc=fm.get('description')
    if not isinstance(desc,str) or not 1<=len(desc)<=1024:
        errors.append('Invalid description')
    if 'compatibility' in fm and (not isinstance(fm['compatibility'],str) or not 1<=len(fm['compatibility'])<=500):
        errors.append('Invalid compatibility')
    if 'metadata' in fm and (not isinstance(fm['metadata'],dict) or
        any(not isinstance(k,str) or not isinstance(v,str) for k,v in fm['metadata'].items())):
        errors.append('Metadata keys/values must be strings')
    if len(text.splitlines())>500:
        errors.append('SKILL.md exceeds project limit of 500 lines')
    for p in root.rglob('*'):
        if p.is_symlink():
            errors.append('Symlink is not distributable: '+str(p.relative_to(root)))
        if not p.is_file():
            continue
        if p.suffix in ('.md','.yaml','.py','.json','.txt','.svg'):
            content=p.read_text(encoding='utf-8')
            if re.search(r'/Users/|/home/[^/\s]+/|[A-Z]:\\Users\\',content):
                errors.append('Personal absolute path in '+str(p.relative_to(root)))
            if re.search(r'(?m)^\s*\[TODO:',content):
                errors.append('Unfinished scaffold in '+str(p.relative_to(root)))
        if p.suffix=='.md':
            for link in re.findall(r'\]\(([^)]+)\)',content):
                if '://' in link or link.startswith('#'):
                    continue
                dest=(p.parent/link.split('#')[0]).resolve()
                if not dest.is_relative_to(root) or not dest.is_file():
                    errors.append('Missing or out-of-package link: '+str(p.relative_to(root))+' -> '+link)
    ui=yaml.safe_load((root/'agents/openai.yaml').read_text(encoding='utf-8'))
    if '$caseboard-ppt' not in ui['interface']['default_prompt']:
        errors.append('Codex prompt still uses a different skill name')
    if not 25<=len(ui['interface']['short_description'])<=64:
        errors.append('Codex short_description must be 25–64 characters')
    if not (root/'LICENSE').is_file():
        errors.append('Installable package must include LICENSE')
    subject_ids={x['id'] for x in json.loads((root/'assets/layout-library/catalog.json').read_text(encoding='utf-8'))}
    for dirname in ('layout-library','mechanism-library'):
        library=root/'assets'/dirname
        if not library.is_dir():
            errors.append('Missing reference library: '+dirname)
            continue
        catalog=json.loads((library/'catalog.json').read_text(encoding='utf-8'))
        ids=set()
        for item in catalog:
            if item['id'] in ids:
                errors.append('Duplicate layout ID: '+item['id'])
            ids.add(item['id'])
            if dirname=='mechanism-library':
                for field in ('name','family','requires','title_behavior','evidence','avoid'):
                    if not isinstance(item.get(field),str) or not item[field].strip():
                        errors.append('Missing mechanism decision field: '+item['id']+'/'+field)
                subjects=item.get('subjects')
                if not isinstance(subjects,list) or not subjects or any(s not in subject_ids for s in subjects):
                    errors.append('Unknown or missing subject cross-reference: '+item['id'])
            picture=(library/item['file']).resolve()
            if not picture.is_relative_to(library.resolve()) or not picture.is_file():
                errors.append('Missing or escaped layout asset: '+item['file'])
                continue
            drawing=ET.parse(picture).getroot()
            if drawing.get('viewBox')!='0 0 1200 675':
                errors.append('Layout is not the specified 16:9 canvas: '+item['id'])
            for el in drawing.iter():
                if el.tag.split('}')[-1] in ('image','script','foreignObject'):
                    errors.append('Placeholder library must not embed raster art or active content: '+item['id'])
                if any(k.split('}')[-1]=='href' for k in el.attrib):
                    errors.append('Placeholder drawing has an external/dependent resource: '+item['id'])
        # Overview assets are shipped too; apply the same resource-hygiene checks.
        for picture in library.glob('*.svg'):
            drawing=ET.parse(picture).getroot()
            for el in drawing.iter():
                if el.tag.split('}')[-1] in ('image','script','foreignObject') or any(k.split('}')[-1]=='href' for k in el.attrib):
                    errors.append('Dependent or active content in library SVG: '+picture.name)
    return errors


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('skill',nargs='?',type=Path,default=SKILL)
    args=ap.parse_args()
    try:
        issues=validate(args.skill)
        print('\n'.join(issues) if issues else 'PASS: metadata, self-contained links, local-path hygiene, Codex metadata and license.')
        sys.exit(bool(issues))
    except (OSError,ValueError,yaml.YAMLError,KeyError,TypeError) as exc:
        print('Validation failed: '+str(exc),file=sys.stderr)
        sys.exit(1)
