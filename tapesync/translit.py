import re
import unicodedata

_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "zh",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu",
    "я": "ya", "і": "i", "ї": "yi", "є": "ye", "ґ": "g",
}
_CYR_UK = {"г": "h", "и": "y"}  # українські варіанти, якщо в тексті є і/ї/є/ґ


def translit(s):
    """Кирилиця -> латиниця, решта не-ASCII символів видаляється."""
    uk = any(c in s.lower() for c in "іїєґ")
    out = []
    for ch in s:
        lo = ch.lower()
        if lo in _CYR:
            t = _CYR_UK[lo] if uk and lo in _CYR_UK else _CYR[lo]
            out.append(t.capitalize() if ch.isupper() else t)
        else:
            out.append(ch)
    s = unicodedata.normalize("NFKD", "".join(out)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip(" .")


_FORBIDDEN = re.compile(r'[<>"/\\?*\x00-\x1f]')  # заборонені у FAT32/exFAT/Windows


def latin_filename(s):
    """translit() для імен файлів/папок: без символів, заборонених на флешках.

    Важливо: yt-dlp замінює ':' '?' тощо на «широкі» аналоги (：？), а translit
    перетворює їх назад на звичайні — тому чистимо вже після транслітерації.
    """
    s = re.sub(r"\s*[:|]\s*", " - ", translit(s))
    s = _FORBIDDEN.sub("", s)
    return re.sub(r"\s+", " ", s).strip(" .")
