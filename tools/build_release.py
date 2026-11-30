#!/usr/bin/env python3
"""Build a deterministic, single-root skill ZIP; no network or installation."""
import hashlib
import json
import zipfile
import yaml
from pathlib import Path
from validate_package import ROOT, SKILL, validate


def build():
    errors=validate()
    if errors:
        raise ValueError('\n'.join(errors))
    out=ROOT/'dist'
    out.mkdir(exist_ok=True)
    dest=out/'caseboard-ppt.zip'
    files=[]
    allowed={'.md','.yaml','.txt','.py','.svg','.png','.json'}
    for p in sorted(SKILL.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts or 'local-references' in p.parts:
            continue
        rel=p.relative_to(SKILL)
        if p.name!='LICENSE' and p.suffix not in allowed:
            raise ValueError('Unexpected release file: '+str(rel))
        if any(part.startswith('.') for part in rel.parts) or p.is_symlink():
            raise ValueError('Hidden file or symlink in release: '+str(rel))
        files.append(p)
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info=zipfile.ZipInfo('caseboard-ppt/'+p.relative_to(SKILL).as_posix(),date_time=(2026,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            z.writestr(info,p.read_bytes())
    metadata=yaml.safe_load((SKILL/'SKILL.md').read_text(encoding='utf-8').split('---',2)[1])
    data={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'files':len(files),
          'root':'caseboard-ppt/','version':metadata['metadata']['version']}
    (out/'manifest.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data,indent=2))
    return dest


if __name__=='__main__':
    build()
