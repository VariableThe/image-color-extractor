# Image Color Extractor & Masker

A desktop GUI utility written in Python that allows you to extract specific colors from any image with adjustable tolerance and save transparent RGBA cutouts.

## ✨ Features

- **Interactive File Selection**: Easily pick any standard image file (`PNG`, `JPG`, `JPEG`, `BMP`, `WEBP`) using native file dialogs.
- **Visual Color Picker**: Select the exact target RGB color to isolate using a visual color chooser dialog.
- **Customizable Tolerance**: Set Euclidean color distance tolerance (0-255) to capture exact shades or broad color ranges.
- **Transparent Output**: Automatically masks out unselected background pixels to transparent RGBA and saves directly to PNG.

## macOS app

For Apple silicon Macs running macOS 15 or later, download
`Image-Color-Extractor-macos-arm64.zip` and its `.sha256` file from
[Releases](https://github.com/VariableThe/image-color-extractor/releases).
In the download folder, run
`shasum -a 256 -c Image-Color-Extractor-macos-arm64.zip.sha256` before unzipping.
Move **Image Color Extractor.app** to Applications and launch it to select an image.
The app includes Python, Tk, Pillow and NumPy.

The bundle is ad-hoc signed, not Developer ID signed or notarized. Gatekeeper may
prevent it from opening. The source instructions below are an alternative.

### Release checks

Pull requests to `main` and manual runs build and test the ZIP without publishing.
Pushing a `vMAJOR.MINOR.PATCH` tag also creates a GitHub release after those checks
pass. The [workflow](.github/workflows/macos.yml) lists the pinned build packages.
The smoke test starts Tk and verifies a synthetic PNG cutout without interactive dialogs.

## 🛠 Prerequisites

Make sure you have Python 3 installed along with `tkinter` (included with standard Python installations on macOS and Windows).

Install required dependencies:

```bash
pip install -r requirements.txt
```

## 🚀 Usage

Run the tool from your terminal:

```bash
python3 extract_color.py
```

### Workflow steps:
1. **Select Image**: A file chooser dialog pops up to pick your input image.
2. **Pick Color**: Use the interactive color picker dialog to choose the target color you want to keep.
3. **Set Tolerance**: Enter a numeric distance tolerance between `0` (exact match only) and `255` (default is `30`).
4. **Save Cutout**: Pick a destination filename to save the transparent PNG cutout.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
