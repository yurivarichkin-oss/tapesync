#!/bin/bash
# Запуск YTM Manager. Подвійний клік у Finder, ./YTMManager.command у терміналі або через YTMManager.app.
# Аргументи передаються в app.py (наприклад, --browser).
cd "$(dirname "$0")" || exit 1

fail() {
  if [ -t 1 ]; then
    echo "$1"; read -r
  else  # запуск з YTMManager.app — терміналу нема, показуємо вікно
    osascript -e "display alert \"YTM Manager\" message \"$1\" as critical" >/dev/null
  fi
  exit 1
}

# Потрібен Python 3.10+ (yt-dlp не підтримує старіші версії)
PY=""
for c in /opt/homebrew/bin/python3 /usr/local/bin/python3 python3; do
  if command -v "$c" >/dev/null 2>&1 &&
     "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
    PY="$c"; break
  fi
done
[ -n "$PY" ] || fail "Потрібен Python 3.10 або новіший: brew install python"

# .app запускається без PATH з Homebrew — додаємо, щоб yt-dlp знайшов ffmpeg
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
command -v ffmpeg >/dev/null 2>&1 || fail "Потрібен ffmpeg: brew install ffmpeg"

if [ ! -d venv ]; then
  echo "Перший запуск: створюю віртуальне середовище…"
  "$PY" -m venv venv || fail "Не вдалось створити віртуальне середовище"
fi
# доставляє нові залежності (швидко, якщо все вже встановлено)
venv/bin/pip install -q --disable-pip-version-check -r requirements.txt || fail "Не вдалось встановити залежності (є інтернет?)"
# yt-dlp оновлюємо щоразу, бо YouTube часто ламає завантаження
venv/bin/pip install -U -q --disable-pip-version-check "yt-dlp[default]"
exec venv/bin/python app.py "$@"
