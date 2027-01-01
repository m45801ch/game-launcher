import unittest
from pathlib import Path

from version import (
    APP_DISPLAY_VERSION,
    APP_VERSION,
    APP_VERSION_TUPLE,
    PACKAGE_NAME,
)


class VersionTests(unittest.TestCase):
    def test_current_version_is_1_12(self):
        self.assertEqual(APP_VERSION, "1.12")
        self.assertEqual(APP_DISPLAY_VERSION, "v1.12")
        self.assertEqual(APP_VERSION_TUPLE, (1, 0, 12, 0))
        self.assertEqual(PACKAGE_NAME, "game_launcher_v1.12")

    def test_pyinstaller_spec_uses_versioned_package_name(self):
        spec_text = (Path(__file__).resolve().parents[1] / "game_launcher.spec").read_text(
            encoding="utf-8"
        )

        self.assertIn("from version import", spec_text)
        self.assertIn("name=PACKAGE_NAME", spec_text)
        self.assertIn("filevers=APP_VERSION_TUPLE", spec_text)
        self.assertIn("prodvers=APP_VERSION_TUPLE", spec_text)
        self.assertIn("version=VS_VERSION_INFO", spec_text)
        self.assertIn("exclude_binaries=True", spec_text)
        self.assertIn("COLLECT(", spec_text)

    def test_launcher_uses_shared_display_version(self):
        import game_launcher

        self.assertEqual(game_launcher.APP_DISPLAY_VERSION, "v1.12")


if __name__ == "__main__":
    unittest.main()
