"""Робота з файлами в папці призначення: маніфест і перейменування."""
import json
from pathlib import Path

from .config import MANIFEST
from .translit import latin_filename


LEGACY_MANIFEST = ".ytm_manifest.json"  # назва з часів «YTM Manager» (до 1.1)


def load_manifest(out_dir):
    for name in (MANIFEST, LEGACY_MANIFEST):
        try:
            return json.loads((Path(out_dir) / name).read_text())
        except (OSError, ValueError):
            continue
    return {}


def save_manifest(out_dir, m):
    (Path(out_dir) / MANIFEST).write_text(json.dumps(m, ensure_ascii=False, indent=1))
    (Path(out_dir) / LEGACY_MANIFEST).unlink(missing_ok=True)  # перейшли на нову назву


def unique_path(p):
    """Шлях, що ще не існує: name.mp3 -> name_2.mp3 -> name_3.mp3 …"""
    q, i = p, 2
    while q.exists():
        q = p.with_name(f"{p.stem}_{i}{p.suffix}")
        i += 1
    return q


def latin_rename(path, fallback):
    """Перейменовує файл латиницею (без перезапису чужих файлів). Повертає новий шлях."""
    path = Path(path)
    target = path.with_name((latin_filename(path.stem) or fallback) + path.suffix)
    if target == path:
        return path
    target = unique_path(target)
    path.rename(target)
    return target
