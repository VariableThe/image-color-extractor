import sys
from io import BytesIO
from tkinter import Tk, colorchooser, filedialog, messagebox, simpledialog

import numpy as np
from PIL import Image, ImageColor


_ORIENTATION_TRANSFORMS = {
    2: Image.Transpose.FLIP_LEFT_RIGHT,
    3: Image.Transpose.ROTATE_180,
    4: Image.Transpose.FLIP_TOP_BOTTOM,
    5: Image.Transpose.TRANSPOSE,
    6: Image.Transpose.ROTATE_270,
    7: Image.Transpose.TRANSVERSE,
    8: Image.Transpose.ROTATE_90,
}


def _upright(image):
    # Only the pixels survive masking. Rewriting unrelated, damaged EXIF fields
    # can fail even when the orientation itself is readable.
    try:
        orientation = image.getexif().get(0x0112)
        transform = _ORIENTATION_TRANSFORMS.get(orientation)
    except Exception:  # Pillow raises several error types on malformed EXIF.
        return image
    return image if transform is None else image.transpose(transform)


def extract_color(image_path, hex_color, tolerance):
    """Keep the original RGBA pixels inside the inclusive RGB distance limit."""
    with Image.open(image_path) as image:
        image.load()  # Pixel decode errors must still reach the caller.
        pixels = np.array(_upright(image).convert("RGBA"))

    # A single squared channel difference can exceed int16.
    target = np.array(ImageColor.getrgb(hex_color), dtype=np.int32)
    delta = pixels[:, :, :3] - target
    squared_distance = np.einsum("ijk,ijk->ij", delta, delta)
    pixels[squared_distance > tolerance**2] = 0
    cutout = Image.fromarray(pixels)
    # Kept pixels are unchanged, so an RGB color profile still describes them.
    profile = image.info.get("icc_profile")
    if profile and profile[16:20] == b"RGB ":  # ICC header field: data color space
        cutout.info["icc_profile"] = profile
    return cutout


def run_dialogs():
    image_path = filedialog.askopenfilename(
        title="Select an image",
        filetypes=[("Image Files", ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.webp"))],
    )
    if not image_path:
        print("No image selected.")
        return

    hex_color = colorchooser.askcolor(title="Pick a color")[1]
    if not hex_color:
        print("No color selected.")
        return

    tolerance = simpledialog.askinteger(
        "Tolerance", "Enter tolerance (0-255):", initialvalue=30, minvalue=0, maxvalue=255
    )
    if tolerance is None:
        print("No tolerance selected.")
        return

    try:
        output = extract_color(image_path, hex_color, tolerance)
        save_path = filedialog.asksaveasfilename(
            title="Save extracted image", defaultextension=".png", filetypes=[("PNG", "*.png")]
        )
        if save_path:
            output.save(save_path, format="PNG")
            print(f"Saved to {save_path}")
        else:
            print("Save cancelled.")
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        messagebox.showerror("Image Color Extractor", str(error))


def smoke_test():
    """Exercise the frozen app's image codecs and masking without opening dialogs."""
    source = BytesIO()
    image = Image.new("RGBA", (3, 1))
    image.putdata([(255, 0, 0, 128), (252, 4, 0, 67), (0, 255, 255, 255)])
    image.save(source, format="PNG")
    output = BytesIO()
    extract_color(source, "#ff0000", 5).save(output, format="PNG")
    with Image.open(output) as result:
        expected = [(255, 0, 0, 128), (252, 4, 0, 67), (0, 0, 0, 0)]
        if result.mode != "RGBA" or [result.getpixel((x, 0)) for x in range(3)] != expected:
            raise RuntimeError("Unexpected color mask")


def main():
    root = Tk()
    root.withdraw()
    try:
        if sys.argv[1:] == ["--smoke-test"]:
            root.update_idletasks()
            smoke_test()
        else:
            run_dialogs()
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
