"""Усе, що стосується yt-dlp: бібліотека, плейлисти, завантаження й синхронізація."""
import os
import shutil
from pathlib import Path

import yt_dlp
import yt_dlp.version

from . import __version__
from .config import AUDIO_EXT, FFMPEG_DIR, KBPS, TRACK_SEC
from .i18n import t
from .storage import latin_rename, load_manifest, save_manifest
from .tags import clean_tags
from .translit import latin_filename


def base_opts(browser):
    o = {"quiet": True, "no_color": True}
    if FFMPEG_DIR:
        o["ffmpeg_location"] = FFMPEG_DIR
    if browser:
        o["cookiesfrombrowser"] = (browser,)
    return o


def flat_playlist(url, browser, logger=None):
    """Інформація про плейлист без завантаження: id, title, entries (лише id/назви)."""
    opts = {**base_opts(browser), "extract_flat": "in_playlist"}
    if logger:
        opts["logger"] = logger
    with yt_dlp.YoutubeDL(opts) as y:
        return y.extract_info(url, download=False) or {}


def playlist_entries(info):
    return [e for e in info.get("entries") or [] if e and e.get("id")]


def list_tracks(playlist_id, browser):
    info = flat_playlist(f"https://www.youtube.com/playlist?list={playlist_id}", browser)
    return [{"id": e["id"], "title": e.get("title") or e["id"]} for e in playlist_entries(info)]


def list_library(browser):
    """Плейлисти користувача (за cookies браузера). Першим завжди йде «Liked Music»."""
    items = []
    for feed in ("https://www.youtube.com/feed/playlists", "https://www.youtube.com/feed/library"):
        try:
            for e in flat_playlist(feed, browser).get("entries") or []:
                if e and e.get("id") and e.get("title") and e.get("_type") in (None, "url", "playlist"):
                    items.append({"id": e["id"], "title": e["title"]})
            if items:
                break
        except Exception:  # noqa: BLE001
            continue
    if not items:
        return []
    seen, uniq = {"LM"}, [{"id": "LM", "title": t("❤ Liked Music (лайкнуті)")}]
    for it in items:
        if it["id"] not in seen:
            seen.add(it["id"])
            uniq.append(it)
    return uniq


def new_job():
    return {"log": [], "percent": 0, "current": "", "done_count": 0, "finished": False, "stop": False,
            "n": 0, "total": 0, "skipped": 0}


class _Logger:
    """Перенаправляє попередження/помилки yt-dlp у лог завдання."""

    def __init__(self, log):
        self.log = log

    def debug(self, m):
        pass

    def info(self, m):
        pass

    def warning(self, m):
        if "SABR" not in m and "Deprecated" not in m:
            self.log("⚠ " + m)

    def error(self, m):
        self.log("✗ " + m)


def track_bytes(quality):
    """Приблизний розмір одного трека в байтах."""
    return KBPS.get(quality, 245) * 1000 // 8 * TRACK_SEC


def _gb(b):
    return t("{n} ГБ", n=f"{b / 1e9:.1f}".replace(".", ","))


def disk_free(path):
    try:
        return shutil.disk_usage(path).free
    except OSError:
        return 0


