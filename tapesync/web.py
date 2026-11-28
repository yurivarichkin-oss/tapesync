"""Flask-застосунок: сторінка й HTTP API для фронтенду."""
import os
import secrets
import subprocess
import threading
import uuid
import webbrowser
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request

import yt_dlp.version

from . import __version__, downloader, macos, updater
from .cleanup import latinize_dir
from .config import DEFAULT_DIR, FOLDER_LIMITS, FORMATS, HOST, PORT, QUALITIES
from .i18n import set_lang, t

app = Flask(__name__)
JOBS = {}
# Токен сторінки: без нього POST-запити відхиляються. Захищає від сторонніх сайтів,
# які могли б надіслати запит на 127.0.0.1 (наприклад, відформатувати флешку).
TOKEN = secrets.token_urlsafe(24)


@app.before_request
def check_token():
    set_lang(request.headers.get("X-Lang", ""))
    if request.method == "POST" and request.headers.get("X-Token") != TOKEN:
        abort(403)


def _abs_dir(d):
    return os.path.abspath(os.path.expanduser(d or DEFAULT_DIR))


@app.get("/")
def index():
    return render_template("index.html", default_dir=DEFAULT_DIR, token=TOKEN)


@app.get("/info")
def info():
    return jsonify(version=__version__, ytdlp=yt_dlp.version.__version__,
                   ytdlp_update=updater.STATE["updated_to"])


@app.get("/drives")
def drives():
    return jsonify(macos.list_drives())


@app.post("/format")
def format_drive():
    data = request.get_json(force=True)
    try:
        mount = macos.format_drive(data.get("disk", ""), data.get("fs", ""), data.get("label", ""))
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as e:
        return jsonify(error=t("Не вдалось відформатувати: {e}", e=e))
    return jsonify(mount=mount)


@app.get("/browse")
def browse():
    try:
        path = macos.choose_folder()
    except (OSError, subprocess.TimeoutExpired) as e:
        return jsonify(error=t("Не вдалось відкрити вікно вибору: {e}", e=e))
    if path is None:
        return jsonify(error="")  # користувач натиснув «Скасувати»
    return jsonify(path=path)


@app.post("/reveal")
def reveal():
    try:
        macos.reveal(_abs_dir(request.get_json(force=True).get("path")))
    except ValueError as e:
        return jsonify(error=str(e))
    except (OSError, subprocess.SubprocessError) as e:
        return jsonify(error=t("Не вдалось відкрити Finder: {e}", e=e))
    return jsonify(ok=True)


@app.post("/eject")
def eject():
    try:
        macos.eject(request.get_json(force=True).get("disk", ""))
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as e:
        return jsonify(error=t("Не вдалось вилучити: {e}", e=e))
    return jsonify(ok=True)


@app.get("/tracks")
def tracks():
    pid = request.args.get("id", "")
    if not pid:
        return jsonify(error=t("Не вказано плейлист"))
    try:
        items = downloader.list_tracks(pid, request.args.get("browser", ""))
    except Exception as e:  # noqa: BLE001
        return jsonify(error=t("Не вдалось отримати треки: {e}", e=e))
    return jsonify(items=items) if items else jsonify(error=t("Плейлист порожній або недоступний"))


@app.get("/playlists")
def playlists():
    browser = request.args.get("browser", "")
    if not browser:
        return jsonify(error=t("Обери браузер із cookies, щоб побачити свою бібліотеку."))
    items = downloader.list_library(browser)
    if not items:
        return jsonify(error=t("Не вдалось прочитати бібліотеку. Встав посилання на плейлисти "
                               "в поле «Додаткові посилання» (лайки: ...playlist?list=LM)."))
    return jsonify(items=items)


@app.post("/start")
def start():
    data = request.get_json(force=True)
    urls = [u.strip() for u in data.get("urls", []) if u.strip()]
    if not urls:
        return jsonify(error=t("Вибери плейлисти або встав посилання"))
    out_dir = _abs_dir(data.get("dir"))
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as e:
        return jsonify(error=t("Не можу створити папку: {e}", e=e))
    fmt = data.get("fmt") if data.get("fmt") in FORMATS else "mp3"
    quality = data.get("quality") if data.get("quality") in QUALITIES else "0"
    job = downloader.new_job()
    job_id = uuid.uuid4().hex
    JOBS[job_id] = job
    try:
        per_folder = int(data.get("per_folder") or 0)
    except (TypeError, ValueError):
        per_folder = 0
    if per_folder not in FOLDER_LIMITS:
        per_folder = 0
    args = (job, urls, out_dir, fmt, quality, data.get("browser", ""), bool(data.get("sync")),
            data.get("only") or {}, bool(data.get("latin", True)), per_folder, bool(data.get("force")))
    threading.Thread(target=_run, daemon=True, args=args).start()
    return jsonify(id=job_id)


def _run(job, *args):
    out_dir = args[1]
    try:
        downloader.run_job(job, *args)
    finally:
        job["finished"] = True
    if job.get("space"):
        return  # фронтенд сам запитає, чи продовжувати
    drive = macos.drive_of(out_dir)
    new = job["done_count"]
    if job.get("disk_full"):
        text = t("Флешка заповнена. Записано нових треків: {new}.", new=new)
    elif job["stop"]:
        text = t("Зупинено. Записано нових треків: {new}.", new=new)
    else:
        text = t("Готово! Нових треків: {new}.", new=new) + (t(" Можна вилучати флешку.") if drive else "")
    macos.notify("TapeSync", text)


@app.post("/cleanup")
def cleanup():
    out_dir = _abs_dir(request.get_json(force=True).get("dir"))
    if not Path(out_dir).is_dir():
        return jsonify(error=t("Папку не знайдено"))
    done, errors = latinize_dir(out_dir)
    return jsonify(done=done, errors=errors)


@app.post("/stop/<job_id>")
def stop(job_id):
    if job_id in JOBS:
        JOBS[job_id]["stop"] = True
    return jsonify(ok=True)


@app.get("/status/<job_id>")
def status(job_id):
    return jsonify(JOBS.get(job_id, {"log": [t("Невідоме завдання")], "percent": 0,
                                     "current": "", "done_count": 0, "finished": True}))


def main():
    url = f"http://{HOST}:{PORT}"
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host=HOST, port=PORT)
