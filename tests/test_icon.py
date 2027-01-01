import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]


class IconTests(unittest.TestCase):
    def test_icon_assets_exist_and_have_expected_sizes(self):
        png_path = ROOT / "assets" / "icon.png"
        ico_path = ROOT / "assets" / "icon.ico"
        self.assertTrue(png_path.is_file())
        self.assertTrue(ico_path.is_file())

        with Image.open(png_path) as png:
            self.assertEqual(png.size, (256, 256))
            self.assertEqual(png.mode, "RGBA")

        with Image.open(ico_path) as ico:
            self.assertEqual(ico.format, "ICO")
            sizes = ico.ico.sizes()
            self.assertIn((16, 16), sizes)
            self.assertIn((48, 48), sizes)
            self.assertIn((256, 256), sizes)

    def test_pyinstaller_spec_uses_custom_icon(self):
        spec_text = (ROOT / "game_launcher.spec").read_text(encoding="utf-8")
        self.assertIn("ICON_PATH", spec_text)
        self.assertIn("icon=ICON_PATH", spec_text)
        self.assertIn("'assets'", spec_text)


if __name__ == "__main__":
    unittest.main()
