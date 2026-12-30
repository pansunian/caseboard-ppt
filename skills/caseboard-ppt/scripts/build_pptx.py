#!/usr/bin/env python3
"""Build one basic layered slide from an approved poster's coordinates; not a designer or renderer."""
import argparse
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path


def number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(name + ' must be a finite number')
    if positive and value <= 0:
        raise ValueError(name + ' must be positive')
    return value


def hexcolor(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-fA-F]{6}', value):
        raise ValueError('Colors must be six-digit RGB hex without #')
    return value.upper()


def text_parts(layer, line):
    if 'runs' not in layer:
        return [dict(layer, text=line)]
    runs = layer['runs']
    if not isinstance(runs, list) or not runs or any(c in layer['text'] for c in '\r\n\v'):
        raise ValueError('runs require a single line and at least one part')
    parts = []
    for run in runs:
        if (not isinstance(run, dict) or set(run)-{'text','font','font_px','bold','color'}
                or not isinstance(run.get('text'), str) or not run['text']):
            raise ValueError('Invalid text run')
        part = {**layer, **run}
        if not isinstance(part['font'], str) or not part['font'].strip() or type(part.get('bold', False)) is not bool:
            raise ValueError('Invalid run typeface or weight')
        number(part['font_px'], 'run font size', True)
        parts.append(part)
    if ''.join(p['text'] for p in parts) != layer['text']:
        raise ValueError('Run text differs from locked text')
    return parts


def rect_alpha(layer):
    """OOXML fill opacity only. Do not affect outlines, images or other layers."""
    opacity = number(layer.get('opacity', 1), layer['id']+'.opacity')
    if not 0 <= opacity <= 1:
        raise ValueError(layer['id']+'.opacity must be between 0 and 1')
    return round(opacity * 100000)


def gradient_xml(layer):
    from pptx.oxml.xmlchemy import OxmlElement
    def element(parent, tag, **attrs):
        node = OxmlElement('a:'+tag)
        for k, v in attrs.items():
            node.set(k, str(v))
        parent.append(node)
        return node
    grad = OxmlElement('a:gradFill')
    grad.set('rotWithShape', '1')
    stops = layer['stops']
    if not isinstance(stops, list) or len(stops)<2:
        raise ValueError('Expected at least two gradient stops')
    gs = element(grad, 'gsLst')
    last, alpha = -1, 1
    for i, stop in enumerate(stops):
        if not isinstance(stop, list) or len(stop)!=3:
            raise ValueError('Expected [percent, RGB, opacity]')
        pos, rgb, opacity = stop
        number(pos,'stop position')
        number(opacity,'opacity')
        if (not 0<=pos<=100 or round(pos*1000)<=last or not 0<=opacity<=alpha
                or (i==0 and opacity!=1) or (i==len(stops)-1 and opacity!=0)):
            raise ValueError('Use increasing positions and non-increasing opacity from 1 to 0')
        last, alpha = round(pos*1000), opacity
        color = element(element(gs, 'gs', pos=last), 'srgbClr', val=hexcolor(rgb))
        element(color, 'alpha', val=round(opacity*100000))
    angle = round((number(layer['angle'],'angle')-90)%360*60000) % 21600000
    element(grad, 'lin', ang=angle, scaled=0)
    return grad


def asset(root, relative):
    if not isinstance(relative, str) or Path(relative).is_absolute() or '\\' in relative or ':' in relative:
        raise ValueError('Use project-relative asset paths without URI or drive prefixes')
    p = (root/relative).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError('Missing asset or asset escapes plan directory: ' + relative)
    return p


