import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1]/'skills/caseboard-ppt/scripts/check_transition.py'
spec = importlib.util.spec_from_file_location('check_transition', path)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class Gradient(unittest.TestCase):
    def test_angles(self):
        for angle, expected in ((96,True),(101,False)):
            rows = tool.check(1920,1080,angle,[(33,1),(35.5,.95),(38.5,.76),(43.5,.38),(49,.08),(52,0)],
                              [(555,y) for y in [0,540,1080]],[(1070,0)])
            self.assertEqual(all(r['ok'] for r in rows),expected)
            self.assertEqual(rows[2]['ok'],expected)

    def test_orientation_and_tint(self):
        rows = tool.check(100,100,270,[(25,1),(75,0)],[(95,0)],[(50,50),(10,10)])
        self.assertEqual([r['opacity'] for r in rows],[1,.5,0])
        self.assertFalse(rows[1]['ok'])

    def test_bad_stops(self):
        for stops in ([(2,1),(2,0)],[(20,0),(85,1)],[(20,1),(85,float('nan'))]):
            with self.assertRaises(ValueError):
                tool.check(100,100,90,stops,[(0,0)],[(100,100)])
