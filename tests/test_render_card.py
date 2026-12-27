import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import render_card as renderer


class RenderCardTests(unittest.TestCase):
    def test_official_bundled_font_and_japanese_glyphs(self):
        path = Path(renderer.find_font())
        self.assertEqual(path, ROOT / "assets/fonts/DotGothic16-Regular.ttf")
        font = ImageFont.truetype(str(path), 48)
        self.assertEqual(font.getname()[0], "DotGothic16")
        chars = "日語あア夢"
        masks = [bytes(font.getmask(c)) for c in chars]
        self.assertEqual(len(set(masks)), len(chars))
        self.assertTrue(all(any(mask) for mask in masks))

    def test_default_render_portrait_and_landscape(self):
        with tempfile.TemporaryDirectory() as tmp:
            for width, height in ((720, 1280), (960, 720)):
                out = Path(tmp) / f"{width}.png"
                renderer.render("毎回プロンプトを\n書いてるの？", out, width, height)
                with Image.open(out) as im:
                    self.assertEqual(im.size, (width, height))
                    crop = im.crop((width // 12 + 8, height // 3 + 8,
                                    width - width // 12 - 8, height // 3 + height // 4 - 8))
                    self.assertIn(renderer.INK, crop.getdata())

    def test_cli_works_outside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/render_card.py"),
                 "--text", "日本語のテスト", "--out", "card.png"],
                cwd=tmp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(tmp) / "card.png").is_file())

    def test_missing_bundled_font_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(renderer, "BUNDLED_FONT", Path(tmp) / "missing.ttf"):
                with self.assertRaisesRegex(FileNotFoundError, "Bundled DotGothic16"):
                    renderer.render("日本語", Path(tmp) / "fail.png")

    def test_explicit_font_override_and_invalid_path(self):
        self.assertEqual(renderer.resolve_font(str(renderer.BUNDLED_FONT)), str(renderer.BUNDLED_FONT))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(FileNotFoundError, "Font file not found"):
                renderer.render("日本語", Path(tmp) / "fail.png", font_path=Path(tmp) / "missing.ttf")

    def test_overlong_text_fails_rather_than_overflows(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Text does not fit"):
                renderer.render("日本語" * 100, Path(tmp) / "fail.png")


if __name__ == "__main__":
    unittest.main()
