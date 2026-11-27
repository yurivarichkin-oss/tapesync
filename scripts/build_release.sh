#!/bin/bash
# Збирає самостійний «TapeDeck.app» (Python, бібліотеки й ffmpeg усередині)
# і DMG для релізу на GitHub.
#
# Потрібно: macOS на Apple Silicon, Homebrew з ffmpeg, venv з requirements-dev.txt:
#   python3 -m venv venv && venv/bin/pip install -r requirements-dev.txt
#   ./scripts/build_release.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY=venv/bin/python
NAME="TapeDeck"
VERSION=$($PY -c 'import tapedeck; print(tapedeck.__version__)')
ARCH=$(uname -m)
APP="dist/$NAME.app"
DMG="dist/TapeDeck-$VERSION-$ARCH.dmg"

echo "▶ TapeDeck $VERSION ($ARCH)"
rm -rf build dist
mkdir -p build

echo "▶ ffmpeg"
$PY scripts/bundle_ffmpeg.py build/ffmpeg

echo "▶ іконка"
ICONSET=build/icon.iconset; mkdir -p "$ICONSET"
for s in 16 32 128 256 512; do
  $PY scripts/make_icon.py $s "$ICONSET/icon_${s}x${s}.png"
  $PY scripts/make_icon.py $((s*2)) "$ICONSET/icon_${s}x${s}@2x.png"
done
iconutil -c icns "$ICONSET" -o build/icon.icns

echo "▶ PyInstaller"
venv/bin/pyinstaller app.py --noconfirm --clean --log-level WARN \
  --windowed --name "$NAME" \
  --icon "$ROOT/build/icon.icns" \
  --osx-bundle-identifier io.github.yurivarichkin-oss.tapedeck \
  --specpath build --workpath build/pyinstaller --distpath dist \
  --add-data "$ROOT/tapedeck/templates:tapedeck/templates" \
  --add-data "$ROOT/tapedeck/static:tapedeck/static" \
  --add-data "$ROOT/build/ffmpeg:ffmpeg" \
  --add-data "$ROOT/THIRD_PARTY_NOTICES.md:." \
  --add-data "$ROOT/LICENSE:." \
  --collect-data yt_dlp_ejs \
  --copy-metadata yt-dlp

echo "▶ Info.plist і підпис"
PLIST="$APP/Contents/Info.plist"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$PLIST"
plutil -replace CFBundleVersion -string "$VERSION" "$PLIST"
plutil -replace CFBundleDisplayName -string "$NAME" "$PLIST"
plutil -replace LSMinimumSystemVersion -string "12.0" "$PLIST"
plutil -replace NSHumanReadableCopyright -string "© 2026 yurivarichkin-oss · MIT" "$PLIST"
plutil -replace LSApplicationCategoryType -string "public.app-category.music" "$PLIST"
# локальний (ad-hoc) підпис: без нього застосунок не запуститься на Apple Silicon
codesign --force --deep -s - "$APP"
codesign --verify --deep --strict "$APP"

echo "▶ DMG"
STAGE=build/dmg; mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -volname "$NAME $VERSION" -srcfolder "$STAGE" -ov -format UDZO -quiet "$DMG"

echo "✓ $(du -sh "$APP" | cut -f1)  $APP"
echo "✓ $(du -sh "$DMG" | cut -f1)  $DMG"
