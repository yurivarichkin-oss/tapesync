"""Приведення вже наявних файлів у папці до латиниці."""
from pathlib import Path

from .storage import latin_rename, load_manifest, save_manifest
from .tags import clean_tags
from .translit import latin_filename


def latinize_dir(out_dir):
    """Перейменовує папки/mp3 латиницею й спрощує теги; оновлює маніфест.

    Повертає (кількість оброблених файлів, список помилок).
    """
    root = Path(out_dir)
    moved, done, errors = {}, 0, []
    for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        old_dir = d.name
        nd = d.with_name(latin_filename(d.name) or d.name)
        if nd != d and not nd.exists():
            d.rename(nd)
        else:
            nd = d
        for f in sorted(nd.glob("*.mp3")):
            if f.name.startswith("._"):  # службові файли macOS на FAT-флешках
                continue
            old_name = f.name
            try:
                target = latin_rename(f, f.stem)
                clean_tags(target, target.stem)
                moved[f"{old_dir}/{old_name}"] = f"{nd.name}/{target.name}"
                done += 1
            except Exception as ex:  # noqa: BLE001
                errors.append(f"{old_name}: {ex}")
    m = load_manifest(out_dir)
    for files in m.values():
        for vid, rel in list(files.items()):
            if rel in moved:
                files[vid] = moved[rel]
    try:
        save_manifest(out_dir, m)
    except OSError:
        pass
    return done, errors
