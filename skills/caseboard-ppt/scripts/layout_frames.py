"""Check actual rectangles on any canvas or inspect illustrative 16:9 presets."""
from pathlib import Path
import argparse
import json
import math

DATA = Path(__file__).resolve().parents[1] / 'assets' / 'layout-presets.json'


def frames(code, width=1920, height=1080, mirror=False):
    if any(type(n) is not int or n <= 0 for n in (width, height)) or width * 9 != height * 16:
        raise ValueError('Use a positive 16:9 canvas. Recompose other ratios from the guide.')
    layout = json.loads(DATA.read_text(encoding='utf-8'))['layouts'][code]
    result = {}
    for name, (l, t, r, b) in layout['zones'].items():
        if mirror:
            l, r = 100-r, 100-l
        result[name] = [round(x*n/100) for x, n in zip((l,t,r,b),(width,height,width,height))]
    return result


def inspect(width, height, boxes):
    if not isinstance(boxes, dict) or not boxes:
        raise ValueError('Provide a nonempty object of named rectangles')
    seen = {}
    errors = []
    for key, rect in boxes.items():
        if not isinstance(rect, list) or len(rect) != 4 or not all(
                type(n) in (int,float) and math.isfinite(n) for n in rect):
            raise ValueError('Invalid rectangle for '+key)
        l,t,r,b = rect
        if not (0 <= l < r <= width and 0 <= t < b <= height):
            errors.append(['bounds',key])
        for other, (a,c,d,e) in seen.items():
            if max(a,l) < min(d,r) and max(c,t) < min(e,b):
                errors.append(['overlap',other,key])
        seen[key] = rect
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code', nargs='?', choices=list('ABCDEF'), help='Optional 16:9 example, unused with --check')
    parser.add_argument('--size', nargs=2, type=int, default=[1920,1080])
    parser.add_argument('--mirror', action='store_true')
    parser.add_argument('--check', type=Path, help='Actual named LTRB rectangles in pixels')
    args = parser.parse_args()
    try:
        if min(args.size) <= 0:
            parser.error('Canvas dimensions must be positive')
        if args.check:
            if args.mirror:
                parser.error('--mirror applies only to preset examples')
            boxes = json.loads(args.check.read_text(encoding='utf-8'))
        elif args.code:
            boxes = frames(args.code,*args.size,mirror=args.mirror)
        else:
            parser.error('Supply --check FILE or a preset code')
        issues = inspect(*args.size,boxes)
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(code=args.code,source='actual' if args.check else 'preset',
                          size=args.size,boxes=boxes,issues=issues),ensure_ascii=False,indent=2))
    raise SystemExit(int(bool(issues)))
