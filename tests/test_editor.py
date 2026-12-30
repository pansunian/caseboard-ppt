"""In-memory originals and a locked synthetic page, independent of local references."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/caseboard-ppt/scripts'))
from build_pptx import build
from check_photo_frames import check
from plan_lock import seal
from verify_pptx import audit


class PortableEditor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.deck, self.plan, self.listing = root/'demo.pptx', root/'plan.json', root/'photos.json'
        Image.new('RGB', (320, 180), 'green').save(root/'scene.jpg')
        Image.new('RGB', (320, 180), 'white').save(root/'proof.png')
        self.hero = dict(type='image', id='scene', x=0, y=0, w=1600, h=900, source='scene.jpg', fit='cover')
        self.edge = dict(type='gradient', id='edge', x=0, y=0, w=800, h=900, angle=94,
                         stops=[[0,'ABCDEF',1],[60,'FFFFFF',.55],[78,'FFFFFF',0]])
        self.text = dict(type='text', id='amount', x=40,y=40,w=300,h=120,font='Arial',font_px=80,
                         text='12.5万人', runs=[dict(text='12.5'),dict(text='万人',font='SimHei',font_px=40)])
        self.detail = dict(self.hero, id='detail', x=1000, y=500, w=320, h=180)
        self.layers = [self.hero,self.edge,self.text,self.detail]
        self.photos = [dict(slide=1,name='detail',role='support',source='scene.jpg'),
                       dict(slide=1,name='scene',role='hero',backdrop=True,source='scene.jpg')]

    def create(self):
        self.plan.write_text(json.dumps(dict(canvas=dict(width=1600,height=900),
            slide=dict(width_in=13.333333,height_in=7.5),blueprint='proof.png',approval='Synthetic test only',
            layers=self.layers)),encoding='utf-8')
        seal(self.plan)
        build(self.plan,self.deck)

    def frames(self):
        self.listing.write_text(json.dumps(self.photos),encoding='utf-8')
        return check(self.deck,self.listing)

    def test_runs_roundtrip_and_edit(self):
        self.create()
        self.assertEqual(audit(self.plan,self.deck)['errors'],[])
        deck = Presentation(self.deck)
        shape=deck.slides[0].shapes[2]
        self.assertEqual(shape.text,'12.5万人')
        a,b=shape.text_frame.paragraphs[0].runs
        self.assertAlmostEqual(a.font.size.pt,48,delta=.02)
        self.assertAlmostEqual(b.font.size.pt,24,delta=.02)
        self.assertEqual(b.font.name,'SimHei')
        b.font.size=Pt(30)
        deck.save(self.deck)
        self.assertIn('amount: font size changed',audit(self.plan,self.deck)['errors'])

    def test_value_mismatch(self):
        self.text['runs'][1]['text']='人'
        with self.assertRaises(ValueError):self.create()
        self.assertFalse(self.deck.exists())

    def test_gradient_changed(self):
        self.create()
        deck=Presentation(self.deck)
        grad=deck.slides[0].shapes[1]._element.find('.//'+qn('a:gradFill'))
        self.assertEqual(grad.find(qn('a:lin')).get('ang'),'240000')
        self.assertEqual([n.get('val') for n in grad.iter(qn('a:alpha'))],['100000','55000','0'])
        grad.find('.//'+qn('a:alpha')).set('val','20000')
        deck.save(self.deck)
        self.assertIn('edge: gradient changed',audit(self.plan,self.deck)['errors'])

    def test_invalid_fade(self):
        self.edge['stops'][1][2]=1.2
        with self.assertRaises(ValueError):self.create()

    def test_two_fades(self):
        self.layers.append(dict(self.edge,id='extra'))
        with self.assertRaises(ValueError):self.create()

    def test_declared_full_frame_order(self):
        self.create()
        for _ in range(2):
            rows=self.frames()
            self.assertFalse(any(r['issues'] for r in rows))
            self.assertEqual(next(r for r in rows if r['name']=='scene')['review_overlays'],['detail'])
            self.photos.reverse()

    def test_covering_hero(self):
        self.layers.reverse()
        self.create()
        self.assertIn('overlaps:detail',self.frames()[1]['issues'])

    def test_partial_background(self):
        self.hero['w']=1500
        self.create()
        self.assertIn('backdrop_not_full_slide',self.frames()[1]['issues'])

    def test_real_overlap_remains(self):
        self.layers.append(dict(self.detail,id='other',x=1250))
        self.photos.append(dict(self.photos[0],name='other'))
        self.create()
        self.assertIn('overlaps:detail',self.frames()[2]['issues'])

    def test_bad_role(self):
        self.photos[0]['backdrop']=True
        self.create()
        with self.assertRaises(ValueError):self.frames()
