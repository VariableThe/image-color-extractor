import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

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

    def test_photo_orientation_is_applied(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test photo.jpg"
            image = Image.new("RGB", (16, 8), (0, 0, 255))
            image.paste((255, 0, 0), (0, 0, 8, 8))
            exif = Image.Exif()
            exif[0x0112] = 6  # Orientation: viewers show it rotated 90 degrees clockwise.
            image.save(source, exif=exif, quality=100, subsampling=0)
            result = app.extract_color(source, "#ff0000", 30)
            self.assertEqual(result.size, (8, 16))
            self.assertEqual(result.getpixel((4, 4))[3], 255)
            self.assertEqual(result.getpixel((4, 12)), (0, 0, 0, 0))

    def test_unreadable_exif_keeps_the_stored_orientation(self):
        rewrite_fails = (  # Orientation 6, plus a Make tag stored as a rational.
            b"MM\x00*" + struct.pack(">IH", 8, 2)
            + struct.pack(">HHII", 0x010F, 5, 1, 38)
            + struct.pack(">HHIHHI", 0x0112, 3, 1, 6, 0, 0)
            + struct.pack(">II", 1, 2)
        )
        for exif in (b"not a TIFF header", b"MM\x00*", rewrite_fails):
            with self.subTest(exif=exif), tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "test.png"
                Image.new("RGB", (2, 1), (255, 0, 0)).save(source, exif=exif)
                result = app.extract_color(source, "#ff0000", 0)
                self.assertEqual(result.size, (2, 1))
                self.assertEqual(result.getpixel((1, 0)), (255, 0, 0, 255))

    def test_cancel_does_not_read_an_image(self):
        with (
            patch.object(app.filedialog, "askopenfilename", return_value=""),
            patch.object(app.colorchooser, "askcolor") as color,
            patch.object(app, "extract_color") as extract,
        ):
            app.run_dialogs()
            color.assert_not_called()
            extract.assert_not_called()


if __name__ == "__main__":
    unittest.main()
