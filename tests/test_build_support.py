import unittest
from pathlib import Path
from unittest.mock import patch
import build_support


class BuildTests(unittest.TestCase):
    def test_build_script_disables_pip_cache(self):
        script = Path("BUILD_EXE.bat").read_text(encoding="utf-8")
        self.assertIn('set "PIP_NO_CACHE_DIR=1"', script)
        self.assertGreaterEqual(script.count("--no-cache-dir"), 2)

    def test_rejects_313_before_build(self):
        with patch.object(build_support.sys, 'platform', 'win32'), \
                patch.object(build_support.sys, 'version_info', (3, 13)):
            self.assertEqual(build_support.main(), 1)

    def test_accepts_python_312_windows(self):
        with patch.object(build_support.sys, 'platform', 'win32'), \
                patch.object(build_support.sys, 'version_info', (3, 12)):
            self.assertEqual(build_support.main(), 0)

    def test_exe_uses_stool_logo_icon(self):
        root = Path(__file__).resolve().parents[1]
        spec = (root / "SSTool+.spec").read_text(encoding="utf-8")
        self.assertIn("icon='assets/stool_logo.ico'", spec)
        icon = root / "assets" / "stool_logo.ico"
        self.assertTrue(icon.is_file())
        self.assertEqual(icon.read_bytes()[:4], b"\x00\x00\x01\x00")


if __name__ == "__main__":
    unittest.main()
