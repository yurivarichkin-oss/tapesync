from pathlib import Path

from mutagen.id3 import ID3, ID3NoHeaderError, TALB, TIT2, TPE1, TPE2

from .translit import translit


def clean_tags(path, fallback_title=""):
    """Лишає лише назву/виконавця/альбом, латиницею, ISO-8859-1, ID3v2.3 (+v1).

    Обкладинку й коментар прибирає — деякі магнітоли й плеєри на них зависають.
    """
    try:
        old = ID3(str(path))
    except ID3NoHeaderError:
        old = ID3()

    def txt(key):
        f = old.get(key)
        return translit(str(f.text[0])) if f is not None and f.text else ""

    new = ID3()
    title = txt("TIT2") or translit(fallback_title) or Path(path).stem
    new.add(TIT2(encoding=0, text=title[:64]))
    for key, cls in (("TPE1", TPE1), ("TPE2", TPE2), ("TALB", TALB)):
        v = txt(key)
        if v:
            new.add(cls(encoding=0, text=v[:64]))
    new.save(str(path), v1=2, v2_version=3)
