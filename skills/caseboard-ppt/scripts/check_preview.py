"""Read-only file checks for a Caseboard preview and optional transparent PNGs."""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps


def dimensions(value, separator):
    match = re.fullmatch(r"([1-9][0-9]*)" + separator + r"([1-9][0-9]*)", value)
    if not match:
        raise ValueError(f"Expected positive integers separated by {separator}")
    return tuple(map(int, match.groups()))


def inspect_preview(path, ratio, size=None, layers=()):
    rw, rh = dimensions(ratio, ":")
    target = dimensions(size, "x") if size else None
    errors, warnings = [], []
    result = {"preview": str(path), "ratio": ratio, "errors": errors,
              "warnings": warnings, "layers": [], "visual_review": "required"}
    with Image.open(path) as im:
        if im.format not in ("PNG", "JPEG") or getattr(im, "n_frames", 1) != 1:
            errors.append("Use a single-frame PNG or JPEG preview")
        im.load()
        oriented = ImageOps.exif_transpose(im)
        w, h = oriented.size
        result["pixels"] = [w, h]
        if oriented.size != im.size or im.getexif().get(274, 1) != 1:
            warnings.append("Normalize EXIF orientation before handoff")
        if "A" in oriented.getbands() or "transparency" in oriented.info:
            lo, hi = oriented.convert("RGBA").getchannel("A").getextrema()
            if hi == 0:
                errors.append("Preview is fully transparent")
            elif lo < 255:
                warnings.append("Review transparent preview against the intended background")
    if w * rh != h * rw:
        errors.append("Canvas ratio differs from requested ratio")
    if target and (w, h) != target:
        errors.append("Pixel dimensions differ from required size")
    if not target and w < 1920 and (rw * 9 == rh * 16 or rw * 10 == rh * 16):
        warnings.append("Below recommended 1920 px landscape width; verify legibility")
    for layer in layers:
        with Image.open(layer) as im:
            if im.format != "PNG" or getattr(im, "n_frames", 1) != 1:
                errors.append(f"{layer}: expected a single-frame transparent PNG")
                continue
            lo, hi = im.convert("RGBA").getchannel("A").getextrema()
            result["layers"].append({"file": str(layer), "alpha_range": [lo, hi]})
            if hi == 0 or lo == 255:
                errors.append(f"{layer}: fully invisible or fully opaque")
            elif lo != 0:
                warnings.append(f"{layer}: no completely clear pixels; inspect edges")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--ratio", required=True, help="width:height, e.g. 16:10")
    parser.add_argument("--size", help="exact required pixels, e.g. 1920x1200")
    parser.add_argument("--layer", action="append", type=Path, default=[],
                        help="repeat for PNGs intended to have transparency")
    args = parser.parse_args()
    try:
        report = inspect_preview(args.preview, args.ratio, args.size, args.layer)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
