"""Behavioral checks with original synthetic fixtures; no customer data or remote calls."""
import importlib.util
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from PIL import Image
from pptx import Presentation

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'skills/caseboard-ppt/scripts'
sys.path.insert(0,str(SCRIPTS))


def load(name):
    spec=importlib.util.spec_from_file_location(name,SCRIPTS/(name+'.py'))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


b=load('build_pptx')
i=load('pptx_inventory')
lock=load('plan_lock')
check=load('verify_pptx')
comparison=load('compare_renders')
scope=load('check_edit_scope')


class ToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        Image.new('RGB',(200,100),'#417360').save(self.root/'scene.png')
        Image.new('RGBA',(100,40),(200,150,50,120)).save(self.root/'title.png')
        Image.new('RGB',(1600,900),'white').save(self.root/'poster.png')
        self.plan={'canvas':{'width':1600,'height':900},'slide':{'width_in':13.333333,'height_in':7.5},
            'blueprint':'poster.png','approval':'Synthetic test fixture: no client evidence or real approval claimed',
            'layers':[
                {'id':'background','type':'rect','x':0,'y':0,'w':1600,'h':900,'fill':'123C2A'},
                {'id':'scene','type':'image','source':'scene.png','fit':'cover','focus_x':0.25,'x':800,'y':50,'w':500,'h':500},
                {'id':'title','type':'image','source':'title.png','fit':'contain','x':50,'y':50,'w':600,'h':200},
                {'id':'caption','type':'text','text':'TEST ONLY\n100 verified units','font':'Arial','font_px':32,'x':50,'y':400,'w':600,'h':150,'color':'FFFFFF'},
                {'id':'rule','type':'line','x':50,'y':600,'w':900,'h':0,'color':'ABCDEF','line_pt':2}]}
        self.planfile=self.root/'plan.json'
        self.output=self.root/'out.pptx'
        self.save()

    def tearDown(self):
        self.tmp.cleanup()

    def save(self):
        self.planfile.write_text(json.dumps(self.plan),encoding='utf-8')
        # Deliberate fixture revisions, not production auto-reapproval.
        try: lock.seal(self.planfile,replace=True)
        except ValueError: pass

    def test_roundtrip_preserves_layers_crop_text_and_media(self):
        self.assertEqual(b.build(self.planfile,self.output),5)
        p=Presentation(self.output)
        self.assertEqual(len(p.slides),1)
        self.assertEqual([s.name for s in p.slides[0].shapes],['background','scene','title','caption','rule'])
        scene=p.slides[0].shapes[1]
        self.assertAlmostEqual(scene.crop_left,.125,places=4)
        self.assertAlmostEqual(scene.crop_right,.375,places=4)
        self.assertEqual(p.slides[0].shapes[3].text,'TEST ONLY\n100 verified units')
        self.assertEqual(scene.image.blob,(self.root/'scene.png').read_bytes())
        from pptx.oxml.ns import qn
        self.assertTrue(all(e.get('idx')=='0' for e in p.slides[0]._element.iter(qn('a:effectRef'))))
        data=i.inventory(self.output,self.root/'extracted')
        self.assertEqual(data['notesParts'],[])
        self.assertEqual(data['notesReferences'],[])
        self.assertEqual(len(data['media']),2)
        self.assertEqual(len(data['slides'][0]['objects']),5)

    def test_refuses_overwrite_without_force(self):
        b.build(self.planfile,self.output)
        before=self.output.read_bytes()
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)
        self.assertEqual(self.output.read_bytes(),before)

    def test_rejects_external_asset_before_output(self):
        self.plan['layers'][1]['source']='../private.png'
        self.save()
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)
        self.assertFalse(self.output.exists())

    def test_rejects_unsupported_effect_and_missing_approval(self):
        self.plan['layers'][1]['opacity']=0.5
        self.save()
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)
        del self.plan['layers'][1]['opacity']
        self.plan['approval']=''
        self.save()
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)

    def test_detects_notes(self):
        b.build(self.planfile,self.output)
        p=Presentation(self.output)
        p.slides[0].notes_slide.notes_text_frame.text='Synthetic speaker note'
        p.save(self.output)
        data=i.inventory(self.output)
        self.assertEqual(len(data['notesParts']),1)
        self.assertEqual(len(data['notesReferences']),1)

    def test_rejects_zip_traversal(self):
        with zipfile.ZipFile(self.output,'w') as z: z.writestr('../escape.txt','bad')
        with self.assertRaises(ValueError): i.inventory(self.output,self.root/'extract')
        self.assertFalse((self.root/'extract').exists())

    def test_extraction_never_overwrites_existing_directory(self):
        b.build(self.planfile,self.output)
        dest=self.root/'existing'
        dest.mkdir()
        (dest/'keep.txt').write_text('keep')
        with self.assertRaises(ValueError): i.inventory(self.output,dest)
        self.assertEqual((dest/'keep.txt').read_text(),'keep')

    def test_locked_inputs_reject_changed_asset_and_blueprint(self):
        Image.new('RGB',(200,100),'red').save(self.root/'scene.png')
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)
        self.assertFalse(self.output.exists())
        self.save()
        Image.new('RGB',(1600,900),'black').save(self.root/'poster.png')
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)

    def test_missing_or_stale_lock_blocks_build(self):
        lock.lock_path(self.planfile).unlink()
        with self.assertRaises(OSError): b.build(self.planfile,self.output)
        self.save()
        self.plan['layers'][3]['text']='Changed after review'
        self.planfile.write_text(json.dumps(self.plan),encoding='utf-8')
        with self.assertRaises(ValueError): b.build(self.planfile,self.output)

    def test_contract_blocks_omitted_required_photo_and_changed_count(self):
        contract={'text':[{'layer_id':'caption','exact':self.plan['layers'][3]['text']}],
                  'images':[{'layer_id':'scene','source':'scene.png','sha256':lock.digest(self.root/'scene.png')}]}
        (self.root/'contract.json').write_text(json.dumps(contract))
        self.plan['content_contract']='contract.json'
        self.save()
        b.build(self.planfile,self.output)
        self.plan['layers'][3]['text']='1000 verified units'
        self.planfile.write_text(json.dumps(self.plan))
        with self.assertRaises(ValueError):lock.seal(self.planfile,replace=True)
        self.plan['layers'][3]['text']=contract['text'][0]['exact']
        del self.plan['layers'][1]
        self.planfile.write_text(json.dumps(self.plan))
        with self.assertRaises(ValueError):lock.seal(self.planfile,replace=True)

    def test_saved_file_audit_catches_moved_object_text_crop_and_notes(self):
        b.build(self.planfile,self.output)
        self.assertEqual(check.audit(self.planfile,self.output)['errors'],[])
        p=Presentation(self.output)
        p.slides[0].shapes[1].left+=914400
        p.slides[0].shapes[1].crop_left=.2
        p.slides[0].shapes[3].text='Wrong number'
        p.slides[0].notes_slide.notes_text_frame.text='unwanted note'
        p.save(self.output)
        errors=check.audit(self.planfile,self.output)['errors']
        self.assertIn('scene: x changed',errors)
        self.assertIn('scene: crop changed',errors)
        self.assertIn('caption: text changed',errors)
        self.assertIn('Unexpected speaker notes',errors)

    def test_repeat_build_has_identical_semantic_inventory(self):
        b.build(self.planfile,self.output)
        second=self.root/'second.pptx'
        b.build(self.planfile,second)
        a,c=i.inventory(self.output),i.inventory(second)
        self.assertEqual(a['slides'],c['slides'])
        self.assertEqual(a['media'],c['media'])
        self.assertEqual(check.audit(self.planfile,second)['errors'],[])

    def test_explicit_crop_and_line_spacing_roundtrip(self):
        self.plan['layers'][1]['crop']=[.125,0,.375,0]
        self.plan['layers'][3]['line_spacing_px']=40
        self.save()
        b.build(self.planfile,self.output)
        self.assertEqual(check.audit(self.planfile,self.output)['errors'],[])
        self.plan['layers'][1]['crop']=[0,0,0,0]
        self.save()
        with self.assertRaises(ValueError):b.build(self.planfile,self.root/'distorted.pptx')

    def test_rejects_blueprint_disguised_as_background(self):
        (self.root/'disguised.png').write_bytes((self.root/'poster.png').read_bytes())
        self.plan['layers'][1]['source']='disguised.png'
        self.planfile.write_text(json.dumps(self.plan))
        with self.assertRaises(ValueError):lock.seal(self.planfile,replace=True)

    def scope_pair(self):
        before, after = self.root/'before.png', self.root/'after.png'
        im=Image.new('RGB',(10,10))
        im.save(before)
        im.putpixel((2,3),(0,1,0))
        im.putpixel((7,8),(0,0,11))
        im.save(after)
        return before,after

    def test_scope_outside_boundary(self):
        r=scope.check(*self.scope_pair(),[[0,0,7,8]])
        self.assertEqual((r['inside_changed'],r['outside_changed'],r['outside_bbox']),(1,1,(7,8,8,9)))
        self.assertEqual(r['status'],'unexpected_change')

    def test_scope_union_no_double_count(self):
        r=scope.check(*self.scope_pair(),[[2,3,3,4],[2,3,8,9]])
        self.assertEqual((r['inside_changed'],r['outside_changed'],r['status']),(2,0,'localized'))

    def test_scope_no_change(self):
        self.assertEqual(scope.check(*self.scope_pair(),[[1,1,9,9]],11)['status'],'no_visible_change')

    def test_scope_rejects_blank_full_or_bad_boxes(self):
        a,b=self.scope_pair()
        for boxes in [[],[[0,0,10,10]],[[0,0,5,10],[5,0,10,10]],[[9,9,9,10]],[[0,0,11,10]],[[1,1,2.2,9]]]:
            with self.assertRaises(ValueError):scope.check(a,b,boxes)

    def test_scope_rejects_resize(self):
        a,b=self.scope_pair()
        Image.new('RGB',(20,20)).save(b)
        with self.assertRaises(ValueError):scope.check(a,b,[[0,0,1,1]])

    def test_tolerance_checks_every_channel_including_boundary(self):
        a=Image.new('RGB',(3,1))
        a.save(self.root/'source.png')
        a.putpixel((1,0),(0,10,0))
        a.putpixel((2,0),(0,0,11))
        a.save(self.root/'render.png')
        r=comparison.compare(self.root/'source.png',self.root/'render.png',self.root/'out',10)
        self.assertAlmostEqual(r['pixels_within_tolerance_fraction'],2/3)
        self.assertAlmostEqual(r['identical_pixels_fraction'],1/3)

    def test_tolerance_must_be_valid(self):
        for value in (-1,256,0.5,True):
            with self.assertRaises(ValueError):
                comparison.compare(None,None,None,value)

    def test_comparison_reports_even_one_channel_difference(self):
        Image.new('RGB',(200,100),(0,0,0)).save(self.root/'a.png')
        Image.new('RGB',(200,100),(0,0,1)).save(self.root/'b.png')
        result=comparison.compare(self.root/'a.png',self.root/'b.png',self.root/'compare')
        self.assertEqual(result['identical_pixels_fraction'],0)
        self.assertAlmostEqual(result['mean_absolute_channel_error_0_255'],1/3)

    def test_cjk_script_font_is_written_and_audited(self):
        from pptx.oxml.ns import qn
        self.plan['layers'][3]['text']='中文结果 24万'
        self.plan['layers'][3]['font']='Test CJK Font'
        self.save()
        b.build(self.planfile,self.output)
        p=Presentation(self.output)
        run=p.slides[0].shapes[3].text_frame.paragraphs[0].runs[0]
        rpr=run._r.find(qn('a:rPr'))
        self.assertEqual(rpr.find(qn('a:ea')).get('typeface'),'Test CJK Font')
        rpr.remove(rpr.find(qn('a:ea')))
        p.save(self.output)
        self.assertIn('caption: script font missing/changed',check.audit(self.planfile,self.output)['errors'])

    def protect_scene(self):
        self.plan['content_contract']='contract.json'
        self.contract={'images':[{'layer_id':'scene','source':'scene.png',
            'sha256':lock.digest(self.root/'scene.png'),'full_frame':True}]}
        (self.root/'contract.json').write_text(json.dumps(self.contract))

    def test_full_frame_blocks_implicit_and_explicit_crops(self):
        self.protect_scene()
        for crop in (None,[.125,0,.375,0],[0,0,0,0]):
            with self.subTest(crop=crop):
                if crop is not None: self.plan['layers'][1]['crop']=crop
                self.planfile.write_text(json.dumps(self.plan))
                with self.assertRaisesRegex(ValueError,'Full-frame'):
                    lock.seal(self.planfile,replace=True)

    def test_full_frame_contain_preserves_original_media_and_all_edges(self):
        self.protect_scene()
        self.plan['layers'][1]['fit']='contain'
        self.save()
        b.build(self.planfile,self.output)
        shape=Presentation(self.output).slides[0].shapes[1]
        self.assertEqual([shape.crop_left,shape.crop_top,shape.crop_right,shape.crop_bottom],[0,0,0,0])
        self.assertEqual(shape.image.blob,(self.root/'scene.png').read_bytes())
        self.assertAlmostEqual(shape.width/shape.height,2,places=5)
        self.assertEqual(check.audit(self.planfile,self.output)['errors'],[])

    def test_full_frame_matching_cover_is_allowed(self):
        self.protect_scene()
        self.plan['layers'][1]['h']=250
        self.save()
        lock.verify(self.planfile)

    def test_full_frame_rejects_canvas_clipping_including_rotation(self):
        self.protect_scene()
        scene=self.plan['layers'][1]
        scene.update(fit='contain',x=0,y=0,w=500,h=250)
        for changes in ({'x':-1,'rotation':0},{'x':0,'rotation':45}):
            with self.subTest(changes=changes):
                scene.update(changes)
                self.planfile.write_text(json.dumps(self.plan))
                with self.assertRaisesRegex(ValueError,'beyond canvas'):
                    lock.seal(self.planfile,replace=True)

    def test_full_frame_requires_original_hash_and_boolean_flag(self):
        self.protect_scene()
        self.plan['layers'][1]['fit']='contain'
        self.planfile.write_text(json.dumps(self.plan))
        item=self.contract['images'][0]
        del item['sha256']
        (self.root/'contract.json').write_text(json.dumps(self.contract))
        with self.assertRaisesRegex(ValueError,'original SHA256'):
            lock.seal(self.planfile,replace=True)
        item['full_frame']='false'
        (self.root/'contract.json').write_text(json.dumps(self.contract))
        with self.assertRaisesRegex(ValueError,'boolean'):
            lock.seal(self.planfile,replace=True)

    def test_text_geometry_is_fixed_without_automatic_resize(self):
        from pptx.enum.text import MSO_AUTO_SIZE
        b.build(self.planfile,self.output)
        tf=Presentation(self.output).slides[0].shapes[3].text_frame
        self.assertEqual(tf.auto_size,MSO_AUTO_SIZE.NONE)
        self.assertEqual(check.audit(self.planfile,self.output)['errors'],[])

    def test_audit_detects_text_layout_mutation(self):
        from pptx.util import Inches, Pt
        from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR
        b.build(self.planfile,self.output)
        p=Presentation(self.output);tf=p.slides[0].shapes[3].text_frame
        tf.margin_left=Inches(2);tf.word_wrap=False
        tf.auto_size=MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE;tf.vertical_anchor=MSO_ANCHOR.BOTTOM
        tf.paragraphs[0].space_after=Pt(20)
        p.save(self.output);errors=check.audit(self.planfile,self.output)['errors']
        self.assertIn('caption: text margins changed',errors)
        self.assertIn('caption: text layout/autofit changed',errors)
        self.assertIn('caption: paragraph spacing changed',errors)

    def test_audit_detects_picture_mask_and_transparency_mutation(self):
        from pptx.oxml.ns import qn
        from pptx.oxml.xmlchemy import OxmlElement
        b.build(self.planfile,self.output)
        p=Presentation(self.output);el=p.slides[0].shapes[1]._element
        el.find('.//'+qn('a:prstGeom')).set('prst','ellipse')
        alpha=OxmlElement('a:alphaModFix');alpha.set('amt','50000')
        el.find('.//'+qn('a:blip')).append(alpha)
        p.save(self.output);errors=check.audit(self.planfile,self.output)['errors']
        self.assertIn('scene: picture mask changed',errors)
        self.assertIn('scene: unexpected transparency transform',errors)


