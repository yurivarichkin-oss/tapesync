#!/usr/bin/env python3
"""TapeSync: плейлисти YouTube Music на флешку, MP3-плеєр чи SD-карту.

Запуск:  python app.py            — у власному вікні
         python app.py --browser  — у браузері (http://127.0.0.1:8765)
"""
import sys

from tapesync.config import FROZEN, LOG_FILE

if FROZEN:
    # у .app немає терміналу: весь вивід — у лог
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    sys.stdout = sys.stderr = open(LOG_FILE, "a", buffering=1, encoding="utf-8")  # noqa: SIM115

    from tapesync import updater
    updater.activate()  # до першого import yt_dlp

if __name__ == "__main__":
    if "--browser" not in sys.argv:
        try:
            from tapesync.desktop import run
        except ImportError as e:
            print(f"Вікно недоступне ({e}), відкриваю в браузері.")
        else:
            run()
            sys.exit()
    from tapesync.web import main
    main()
