#!/bin/bash
# Створює YTMManager.app — запуск у власному вікні з Launchpad/Dock, без Терміналу.
# Застосунок посилається на цю папку проєкту: якщо її перемістити, запустіть скрипт знову.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/YTMManager.app"
[ -x "$ROOT/venv/bin/python" ] || { echo "Спершу запустіть YTMManager.command (створить venv)"; exit 1; }

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>YTM Manager</string>
  <key>CFBundleDisplayName</key><string>YTM Manager</string>
  <key>CFBundleIdentifier</key><string>local.ytmmanager</string>
  <key>CFBundleExecutable</key><string>YTMManager</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST

{
  echo '#!/bin/bash'
  echo "exec $(printf %q "$ROOT/YTMManager.command") \"\$@\" >>\"\$HOME/Library/Logs/YTMManager.log\" 2>&1"
} > "$APP/Contents/MacOS/YTMManager"
chmod +x "$APP/Contents/MacOS/YTMManager"

# іконка
ICONSET="$(mktemp -d)/icon.iconset"; mkdir -p "$ICONSET"
for s in 16 32 128 256 512; do
  "$ROOT/venv/bin/python" "$ROOT/scripts/make_icon.py" $s "$ICONSET/icon_${s}x${s}.png"
  "$ROOT/venv/bin/python" "$ROOT/scripts/make_icon.py" $((s*2)) "$ICONSET/icon_${s}x${s}@2x.png"
done
iconutil -c icns "$ICONSET" -o "$APP/Contents/Resources/icon.icns"
rm -rf "$(dirname "$ICONSET")"

touch "$APP"  # щоб Finder перечитав іконку
# локальний підпис: без нього macOS не може видати застосунку дозволи.
# Після перезбирання дозвіл «Повний доступ до диска» треба видати заново.
codesign --force --deep -s - "$APP"
echo "Готово: $APP"
echo "Перетягніть його в «Програми» або в Dock. Лог: ~/Library/Logs/YTMManager.log"
case "$ROOT" in "$HOME"/Desktop/*|"$HOME"/Documents/*|"$HOME"/Downloads/*)
  echo "⚠ Проєкт у захищеній папці: дайте YTM Manager «Повний доступ до диска»"
  echo "  (Системні параметри → Приватність і безпека → Повний доступ до диска → +)";;
esac
