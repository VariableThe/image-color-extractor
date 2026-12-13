#!/usr/bin/env bash
set -euo pipefail

[[ "$(uname -m)" == arm64 && "$(uname -s)" == Darwin ]]
: "${APP_VERSION:?Set APP_VERSION to the numeric release version}"
name="Image Color Extractor"
asset="Image-Color-Extractor-macos-arm64.zip"

# The python.org macOS distribution also bundles Tcl, Tk and OpenSSL.
mkdir -p build/notices
(
  cd build/notices
  curl -fsS --retry 2 https://raw.githubusercontent.com/tcltk/tcl/core-8-6-18/license.terms -o Tcl.txt
  curl -fsS --retry 2 https://raw.githubusercontent.com/tcltk/tk/core-8-6-18/license.terms -o Tk.txt
  curl -fsS --retry 2 https://raw.githubusercontent.com/openssl/openssl/openssl-3.5.9/LICENSE.txt -o OpenSSL.txt
  shasum -a 256 -c <<'EOF'
c0a69a2bfd757361ec7e6143973b103c90409316b49e9c88db26ad6388e79f16  Tcl.txt
2cde822b93ca16ae535c954b7dfe658b4ad10df2a193628d1b358f1765e8b198  Tk.txt
7d5450cb2d142651b8afa315b5f238efc805dad827d91ba367d8516bc9d49e7a  OpenSSL.txt
EOF
)

PYINSTALLER_STRICT_BUNDLE_CODESIGN_ERROR=1 python -m PyInstaller --noconfirm macos.spec
ditto -c -k --norsrc --keepParent "dist/$name.app" "$asset"

# Test the actual archive, outside the checkout, before making it available.
unzip -tq "$asset"
check="$(mktemp -d)"
ditto -x -k "$asset" "$check"
app="$check/$name.app"
plist="$app/Contents/Info.plist"
executable="$app/Contents/MacOS/$name"
plutil -lint "$plist"
[[ "$(plutil -extract CFBundleIdentifier raw "$plist")" == io.github.VariableThe.image-color-extractor ]]
[[ "$(plutil -extract CFBundleShortVersionString raw "$plist")" == "$APP_VERSION" ]]
[[ "$(plutil -extract CFBundleVersion raw "$plist")" == "$APP_VERSION" ]]
[[ "$(plutil -extract CFBundleExecutable raw "$plist")" == "$name" ]]
[[ -x "$executable" && "$(lipo -archs "$executable")" == arm64 ]]
for notice in LICENSE Python/LICENSE.txt Tcl.txt Tk.txt OpenSSL.txt numpy/LICENSE.txt pillow/LICENSE pyinstaller/COPYING.txt; do
  [[ -s "$app/Contents/Resources/Licenses/$notice" ]]
done
codesign --verify --deep --strict "$app"
(
  cd "$check"
  unset PYTHONHOME PYTHONPATH TCL_LIBRARY TK_LIBRARY
  python -c 'import subprocess, sys; subprocess.run([sys.argv[1], "--smoke-test"], check=True, timeout=60)' "$executable"
)
shasum -a 256 "$asset" > "$asset.sha256"
