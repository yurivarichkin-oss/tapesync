"""Автооновлення yt-dlp у зібраному застосунку.

YouTube часто змінюється, і старий yt-dlp перестає качати. У .app немає pip, тому
свіжий yt-dlp (офіційний zip-реліз з GitHub) зберігається в Application Support
і підключається замість вбудованого під час наступного запуску.
"""
import hashlib
import importlib.metadata
import json
import re
import shutil
import ssl
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from .config import APP_SUPPORT

ZIP = APP_SUPPORT / "yt-dlp.zip"
RELEASES = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
STATE = {"updated_to": None}  # для інтерфейсу: «оновлено, перезапусти»


def _zip_version():
    try:
        with zipfile.ZipFile(ZIP) as z:
            src = z.read("yt_dlp/version.py").decode()
        return re.search(r"__version__ = '([^']+)'", src).group(1)
    except Exception:  # noqa: BLE001
        return None


def _bundled_version():
    try:
        return importlib.metadata.version("yt-dlp")
    except importlib.metadata.PackageNotFoundError:
        return "0"


def activate():
    """Викликати ДО першого import yt_dlp: підключає завантажений yt-dlp, якщо він новіший
    за вбудований. Застарілий чи зіпсований архів видаляється."""
    if not ZIP.exists():
        return
    zv = _zip_version()
    if not zv or _ver(zv) <= _ver(_bundled_version()):
        ZIP.unlink(missing_ok=True)
        return
    sys.path.insert(0, str(ZIP))
    try:
        import yt_dlp
        ok = str(ZIP) in (yt_dlp.__file__ or "")
    except Exception:  # noqa: BLE001
        ok = False
    if not ok:  # повертаємось до вбудованого yt-dlp
        sys.path.remove(str(ZIP))
        for m in [m for m in sys.modules if m == "yt_dlp" or m.startswith("yt_dlp.")]:
            del sys.modules[m]
        ZIP.unlink(missing_ok=True)


def _ctx():
    import certifi
    return ssl.create_default_context(cafile=certifi.where())


def _get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "YTM-Manager"})
    with urllib.request.urlopen(req, timeout=timeout, context=_ctx()) as r:
        return r.read()


def _ver(v):
    return tuple(int(x) for x in v.split(".") if x.isdigit())


def check_and_update(log=print):
    """Завантажує новий yt-dlp, якщо він вийшов. Застосовується після перезапуску."""
    import yt_dlp.version
    current = yt_dlp.version.__version__
    try:
        rel = json.loads(_get(RELEASES))
        latest = rel["tag_name"]
        if _ver(latest) <= _ver(current):
            return
        assets = {a["name"]: a["browser_download_url"] for a in rel["assets"]}
        data = _get(assets["yt-dlp"], timeout=120)
        sums = _get(assets["SHA2-256SUMS"]).decode()
        expected = next(ln.split()[0] for ln in sums.splitlines() if ln.split()[-1] == "yt-dlp")
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("контрольна сума не збігається")
        APP_SUPPORT.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=APP_SUPPORT, delete=False, suffix=".zip") as f:
            f.write(data)
            tmp = Path(f.name)
        with zipfile.ZipFile(tmp) as z:
            if "yt_dlp/version.py" not in z.namelist():
                tmp.unlink()
                raise ValueError("неочікуваний вміст архіву")
        shutil.move(tmp, ZIP)
        STATE["updated_to"] = latest
        log(f"yt-dlp оновлено {current} → {latest} (діятиме після перезапуску)")
    except Exception as e:  # noqa: BLE001 — немає інтернету тощо: працюємо з поточним
        log(f"Перевірка оновлень yt-dlp не вдалась: {e}")
