"""Запуск у власному вікні (pywebview) замість вкладки браузера."""
import socket
import threading
import time
from pathlib import Path

import webview

from . import updater
from .config import FROZEN, HOST
from .i18n import t
from .web import JOBS, app

TITLE = "TapeSync"
ICON = Path(__file__).parent / "static" / "icon.png"


def _macos_branding():
    """Назва «TapeSync» у меню й Dock та наша іконка замість «Python» з ракетою."""
    try:
        from AppKit import NSApplication, NSImage
        from Foundation import NSBundle
    except ImportError:
        return
    info = NSBundle.mainBundle().infoDictionary()
    if info is not None:
        info["CFBundleName"] = TITLE
    img = NSImage.alloc().initWithContentsOfFile_(str(ICON))
    if img is not None:
        NSApplication.sharedApplication().setApplicationIconImage_(img)


def _free_port():
    with socket.socket() as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def _wait_for_server(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            socket.create_connection((HOST, port), timeout=0.5).close()
            return
        except OSError:
            time.sleep(0.1)


def run():
    port = _free_port()  # щоразу вільний порт — два вікна не конфліктують
    threading.Thread(target=lambda: app.run(host=HOST, port=port, threaded=True),
                     daemon=True).start()
    _wait_for_server(port)

    window = webview.create_window(TITLE, f"http://{HOST}:{port}",
                                   width=860, height=980, min_size=(600, 500))
    force = threading.Event()

    def on_closing():
        if force.is_set() or all(j["finished"] for j in JOBS.values()):
            return True

        # Обробник виконується в головному потоці: діалог звідси заблокує вікно,
        # тому скасовуємо закриття й питаємо з окремого потоку.
        def ask():
            if window.create_confirmation_dialog(
                    t("Йде завантаження"),
                    t("Закрити зараз? Трек, що завантажується, доведеться скачати знову.")):
                force.set()
                window.destroy()

        threading.Thread(target=ask, daemon=True).start()
        return False

    window.events.closing += on_closing
    if FROZEN:  # у зібраному .app yt-dlp оновлюється сам (у dev-режимі — через pip)
        threading.Thread(target=updater.check_and_update, daemon=True).start()
    _macos_branding()
    webview.start()
