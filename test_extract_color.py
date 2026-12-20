import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageCms

import extract_color as app


class ExtractorTests(unittest.TestCase):
    def test_dialog_workflow(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test input.png"
            destination = Path(folder) / "test cutout.png"
            image = Image.new("RGBA", (2, 1))
            image.putdata([(1, 2, 3, 90), (1, 2, 4, 255)])
            image.save(source)
            with (
                patch.object(app.filedialog, "askopenfilename", return_value=str(source)),
                patch.object(app.colorchooser, "askcolor", return_value=((1, 2, 3), "#010203")),
                patch.object(app.simpledialog, "askinteger", return_value=0),
                patch.object(app.filedialog, "asksaveasfilename", return_value=str(destination)),
            ):
                app.run_dialogs()
            with Image.open(destination) as result:
                self.assertEqual(result.format, "PNG")
                self.assertEqual(result.getpixel((0, 0)), (1, 2, 3, 90))
                self.assertEqual(result.getpixel((1, 0)), (0, 0, 0, 0))

    def test_tolerance_255_is_not_unlimited(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test.bmp"
            image = Image.new("RGB", (2, 1))
            image.putdata([(255, 0, 0), (255, 1, 0)])
            image.save(source)
            result = app.extract_color(source, "#000000", 255)
            self.assertEqual(result.getpixel((0, 0)), (255, 0, 0, 255))
            self.assertEqual(result.getpixel((1, 0)), (0, 0, 0, 0))

    def test_cancel_does_not_read_an_image(self):
        with (
            patch.object(app.filedialog, "askopenfilename", return_value=""),
            patch.object(app.colorchooser, "askcolor") as color,
            patch.object(app, "extract_color") as extract,
        ):
            app.run_dialogs()
            color.assert_not_called()
            extract.assert_not_called()

    def test_rgb_color_profile_is_kept(self):
        rgb_profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        gray_profile = bytes(16) + b"GRAY" + bytes(108)  # Header of a grayscale profile.
        for mode, profile, expected in (("RGB", rgb_profile, rgb_profile), ("L", gray_profile, None)):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "test.png"
                destination = Path(folder) / "test cutout.png"
                Image.new(mode, (2, 1)).save(source, icc_profile=profile)
                app.extract_color(source, "#000000", 0).save(destination, format="PNG")
                with Image.open(destination) as result:
                    self.assertEqual(result.info.get("icc_profile"), expected)


if __name__ == "__main__":
    unittest.main()
