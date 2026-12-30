#!/usr/bin/env python3
"""Build a deterministic, single-root skill ZIP; no network or installation."""
import hashlib
import json
import sys
import yaml
from validate_package import ROOT, SKILL, validate

sys.path.insert(0, str(SKILL / "scripts"))
from export_public_zip import export_zip


def build():
    errors=validate()
    if errors:
        raise ValueError('\n'.join(errors))
    out=ROOT/'dist'
    out.mkdir(exist_ok=True)
    dest=out/'caseboard-ppt.zip'
    count, _ = export_zip(dest, SKILL)
    metadata=yaml.safe_load((SKILL/'SKILL.md').read_text(encoding='utf-8').split('---',2)[1])
    data={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'files':count,
          'root':'caseboard-ppt/','version':metadata['metadata']['version']}
    (out/'manifest.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data,indent=2))
    return dest


if __name__=='__main__':
    build()
