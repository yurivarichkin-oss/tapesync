"""Мова інтерфейсу: українська (ключі) або англійська. Сторінка надсилає X-Lang з кожним запитом."""

LANG = "uk"

EN = {
    "Не вдалось відформатувати: {e}": "Couldn't format: {e}",
    "Не вдалось відкрити вікно вибору: {e}": "Couldn't open the folder picker: {e}",
    "Не вдалось відкрити Finder: {e}": "Couldn't open Finder: {e}",
    "Не вдалось вилучити: {e}": "Couldn't eject: {e}",
    "Не вказано плейлист": "No playlist given",
    "Не вдалось отримати треки: {e}": "Couldn't get tracks: {e}",
    "Плейлист порожній або недоступний": "The playlist is empty or unavailable",
    "Обери браузер із cookies, щоб побачити свою бібліотеку.": "Pick a browser with cookies to see your library.",
    "Не вдалось прочитати бібліотеку. Встав посилання на плейлисти в поле «Додаткові посилання» (лайки: ...playlist?list=LM).":
        "Couldn't read your library. Paste playlist links into “Extra links” (likes: ...playlist?list=LM).",
    "Вибери плейлисти або встав посилання": "Select playlists or paste links",
    "Не можу створити папку: {e}": "Can't create the folder: {e}",
    "Флешка заповнена. Записано нових треків: {new}.": "The drive is full. New tracks written: {new}.",
    "Зупинено. Записано нових треків: {new}.": "Stopped. New tracks written: {new}.",
    "Готово! Нових треків: {new}.": "Done! New tracks: {new}.",
    " Можна вилучати флешку.": " You can eject the drive.",
    "Папку не знайдено": "Folder not found",
    "Невідоме завдання": "Unknown job",
    "❤ Liked Music (лайкнуті)": "❤ Liked Music",
    "{n} ГБ": "{n} GB",
    "✗ Не вдалось прочитати {url}: {e}": "✗ Couldn't read {url}: {e}",
    "✗ Порожній або недоступний плейлист: {url}": "✗ Empty or unavailable playlist: {url}",
    "✗ Вибрані треки не знайдені в плейлисті: {url}": "✗ Selected tracks not found in the playlist: {url}",
    "▶ {title}: {n} треків · до завантаження: {todo}, вже є: {skipped}":
        "▶ {title}: {n} tracks · to download: {todo}, already there: {skipped}",
    "💾 Може не вистачити місця: потрібно ≈{need}, вільно {free} (влізе ≈{fits} з {count} треків).":
        "💾 There may not be enough space: needs ≈{need}, free {free} (≈{fits} of {count} tracks fit).",
    "  нових: {new}, вже було: {skipped}": "  new: {new}, already there: {skipped}",
    "💾 Місце на диску закінчилось. Усі завершені треки збережено.": "💾 The drive is full. All finished tracks are saved.",
    "⏹ Зупинено. Усі завершені треки збережено, пошкоджених файлів нема.": "⏹ Stopped. All finished tracks are saved, no broken files.",
    "Готово.": "Done.",
    "⚠ не скачано: {title} (причину дивись у ✗ вище)": "⚠ not downloaded: {title} (see the ✗ above for why)",
    "✓ готово: {name}": "✓ done: {name}",
    "✗ Помилка: {e}": "✗ Error: {e}",
    "⚠ теги не очищено: {e}": "⚠ tags not cleaned: {e}",
    "🗑 видалено: {name}": "🗑 removed: {name}",
    "⚠ не вдалось видалити {name}: {e}": "⚠ couldn't remove {name}: {e}",
    "невідомо": "unknown",
    "Невідомий формат": "Unknown format",
    "Некоректний диск": "Invalid disk",
    "Диск не знайдено серед зовнішніх флешок": "Disk not found among external drives",
    "Це не зовнішній фізичний диск — форматування заборонено": "This isn't an external physical disk — formatting is not allowed",
    "Обери папку для музики": "Choose a folder for music",
    "Йде завантаження": "Download in progress",
    "Закрити зараз? Трек, що завантажується, доведеться скачати знову.":
        "Quit now? The track being downloaded will have to be downloaded again.",
}


def set_lang(code):
    global LANG
    LANG = "en" if code == "en" else "uk"


def t(text, **kw):
    s = EN.get(text, text) if LANG == "en" else text
    return s.format(**kw) if kw else s