if __name__=='__main__': unittest.main()


class PhotoFrameTest(unittest.TestCase):
    def sample(self, alpha=255, shift=100, wrong=False, width=100):
        tool = load('check_photo_frames')
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            im = root/'test.png'
            Image.new('RGBA',(20,20),(42,55,88,alpha)).save(im)
            p = Presentation()
            s = p.slides.add_slide(p.slide_layouts[6])
            items = []
            for n,x in enumerate((0,shift)):
                pic = s.shapes.add_picture(str(im),x,0,width,100)
                items.append(dict(name=pic.name,slide=1,role='hero' if n==0 else 'support',source=im.name))
            deck = root/'deck.pptx'
            p.save(deck)
            path = root/'frames.json'
            path.write_text(json.dumps(items))
            if wrong:
                Image.new('RGB',(20,20),'white').save(im)
            return tool.check(deck,path)[1]['issues']

    def test_touching(self):
        self.assertEqual(self.sample(),[])

    def test_alpha(self):
        self.assertIn('transparent_pixels',self.sample(alpha=150))

    def test_wrong(self):
        self.assertIn('different_source',self.sample(wrong=True))

    def test_distortion(self):
        self.assertIn('distorted_aspect',self.sample(width=85))

    def test_overlap(self):
        self.assertTrue(any(s.startswith('overlaps:') for s in self.sample(shift=99)))
