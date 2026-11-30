#!/usr/bin/env python3
"""Bind a layer plan, poster and assets to one reviewed revision. Not an approval oracle."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def local(root, name):
    if not isinstance(name, str) or Path(name).is_absolute() or ':' in name or '\\' in name:
        raise ValueError('Use a project-relative file path')
    p = (root / name).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError('Missing or escaped input: ' + name)
    return p


def check_full_frame(layer, image_path, canvas):
    """Protect the whole original image from geometric cropping, not visual occlusion."""
    from PIL import Image
    ident = layer['id']
    with Image.open(image_path) as im:
        iw, ih = im.size
    def finite(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    values = [layer[k] for k in ('x', 'y', 'w', 'h')]
    if not all(finite(v) for v in values) or min(values[2:]) <= 0:
        raise ValueError('Invalid full-frame geometry: ' + ident)
    x, y, w, h = values
    fit = layer.get('fit', 'contain')
    if fit not in ('contain', 'cover'):
        raise ValueError('Invalid full-frame fit: ' + ident)
    crop = layer.get('crop')
    if crop is not None:
        if not isinstance(crop, list) or len(crop) != 4 or any(not finite(v) or v != 0 for v in crop):
            raise ValueError('Full-frame image would be cropped: ' + ident)
        if abs((iw / ih) / (w / h) - 1) > 1e-6:
            raise ValueError('Full-frame image would be stretched: ' + ident)
    elif fit == 'cover':
        if abs((iw / ih) / (w / h) - 1) > 1e-6:
            raise ValueError('Full-frame image would be cropped by cover: ' + ident)
    else:
        fx, fy = layer.get('focus_x', .5), layer.get('focus_y', .5)
        if not all(finite(v) and 0 <= v <= 1 for v in (fx, fy)):
            raise ValueError('Invalid full-frame focus: ' + ident)
        scale = min(w / iw, h / ih)
        ww, hh = iw * scale, ih * scale
        x, y, w, h = x + (w - ww) * fx, y + (h - hh) * fy, ww, hh
    rotation = layer.get('rotation', 0)
    if not finite(rotation):
        raise ValueError('Invalid full-frame rotation: ' + ident)
    theta = math.radians(rotation)
    bw = abs(w * math.cos(theta)) + abs(h * math.sin(theta))
    bh = abs(w * math.sin(theta)) + abs(h * math.cos(theta))
    cx, cy = x + w / 2, y + h / 2
    if cx-bw/2 < -1e-6 or cy-bh/2 < -1e-6 or cx+bw/2 > canvas['width']+1e-6 or cy+bh/2 > canvas['height']+1e-6:
        raise ValueError('Full-frame image extends beyond canvas: ' + ident)


def inputs(plan_path):
    from PIL import Image
    plan_path = Path(plan_path).resolve()
    root = plan_path.parent
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    if not str(plan.get('approval', '')).strip():
        raise ValueError('Record actual approval or delegated test context; never invent user approval')
    files = {plan_path}
    blueprint = local(root, plan['blueprint'])
    with Image.open(blueprint) as im:
        if abs(im.width / im.height - plan['canvas']['width'] / plan['canvas']['height']) > .001:
            raise ValueError('Blueprint and canvas aspect ratios differ')
    files.add(blueprint)
    for layer in plan['layers']:
        if layer['type'] == 'image':
            p = local(root, layer['source'])
            if p == blueprint or digest(p) == digest(blueprint):
                raise ValueError('Complete blueprint cannot be an image layer')
            files.add(p)
    for name in plan.get('record_files', []):
        files.add(local(root, name))
    if plan.get('content_contract'):
        contract_path = local(root, plan['content_contract'])
        files.add(contract_path)
        contract = json.loads(contract_path.read_text(encoding='utf-8'))
        ids = {x['id']: x for x in plan['layers']}
        for item in contract.get('text', []):
            layer = ids.get(item['layer_id'])
            if not layer or layer['type'] != 'text' or layer.get('text') != item['exact']:
                raise ValueError('Required native text missing/changed: ' + item['layer_id'])
        for item in contract.get('images', []):
            layer = ids.get(item['layer_id'])
            p = local(root, item['source'])
            files.add(p)
            if not layer or layer['type'] != 'image' or local(root, layer['source']) != p:
                raise ValueError('Required image missing/changed: ' + item['layer_id'])
            if item.get('sha256') and digest(p) != item['sha256']:
                raise ValueError('Original image identity changed: ' + item['layer_id'])
            if 'full_frame' in item and not isinstance(item['full_frame'], bool):
                raise ValueError('full_frame must be a boolean: ' + item['layer_id'])
            if item.get('full_frame'):
                if not item.get('sha256'):
                    raise ValueError('Full-frame protection requires original SHA256: ' + item['layer_id'])
                check_full_frame(layer, p, plan['canvas'])
    return {str(p.relative_to(root)): digest(p) for p in sorted(files)}


def lock_path(plan_path):
    return Path(plan_path).with_suffix('.lock.json')


def seal(plan_path, replace=False):
    plan_path = Path(plan_path).resolve()
    out = lock_path(plan_path)
    if out.exists() and not replace:
        raise ValueError('Lock exists; use --replace only after reviewing the revised poster and plan')
    files = inputs(plan_path)
    if out.name in files:
        raise ValueError('Lock output collides with an input')
    out.write_text(json.dumps({'schema': 1, 'files': files}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return out


def verify(plan_path):
    plan_path = Path(plan_path).resolve()
    lock = json.loads(lock_path(plan_path).read_text(encoding='utf-8'))
    if lock.get('schema') != 1 or lock.get('files') != inputs(plan_path):
        raise ValueError('Locked inputs changed. Review the poster/plan and explicitly replace the lock')
    return lock['files']


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan', type=Path)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--replace', action='store_true')
    args = ap.parse_args()
    try:
        print(f'Checked {len(verify(args.plan))} locked inputs' if args.check else seal(args.plan, args.replace))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        ap.exit(1, str(exc)+'\n')
