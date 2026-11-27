#!/usr/bin/env python3
"""YTM Manager: вибір плейлистів зі своєї бібліотеки YouTube Music + синхронізація.

Запуск:  python app.py            — у власному вікні
         python app.py --browser  — у браузері (http://127.0.0.1:8765)
"""
import sys

if __name__ == "__main__":
    if "--browser" not in sys.argv:
        try:
            from ytm.desktop import run
        except ImportError as e:
            print(f"Вікно недоступне ({e}), відкриваю в браузері.")
        else:
            run()
            sys.exit()
    from ytm.web import main
    main()
