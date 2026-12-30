#!/usr/bin/env python3
"""Sample a CSS linear gradient in its own box. Checks geometry only."""
import argparse
import json
import math


def check(w, h, angle, stops, seam, protect):
    if not all(map(math.isfinite, (w, h, angle))) or min(w, h) <= 0:
        raise ValueError("Invalid box or angle")
    if (len(stops) < 2 or not seam or not protect or
            any(not (0 <= t <= 100 and 0 <= a <= 1) for t, a in stops) or
            any(x >= y or a < b for (x, a), (y, b) in zip(stops, stops[1:]))):
        raise ValueError("Need increasing stop positions, non-increasing opacity and both sample groups")
    dx, dy = math.sin(math.radians(angle)), -math.cos(math.radians(angle))
    origin = min(0, dx*w) + min(0, dy*h)
    length = abs(dx*w) + abs(dy*h)

    def opacity(t):
        if t <= stops[0][0]:
            return stops[0][1]
        for (p, a), (q, b) in zip(stops, stops[1:]):
            if t <= q:
                return a + (b-a)*(t-p)/(q-p)
        return stops[-1][1]

    rows = []
    for group, points, expected in [('seam', seam, 1), ('protect', protect, 0)]:
        for x, y in points:
            if not (0 <= x <= w and 0 <= y <= h):
                raise ValueError("Point outside gradient box")
            t = 100*(x*dx+y*dy-origin)/length
            a = opacity(t)
            rows.append(dict(group=group, xy=[x,y], percent=round(t,4),
                             opacity=round(a,6), ok=abs(a-expected)<1e-8))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--box', type=float, nargs=2, required=True, metavar=('WIDTH','HEIGHT'))
    parser.add_argument('--angle', type=float, required=True, help='CSS degrees')
    for key in ('stop','seam','protect'):
        parser.add_argument('--'+key, type=float, nargs=2, required=True, action='append',
                            metavar=('PERCENT','OPACITY') if key == 'stop' else ('X','Y'))
    args = parser.parse_args()
    try:
        rows = check(*args.box, args.angle, args.stop, args.seam, args.protect)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(rows, indent=2))
    raise SystemExit(int(not all(r['ok'] for r in rows)))
