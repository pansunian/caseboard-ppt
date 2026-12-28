"""File-level checks on synthetic images only."""
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/caseboard-ppt/scripts'))
from check_preview import inspect_preview


class PreviewTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.board = Path(temp.name) / '设计稿.png'
        self.layer = self.board.with_name('title.png')
        Image.new('RGB', (640, 400), 'red').save(self.board)

    def test_custom_award_size(self):
        report = inspect_preview(self.board, '8:5', '640x400')
        self.assertEqual(report['errors'] + report['warnings'], [])
        self.assertEqual(report['visual_review'], 'required')

    def test_low_res_advisory(self):
        report = inspect_preview(self.board, '16:10')
        self.assertTrue(report['warnings'])
        self.assertFalse(report['errors'])

    def test_constraints(self):
        self.assertTrue(inspect_preview(self.board, '16:9')['errors'])
        self.assertTrue(inspect_preview(self.board, '16:10', '1920x1200')['errors'])
        with self.assertRaises(ValueError):
            inspect_preview(self.board, '16:0')

    def test_exif_orientation(self):
        exif = Image.Exif()
        exif[274] = 6
        photo = self.board.with_suffix('.jpg')
        Image.new('RGB', (400, 640)).save(photo, exif=exif)
        report = inspect_preview(photo, '16:10', '640x400')
        self.assertFalse(report['errors'])
        self.assertTrue(report['warnings'])

    def test_bad_layers(self):
        for alpha in (0, 255):
            Image.new('RGBA', (2, 2), (0, 0, 0, alpha)).save(self.layer)
            self.assertTrue(inspect_preview(self.board, '16:10', layers=[self.layer])['errors'])

    def test_real_transparency(self):
        im = Image.new('RGBA', (2, 2))
        im.putpixel((1, 1), (0, 0, 0, 255))
        im.save(self.layer)
        self.assertFalse(inspect_preview(self.board, '16:10', layers=[self.layer])['errors'])

    def test_invisible_preview(self):
        Image.new('RGBA', (80, 100)).save(self.board)
        self.assertTrue(inspect_preview(self.board, '4:5')['errors'])