def _plan(job, log, url, browser, only, manifest, out_dir, latin):
    """Читає плейлист і визначає, що качати. Повертає dict або None."""
    try:
        flat = flat_playlist(url, browser, _Logger(log))
    except Exception as e:  # noqa: BLE001
        log(t("✗ Не вдалось прочитати {url}: {e}", url=url, e=e))
        return None
    entries = playlist_entries(flat)
    pid = flat.get("id")
    if not pid or not entries:
        log(t("✗ Порожній або недоступний плейлист: {url}", url=url))
        return None  # нічого не видаляємо, якщо список не отримали
    ids = {e["id"] for e in entries}
    sel = set(only.get(pid) or []) & ids  # вибрані треки (порожньо = весь плейлист)
    if only.get(pid) and not sel:
        log(t("✗ Вибрані треки не знайдені в плейлисті: {url}", url=url))
        return None
    if sel:
        ids = sel  # синхронізація теж дзеркалить лише вибране
    known = manifest.setdefault(pid, {})
    ftitle = flat.get("title") or pid
    if latin:
        ftitle = latin_filename(ftitle) or pid
    folder = yt_dlp.utils.sanitize_filename(ftitle)[:80].strip() or pid
    todo, skipped = [], 0
    for e in entries:
        if sel and e["id"] not in sel:
            continue
        rel = known.get(e["id"])
        if rel and (Path(out_dir) / rel).exists():
            skipped += 1
        else:
            todo.append(e)
    log(t("▶ {title}: {n} треків · до завантаження: {todo}, вже є: {skipped}",
          title=flat.get('title', pid), n=len(ids), todo=len(todo), skipped=skipped))
    return {"pid": pid, "ids": ids, "todo": todo, "skipped": skipped, "folder": folder}


def _removable_bytes(manifest, plans, out_dir):
    """Скільки місця звільнить синхронізація (файли, яких вже нема в плейлистах)."""
    total = 0
    for p in plans:
        for vid, rel in manifest.get(p["pid"], {}).items():
            if vid not in p["ids"]:
                try:
                    total += (Path(out_dir) / rel).stat().st_size
                except OSError:
                    pass
    return total