def build(plan_path, output, force=False):
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
    from pptx.oxml.ns import qn
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Inches, Pt

    plan_path, output = Path(plan_path).resolve(), Path(output).resolve()
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    from plan_lock import verify
    locked = verify(plan_path)
    if output == plan_path or output.suffix.lower() != '.pptx':
        raise ValueError('Output must be a distinct .pptx file')
    if output in {(plan_path.parent / name).resolve() for name in locked}:
        raise ValueError('Output would overwrite a locked input')
    if output.exists() and not force:
        raise ValueError('Output exists; use --force only for an authorized replacement')
    if not isinstance(plan.get('approval'), str) or not plan['approval'].strip():
        raise ValueError('Record actual approval or delegated-design context in approval; do not fabricate it')
    asset(plan_path.parent, plan['blueprint'])
    cw, ch = [number(plan['canvas'][k], 'canvas.'+k, True) for k in ('width','height')]
    sw, sh = [number(plan['slide'][k], 'slide.'+k, True) for k in ('width_in','height_in')]
    if abs(cw/ch-sw/sh) > .001:
        raise ValueError('Canvas and slide aspect ratios differ')
    if not isinstance(plan.get('layers'), list) or not plan['layers']:
        raise ValueError('layers must be a nonempty ordered array')
    if sum(layer['type']=='gradient' for layer in plan['layers'])>1:
        raise ValueError('Use a single hero edge gradient')
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(sw), Inches(sh)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    ids = set()
    common = {'id','type','x','y','w','h','rotation'}
    fields = {'text': {'text','font','font_px','color','bold','align','line_spacing_px','runs'},
              'image': {'source','fit','focus_x','focus_y','text','crop'},
              'gradient': {'angle', 'stops'}, 'rect': {'fill','opacity','line','line_pt'}, 'line': {'color','line_pt'}}
    for layer in plan['layers']:
        typ, ident = layer['type'], layer['id']
        if typ not in fields:
            raise ValueError('Unsupported layer type: ' + str(typ))
        if not isinstance(ident, str) or not ident or ident in ids:
            raise ValueError('Layer IDs must be nonempty and unique')
        ids.add(ident)
        unknown = set(layer)-common-fields[typ]
        if unknown:
            raise ValueError('Unsupported fields on '+ident+': '+', '.join(sorted(unknown)))
        x, y, w, h = [number(layer[k], ident+'.'+k, k in ('w','h') and typ!='line') for k in ('x','y','w','h')]
        # Off-slide elements can be intentional; this helper does not claim overflow QA.
        X,Y,W,H = Inches(x/cw*sw), Inches(y/ch*sh), Inches(w/cw*sw), Inches(h/ch*sh)
        if typ == 'text':
            shape = slide.shapes.add_textbox(X,Y,W,H)
            tf = shape.text_frame
            tf.clear()
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.word_wrap = True
            tf.auto_size = MSO_AUTO_SIZE.NONE
            tf.vertical_anchor = MSO_ANCHOR.TOP
            if not isinstance(layer['text'], str) or not isinstance(layer['font'], str) or not layer['font']:
                raise ValueError('Text content and an installed font name are required')
            number(layer['font_px'], ident+'.font_px', True)
            align = {'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}
            if layer.get('align','left') not in align:
                raise ValueError('Unsupported text alignment')
            for idx, line in enumerate(layer['text'].split('\n')):
                para = tf.paragraphs[0] if idx==0 else tf.add_paragraph()
                para.alignment = align[layer.get('align','left')]
                para.space_before = para.space_after = Pt(0)
                if 'line_spacing_px' in layer:
                    para.line_spacing = Pt(number(layer['line_spacing_px'],ident+'.line_spacing_px',True)/cw*sw*72)
                for part in text_parts(layer, line):
                    run = para.add_run()
                    run.text = part['text']
                    run.font.name, run.font.size = part['font'], Pt(part['font_px']/cw*sw*72)
                    # font.name only writes a:latin; explicitly bind CJK/complex scripts too.
                    rpr=run._r.get_or_add_rPr()
                    for tag in ('a:ea','a:cs'):
                        node=OxmlElement(tag)
                        node.set('typeface',part['font'])
                        rpr.append(node)
                    run.font.bold = bool(part.get('bold',False))
                    run.font.color.rgb = RGBColor.from_string(hexcolor(part.get('color','000000')))
        elif typ == 'image':
            source = asset(plan_path.parent, layer['source'])
            if source.suffix.lower() not in {'.png','.jpg','.jpeg'}:
                raise ValueError('Basic builder supports PNG/JPEG only; use an SVG-capable engine for vector layers')
            with Image.open(source) as im:
                iw, ih = im.size
            fit = layer.get('fit','contain')
            if fit not in ('cover','contain'):
                raise ValueError('Image fit must be contain or cover; stretch is not supported')
            fx,fy = [number(layer.get(k,.5),ident+'.'+k) for k in ('focus_x','focus_y')]
            if not 0<=fx<=1 or not 0<=fy<=1:
                raise ValueError('Focus values must be in [0, 1]')
            ar, box_ar = iw/ih, w/h
            if 'crop' in layer:
                crop = layer['crop']
                if not isinstance(crop,list) or len(crop)!=4 or any(not 0<=number(v,'crop')<1 for v in crop):
                    raise ValueError('crop must be [left, top, right, bottom] fractions in [0,1)')
                l,t,r,b=crop
                if l+r>=1 or t+b>=1 or abs((iw*(1-l-r))/(ih*(1-t-b))/box_ar-1)>.005:
                    raise ValueError('Explicit crop must preserve the target aspect ratio')
                shape=slide.shapes.add_picture(str(source),X,Y,W,H)
                shape.crop_left,shape.crop_top,shape.crop_right,shape.crop_bottom=crop
            elif fit == 'contain':
                scale = min(W/iw,H/ih)
                ww,hh = round(iw*scale),round(ih*scale)
                shape = slide.shapes.add_picture(str(source),X+round((W-ww)*fx),Y+round((H-hh)*fy),ww,hh)
            else:
                shape = slide.shapes.add_picture(str(source),X,Y,W,H)
                if ar>box_ar:
                    cut=1-box_ar/ar
                    shape.crop_left,shape.crop_right=cut*fx,cut*(1-fx)
                else:
                    cut=1-ar/box_ar
                    shape.crop_top,shape.crop_bottom=cut*fy,cut*(1-fy)
        elif typ == 'gradient':
            shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,X,Y,W,H)
            shape.fill.background()
            prop = shape._element.spPr
            prop.replace(prop.find(qn('a:noFill')), gradient_xml(layer))
            shape.line.fill.background()
        elif typ == 'rect':
            shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,X,Y,W,H)
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor.from_string(hexcolor(layer['fill']))
            alpha = rect_alpha(layer)
            if alpha != 100000:
                color = shape._element.spPr.find(qn('a:solidFill')+'/'+qn('a:srgbClr'))
                node = OxmlElement('a:alpha')
                node.set('val',str(alpha))
                color.append(node)
            if 'line' in layer:
                shape.line.color.rgb=RGBColor.from_string(hexcolor(layer['line']))
                shape.line.width=Pt(number(layer.get('line_pt',1),'line_pt',True))
            else:
                shape.line.fill.background()
        else:
            shape=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,X,Y,X+W,Y+H)
            shape.line.color.rgb=RGBColor.from_string(hexcolor(layer['color']))
            shape.line.width=Pt(number(layer.get('line_pt',1),'line_pt',True))
        shape.name=ident
        shape.rotation=number(layer.get('rotation',0),ident+'.rotation')
        # Default Office shape styles can add shadows absent from the blueprint.
        for effect in shape._element.iter(qn('a:effectRef')):
            effect.set('idx','0')
    # No notes are added. A blank template is used; never flatten the blueprint.
    output.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(suffix='.pptx',dir=output.parent)
    os.close(fd)
    try:
        prs.save(tmp)
        os.replace(tmp,output)
    finally:
        if Path(tmp).exists():
            Path(tmp).unlink()
    return len(plan['layers'])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--force',action='store_true')
    args=ap.parse_args()
    try:
        count=build(args.plan,args.output,args.force)
        print(f'Built {count} independent objects. Saved-file rendering and visual QA still required.')
        return 0
    except ImportError:
        print('Missing dependency: install this skill requirements.txt in your selected environment.',file=sys.stderr)
        return 1
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print('Build failed: '+str(exc),file=sys.stderr)
        return 1


if __name__=='__main__':
    sys.exit(main())
