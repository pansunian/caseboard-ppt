#!/usr/bin/env python3
"""Create diagnostic render comparisons; pixel differences are not an aesthetic score."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageStat


def compare(blueprint, rendered, outdir, tolerance=10):
    if type(tolerance) is not int or not 0 <= tolerance <= 255:
        raise ValueError('Channel tolerance must be an integer from 0 to 255')
    outdir=Path(outdir)
    if outdir.exists():raise ValueError('Comparison directory exists; choose a new directory')
    with Image.open(blueprint) as im:a=im.convert('RGB')
    with Image.open(rendered) as im:b=im.convert('RGB')
    if abs(a.width/a.height-b.width/b.height)>.005:raise ValueError('Aspect ratios differ')
    original=b.size
    if b.size!=a.size:b=b.resize(a.size,Image.Resampling.LANCZOS)
    diff=ImageChops.difference(a,b)
    stats=ImageStat.Stat(diff)
    red,green,blue=diff.split()
    histogram=ImageChops.lighter(ImageChops.lighter(red,green),blue).histogram()
    exact_zero=histogram[0]
    pair=Image.new('RGB',(a.width*2,a.height))
    pair.paste(a,(0,0));pair.paste(b,(a.width,0))
    outdir.mkdir(parents=True)
    pair.save(outdir/'side-by-side.png')
    Image.blend(a,b,.5).save(outdir/'overlay.png')
    diff.save(outdir/'difference.png')
    result={'blueprint_size':a.size,'rendered_original_size':original,
            'mean_absolute_channel_error_0_255':sum(stats.mean)/3,
            'max_channel_tolerance':tolerance,
            'pixels_within_tolerance_fraction':sum(histogram[:tolerance+1])/(a.width*a.height),
            'identical_pixels_fraction':exact_zero/(a.width*a.height),
            'interpretation':'Diagnostic only. Inspect text, logos, crops and focal areas; no automatic visual pass.'}
    (outdir/'metrics.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('blueprint');ap.add_argument('rendered');ap.add_argument('outdir')
    ap.add_argument('--tolerance', type=int, default=10, help='Maximum absolute difference per RGB channel (0..255)')
    args=ap.parse_args()
    try:print(json.dumps(compare(args.blueprint,args.rendered,args.outdir,args.tolerance),indent=2))
    except (OSError,ValueError) as exc:ap.exit(1,str(exc)+'\n')
