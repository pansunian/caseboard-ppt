from pathlib import Path
import unittest
import json
import subprocess
import sys
import tempfile
import importlib.util
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]/'skills/caseboard-ppt'
spec = importlib.util.spec_from_file_location('layout_frames', ROOT/'scripts/layout_frames.py')
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class Presets(unittest.TestCase):
    def test_frames(self):
        for code in "ABCDEF":
            for w,h in [(1280,720),(1920,1080),(3840,2160)]:
                for mirror in (True,False):
                    z = tool.frames(code,w,h,mirror)
                    self.assertTrue({'subject','title','copy','photos_1'} <= set(z))
                    self.assertEqual(tool.inspect(w,h,z),[])

    def test_mirror(self):
        for code in 'ABCDEF':
            for k,(l,t,r,b) in tool.frames(code).items():
                self.assertEqual(tool.frames(code,mirror=True)[k],[1920-r,t,1920-l,b])

    def test_collision(self):
        self.assertEqual(tool.inspect(100,100,dict(a=[0,0,50,50],b=[49,49,70,70])),[['overlap','a','b']])
        self.assertEqual(tool.inspect(100,100,dict(a=[0,0,50,50],b=[50,49,70,70])),[])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            tool.frames('F',1024,768)
        with self.assertRaises(ValueError):
            tool.inspect(10,10,{'p':[False,1,3,4]})
        self.assertEqual(tool.inspect(10,10,dict(face=[1,3,2,11])),[['bounds','face']])

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT/'scripts/layout_frames.py'), *args],
                              capture_output=True, text=True)

    def test_custom_canvas_without_preset(self):
        with tempfile.TemporaryDirectory() as work:
            f = Path(work)/'actual.json'
            for width, height in [(1200,1920), (1920,1200), (1080,1080)]:
                boxes = {'subject':[0,0,width,400],'photos':[0,400,width,height]}
                f.write_text(json.dumps(boxes), encoding='utf-8')
                result = self.run_cli('--size',str(width),str(height),'--check',str(f))
                self.assertEqual(result.returncode,0,result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report['boxes'], boxes)
                self.assertEqual(report['source'], 'actual')
                self.assertIsNone(report['code'])

    def test_custom_check_detects_conflicts_and_legacy_input(self):
        with tempfile.TemporaryDirectory() as work:
            f = Path(work)/'actual.json'
            f.write_text('{"sign":[0,0,40,60],"photo":[30,40,95,110]}',encoding='utf-8')
            for code in [[],['F']]:
                result = self.run_cli(*code,'--check',str(f),'--size','100','100')
                self.assertEqual(result.returncode,1,result.stderr)
                self.assertEqual(json.loads(result.stdout)['issues'],
                                 [['bounds','photo'],['overlap','sign','photo']])
            self.assertEqual(self.run_cli('--size','0','100','--check',str(f)).returncode,2)
            self.assertEqual(self.run_cli('--mirror','--check',str(f)).returncode,2)

    def test_preset_still_requires_16_9(self):
        self.assertEqual(self.run_cli().returncode,2)
        self.assertEqual(self.run_cli('A','--size','1920','1200').returncode,2)
        self.assertEqual(self.run_cli('A','--mirror').returncode,0)

    def test_diagram(self):
        root = ET.parse(ROOT/'assets/layout-presets.svg').getroot()
        self.assertEqual(len(root.findall('{*}g')),6)
        self.assertFalse(any(k.endswith('href') for el in root.iter() for k in el.attrib))
