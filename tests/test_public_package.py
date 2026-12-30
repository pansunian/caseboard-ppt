"""Behavioral checks for both public ZIP entry points, using synthetic files."""
import contextlib
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_release
from export_public_zip import export_zip


class PublicRelease(unittest.TestCase):
    def test_public_outputs_are_identical_and_exclude_user_material(self):
        with tempfile.TemporaryDirectory() as path:
            work = Path(path)
            skill = shutil.copytree(build_release.SKILL, work / "caseboard-ppt",
                                    ignore=shutil.ignore_patterns("local-references", "_legacy", "boards"))
            for name in ("local-references/README.md", "local-references/index.md",
                         "references/_legacy/old.md", "assets/boards/rejected.png",
                         "local-references/photos/client.png", ".env"):
                f = skill / name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(b"private-material-fixture")
            with patch.object(build_release, "ROOT", work), patch.object(build_release, "SKILL", skill):
                with contextlib.redirect_stdout(io.StringIO()):
                    release = build_release.build()
            separate = work / "export.zip"
            export_zip(separate, skill)
            self.assertEqual(release.read_bytes(), separate.read_bytes())
            with ZipFile(release) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("caseboard-ppt/SKILL.md", archive.namelist())
                self.assertEqual([n for n in archive.namelist() if "/local-references/" in n],
                                 ["caseboard-ppt/local-references/README.md"])
                for name in archive.namelist():
                    self.assertTrue(name.startswith("caseboard-ppt/"))
                    self.assertNotIn(b"private-material-fixture", archive.read(name))

    def test_reject_unexpected_payload(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path) / "caseboard-ppt"
            root.mkdir()
            (root / "unused-photo.jpg").write_bytes(b"fixture")
            with self.assertRaises(ValueError):
                export_zip(Path(path) / "example.zip", root)
