"""Compare same-size slide renders after one local edit. Diagnostic only."""
import argparse
import json
from PIL import Image, ImageChops, ImageDraw


def check(before, after, boxes, tolerance=0):
    """Each box uses pixel coordinates [left, top, right, bottom), excluding right/bottom."""
    if type(tolerance) is not int or not 0 <= tolerance <= 255:
        raise ValueError("tolerance must be an integer in 0..255")
    if not boxes:
        raise ValueError("Specify the intended edit area before comparing")
    with Image.open(before) as im:
        a = im.convert("RGB")
    with Image.open(after) as im:
        b = im.convert("RGB")
    if a.size != b.size:
        raise ValueError("Use the same renderer and pixel dimensions without scaling")
    mask = Image.new("1", a.size, 0)
    draw = ImageDraw.Draw(mask)
    for box in boxes:
        if not isinstance(box, (tuple, list)) or len(box) != 4 or any(type(v) is not int for v in box):
            raise ValueError("Each box needs four integer pixel coordinates")
        x, y, right, bottom = box
        if not (0 <= x < right <= a.width and 0 <= y < bottom <= a.height):
            raise ValueError("Empty box or coordinates outside the slide")
        draw.rectangle((x, y, right-1, bottom-1), fill=255)
    if mask.getextrema()[0]:
        raise ValueError("A full-slide mask cannot test isolated edits")
    red, green, blue = ImageChops.difference(a, b).split()
    delta = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    changed = delta.point([255 if k > tolerance else 0 for k in range(256)], "1")
    outside = ImageChops.logical_and(changed, ImageChops.invert(mask))
    count = sum(changed.histogram()[1:])
    leaks = sum(outside.histogram()[1:])
    return {"size": list(a.size), "boxes": boxes, "tolerance": tolerance,
            "inside_changed": count-leaks, "outside_changed": leaks,
            "outside_bbox": outside.getbbox(),
            "status": "unexpected_change" if leaks else "localized" if count else "no_visible_change"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--box", nargs=4, type=int, action="append", required=True,
                    metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    ap.add_argument("--tolerance", type=int, default=0)
    args = ap.parse_args()
    try:
        report = check(args.before, args.after, args.box, args.tolerance)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "localized" else 1)