def run_job(job, urls, out_dir, fmt, quality, browser, sync, only, latin=True,
            per_folder=0, force=False):
    def log(msg):
        job["log"].append(msg)
        print(msg, flush=True)

    log(f"TapeSync {__version__} · yt-dlp {yt_dlp.version.__version__}")
    manifest = load_manifest(out_dir)

    # 1) спершу читаємо всі плейлисти — щоб до завантаження знати, чи вистачить місця
    plans = []
    for url in urls:
        if job["stop"]:
            break
        p = _plan(job, log, url, browser, only, manifest, out_dir, latin)
        if p:
            plans.append(p)

    count = sum(len(p["todo"]) for p in plans)
    job["total"], job["skipped"] = count, sum(p["skipped"] for p in plans)
    one = track_bytes(quality)
    free = disk_free(out_dir) + (_removable_bytes(manifest, plans, out_dir) if sync else 0)
    if count and count * one > free and not force:
        job["space"] = {"need": count * one, "free": free, "count": count, "fits": free // one}
        log(t("💾 Може не вистачити місця: потрібно ≈{need}, вільно {free} (влізе ≈{fits} з {count} треків).",
              need=_gb(count * one), free=_gb(free), fits=free // one, count=count))
        job["finished"] = True
        return

    for p in plans:
        if job["stop"]:
            break
        pid, known = p["pid"], manifest[p["pid"]]
        _download(job, log, p["todo"], known, out_dir, p["folder"], fmt, quality, browser,
                  latin, per_folder)
        log(t("  нових: {new}, вже було: {skipped}",
              new=sum(1 for e in p['todo'] if e['id'] in known), skipped=p['skipped']))

        # 2) прибираємо записи про файли, яких вже нема на диску
        known = {k: v for k, v in known.items() if (Path(out_dir) / v).exists()}

        # 3) синхронізація: видаляємо те, чого вже нема в плейлисті
        if sync and not job["stop"]:
            _remove_extra(log, known, p["ids"], out_dir)
        manifest[pid] = known
        save_manifest(out_dir, manifest)

    if job.get("disk_full"):
        log(t("💾 Місце на диску закінчилось. Усі завершені треки збережено."))
    elif job["stop"]:
        log(t("⏹ Зупинено. Усі завершені треки збережено, пошкоджених файлів нема."))
    else:
        log(t("Готово."))
    job["finished"] = True


def _audio_count(d):
    try:
        return sum(1 for f in d.iterdir() if f.suffix.lower() in AUDIO_EXT)
    except OSError:
        return 0


def _pick_folder(out_dir, folder, per_folder, counts):
    """Папка для наступного трека: «Назва», «Назва_2», … — щоб у кожній було не більше per_folder."""
    if not per_folder:
        return folder
    n = 1
    while True:
        name = folder if n == 1 else f"{folder}_{n}"
        if name not in counts:
            counts[name] = _audio_count(Path(out_dir) / name)
        if counts[name] < per_folder:
            return name
        n += 1


def _download(job, log, todo, known, out_dir, folder, fmt, quality, browser, latin, per_folder=0):
    """Завантажує треки по одному; known {video_id: відносний шлях} оновлюється на місці."""

    def pp_hook(d):
        info = d.get("info_dict") or {}
        fp, vid = info.get("filepath"), info.get("id")
        if d["status"] == "finished" and fp and vid:
            known[vid] = os.path.relpath(fp, out_dir)

    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            if total:
                job["percent"] = round(d.get("downloaded_bytes", 0) * 100 / total)
        elif d["status"] == "finished":
            job["done_count"] += 1
            job["percent"] = 100

    def tmpl(sub):
        # Довжину обмежуємо по полях, а не через trim_file_name: той ріже весь шлях
        # разом із папками, і різні треки могли отримати однакове ім'я.
        safe = f"{out_dir}/{sub}".replace("%", "%%")
        return f"{safe}/%(artist,uploader).40s - %(title).80s.%(ext)s"

    opts = {
        **base_opts(browser),
        "format": "bestaudio/best",
        "outtmpl": tmpl(folder),
        "windowsfilenames": True,
        "ignoreerrors": True,
        "writethumbnail": True,
        "logger": _Logger(log),
        "progress_hooks": [hook],
        "postprocessor_hooks": [pp_hook],
        "postprocessors": [
            {"key": "FFmpegExtractAudio", "preferredcodec": fmt, "preferredquality": quality},
            {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail"},
        ],
    }
    # запас: трек може бути довшим за середній + тимчасові файли під час конвертації
    reserve = track_bytes(quality) * 3 + 20_000_000
    counts = {}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            for n, e in enumerate(todo, 1):
                if job["stop"]:  # перевірка між треками: поточний завжди дороблюється
                    break
                if disk_free(out_dir) < reserve:
                    job["stop"] = job["disk_full"] = True
                    break
                vid = e["id"]
                title = e.get("title") or vid
                job["current"], job["percent"] = title, 0
                job["n"] += 1
                sub = _pick_folder(out_dir, folder, per_folder, counts)
                ydl.params["outtmpl"]["default"] = tmpl(sub)
                log(f"⬇ [{n}/{len(todo)}] {title}")
                try:
                    ydl.download([f"https://www.youtube.com/watch?v={vid}"])
                except Exception as ex:  # noqa: BLE001
                    log(f"✗ {title}: {ex}")
                if vid not in known:
                    log(t("⚠ не скачано: {title} (причину дивись у ✗ вище)", title=title))
                    continue
                counts[sub] = counts.get(sub, 0) + 1
                if latin:
                    _latinize(log, known, vid, out_dir, title, fmt)
                log(t("✓ готово: {name}", name=os.path.basename(known[vid])))
    except Exception as e:  # noqa: BLE001
        log(t("✗ Помилка: {e}", e=e))


def _latinize(log, known, vid, out_dir, title, fmt):
    old = Path(out_dir) / known[vid]
    if old.exists():
        known[vid] = os.path.relpath(latin_rename(old, vid), out_dir)
    if fmt == "mp3":
        try:
            clean_tags(Path(out_dir) / known[vid], title)
        except Exception as ex:  # noqa: BLE001
            log(t("⚠ теги не очищено: {e}", e=ex))


def _remove_extra(log, known, ids, out_dir):
    for vid in [k for k in known if k not in ids]:
        f = Path(out_dir) / known.pop(vid)
        try:
            f.unlink()
            log(t("🗑 видалено: {name}", name=f.name))
            if not any(f.parent.iterdir()):
                f.parent.rmdir()
        except OSError as e:
            log(t("⚠ не вдалось видалити {name}: {e}", name=f.name, e=e))
