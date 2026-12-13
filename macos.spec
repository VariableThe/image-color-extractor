# PyInstaller spec for the Apple silicon application.
import os
import sysconfig
from importlib.metadata import distribution
from pathlib import Path

name = "Image Color Extractor"
version = os.environ["APP_VERSION"]
notices = [
    ("LICENSE", "Licenses"),
    (str(Path(sysconfig.get_path("stdlib")) / "LICENSE.txt"), "Licenses/Python"),
    ("build/notices", "Licenses"),
]
for package in ("numpy", "pillow", "pyinstaller"):
    dist = distribution(package)
    directory = next(
        Path(*p.parts[:2]) for p in dist.files
        if p.parts[0].endswith(".dist-info") and p.parts[1:2] == ("licenses",)
    )
    notices.append((str(dist.locate_file(directory)), f"Licenses/{package}"))

analysis = Analysis(["extract_color.py"], datas=notices)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz, analysis.scripts, [], exclude_binaries=True, name=name,
    console=False, target_arch="arm64",
)
collection = COLLECT(exe, analysis.binaries, analysis.datas, name=name)
app = BUNDLE(
    collection, name=f"{name}.app", version=version,
    bundle_identifier="io.github.VariableThe.image-color-extractor",
    info_plist={"CFBundleVersion": version, "LSMinimumSystemVersion": "15.0"},
)
