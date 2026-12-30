#!/usr/bin/env python3
"""Audit a saved single-slide PPTX against the locked basic layer plan. No visual-pass claim."""
import argparse
import hashlib
import json
from pathlib import Path
from plan_lock import verify, local


def audit(plan_path, output):
    from build_pptx import text_parts, gradient_xml, rect_alpha
    from PIL import Image
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE, MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
    from pptx.oxml.ns import qn
    from pptx_inventory import inventory
    plan_path = Path(plan_path).resolve()
    verify(plan_path)
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    prs = Presentation(output)
    errors, warnings = [], []
    cw,ch = (plan['canvas'][k] for k in ('width','height'))
    sw,sh = (plan['slide'][k] for k in ('width_in','height_in'))
    sx,sy = sw*914400/cw, sh*914400/ch
    if abs(prs.slide_width-sw*914400)>2 or abs(prs.slide_height-sh*914400)>2:
        errors.append('Slide dimensions changed')
    if len(prs.slides)!=1:
        return {'errors':errors+['Expected one slide'], 'warnings':warnings}
    shapes = list(prs.slides[0].shapes)
    layers = plan['layers']
    if [s.name for s in shapes] != [l['id'] for l in layers]:
        errors.append('Object IDs/order/count differ from locked plan')
    def near(a,b,label,tolerance=3):
        if abs(a-b)>tolerance: errors.append(label)
    for layer,shape in zip(layers,shapes):
        ident,typ = layer['id'],layer['type']
        x,y,w,h = (layer[k] for k in ('x','y','w','h'))
        X,Y,W,H = x*sx,y*sy,w*sx,h*sy
        if x<0 or y<0 or x+w>cw+.01 or y+h>ch+.01:
            warnings.append(ident+': off-canvas geometry; inspect intended bleed/rotation')
        near(shape.rotation,layer.get('rotation',0)%360,ident+': rotation changed',.001)
        fill_alpha = None
        if typ == 'rect':
            color_node = shape._element.find(qn('p:spPr')+'/'+qn('a:solidFill')+'/'+qn('a:srgbClr'))
            fill_alpha = color_node.find(qn('a:alpha')) if color_node is not None else None
            value = fill_alpha.get('val') if fill_alpha is not None else '100000'
            if value != str(rect_alpha(layer)):
                errors.append(ident+': fill opacity changed')
        if any(node is not fill_alpha and node.tag.split('}')[-1].startswith('alpha')
               and not (typ=='gradient' and any(a.tag==qn('a:gradFill') for a in node.iterancestors())) for node in shape._element.iter()
               if node.tag.startswith('{http://schemas.openxmlformats.org/drawingml/2006/main}')):
            errors.append(ident+': unexpected transparency transform')
        if any(len(node) for node in shape._element.iter(qn('a:effectLst'))):
            errors.append(ident+': unexpected visual effect')
        if typ=='image':
            if shape.shape_type!=MSO_SHAPE_TYPE.PICTURE:
                errors.append(ident+': not an independent picture'); continue
            source=local(plan_path.parent,layer['source'])
            geom=shape._element.find('.//'+qn('a:prstGeom'))
            if geom is None or geom.get('prst')!='rect' or shape._element.find('.//'+qn('a:custGeom')) is not None:
                errors.append(ident+': picture mask changed')
            if hashlib.sha256(shape.image.blob).digest()!=hashlib.sha256(source.read_bytes()).digest():
                errors.append(ident+': image bytes changed')
            with Image.open(source) as im: iw,ih=im.size
            fx,fy=layer.get('focus_x',.5),layer.get('focus_y',.5)
            crop=[0,0,0,0]
            if 'crop' in layer:
                crop=layer['crop']
            elif layer.get('fit','contain')=='contain':
                scale=min(W/iw,H/ih)
                ww,hh=round(iw*scale),round(ih*scale)
                X+=round((W-ww)*fx);Y+=round((H-hh)*fy);W,H=ww,hh
            elif iw/ih>w/h:
                cut=1-(w/h)/(iw/ih);crop=[cut*fx,0,cut*(1-fx),0]
            else:
                cut=1-(iw/ih)/(w/h);crop=[0,cut*fy,0,cut*(1-fy)]
            actual=[shape.crop_left,shape.crop_top,shape.crop_right,shape.crop_bottom]
            for a,b in zip(actual,crop):near(a,b,ident+': crop changed',.00002)
        elif typ=='text':
            if not shape.has_text_frame:
                errors.append(ident+': not native text');continue
            if shape.text!=layer['text']:errors.append(ident+': text changed')
            tf=shape.text_frame
            if any(getattr(tf,'margin_'+side)!=0 for side in ('left','right','top','bottom')):
                errors.append(ident+': text margins changed')
            if tf.word_wrap is not True or tf.vertical_anchor!=MSO_ANCHOR.TOP or tf.auto_size!=MSO_AUTO_SIZE.NONE:
                errors.append(ident+': text layout/autofit changed')
            for paragraph in shape.text_frame.paragraphs:
                if paragraph.space_before != 0 or paragraph.space_after != 0:
                    errors.append(ident+': paragraph spacing changed')
                if paragraph.alignment != {'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[layer.get('align','left')]:
                    errors.append(ident+': alignment changed')
                if 'line_spacing_px' in layer:
                    spacing=paragraph.line_spacing
                    expected=layer['line_spacing_px']/cw*sw*72
                    if not hasattr(spacing,'pt') or abs(spacing.pt-expected)>.02:
                        errors.append(ident+': line spacing changed')
                parts = text_parts(layer,paragraph.text)
                if len(parts)!=len(paragraph.runs):
                    errors.append(ident+': text run count changed')
                for run, part in zip(paragraph.runs,parts):
                    if 'runs' in layer and run.text!=part['text']:
                        errors.append(ident+': run boundary changed')
                    f=run.font
                    if f.name!=part['font']:errors.append(ident+': font changed')
                    rpr=run._r.find(qn('a:rPr'))
                    for tag in ('a:ea','a:cs'):
                        script_font=rpr.find(qn(tag)) if rpr is not None else None
                        if script_font is None or script_font.get('typeface')!=part['font']:
                            errors.append(ident+': script font missing/changed')
                    if f.size is None or abs(f.size.pt-part['font_px']/cw*sw*72)>.02:
                        errors.append(ident+': font size changed')
                    if bool(f.bold)!=bool(part.get('bold',False)):errors.append(ident+': weight changed')
                    try: color=str(f.color.rgb)
                    except (AttributeError,TypeError):color=None
                    if color!=part.get('color','000000').upper():errors.append(ident+': color changed')
        elif typ=='gradient':
            def signature(node):
                return (node.tag, dict(node.attrib), [signature(c) for c in node])
            prop=shape._element.find(qn('p:spPr'))
            grad=prop.find(qn('a:gradFill')) if prop is not None else None
            if (grad is None or shape.shape_type!=MSO_SHAPE_TYPE.AUTO_SHAPE
                    or shape.auto_shape_type!=MSO_SHAPE.RECTANGLE
                    or signature(grad)!=signature(gradient_xml(layer))
                    or prop.find(qn('a:ln')+'/'+qn('a:noFill')) is None):
                errors.append(ident+': gradient changed')
        elif typ=='rect':
            if shape.shape_type!=MSO_SHAPE_TYPE.AUTO_SHAPE or shape.auto_shape_type!=MSO_SHAPE.RECTANGLE:
                errors.append(ident+': rectangle geometry changed')
            try: color=str(shape.fill.fore_color.rgb)
            except (AttributeError,TypeError):color=None
            if color!=layer['fill'].upper():errors.append(ident+': fill changed')
        if typ in ('line','rect') and (typ=='line' or 'line' in layer):
            try: color=str(shape.line.color.rgb)
            except (AttributeError,TypeError):color=None
            if color!=layer.get('color',layer.get('line','')).upper():errors.append(ident+': line color changed')
            near(shape.line.width or 0,layer.get('line_pt',1)*12700,ident+': line width changed')
        if typ=='line':
            X,Y,W,H=min(X,X+W),min(Y,Y+H),abs(W),abs(H)
        for key,actual,expected in zip(('x','y','w','h'),(shape.left,shape.top,shape.width,shape.height),(X,Y,W,H)):
            near(actual,expected,ident+': '+key+' changed')
    info=inventory(output)
    if info['notesParts'] or info['notesReferences']:errors.append('Unexpected speaker notes')
    return {'errors':list(dict.fromkeys(errors)), 'warnings':warnings, 'objects':len(shapes),
            'native_text':sum(s.has_text_frame for s in shapes if s.name in {l['id'] for l in layers if l['type']=='text'}),
            'pictures':sum(s.shape_type==MSO_SHAPE_TYPE.PICTURE for s in shapes),
            'scope':'Structure and input identity only. Render and inspect the saved PPTX separately.'}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path);ap.add_argument('pptx',type=Path)
    args=ap.parse_args()
    try:
        result=audit(args.plan,args.pptx)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        raise SystemExit(2 if result['errors'] else 0)
    except (OSError,ValueError,KeyError,TypeError) as exc:ap.exit(1,str(exc)+'\n')
