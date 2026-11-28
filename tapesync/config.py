import sys
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
DEFAULT_DIR = str(Path.home() / "Music" / "TapeSync")
MANIFEST = ".tapesync.json"  # {playlist_id: {video_id: відносний шлях}}
FORMATS = ("mp3", "m4a")
QUALITIES = ("0", "320", "256", "192", "128")  # "0" = найкраща VBR
# середній бітрейт (kbps) для оцінки розміру; VBR V0 у середньому ~245
KBPS = {"0": 245, "320": 320, "256": 256, "192": 192, "128": 128}
TRACK_SEC = 210  # середній трек ~3,5 хв
FOLDER_LIMITS = (0, 99, 255, 999)  # максимум треків в одній папці (0 — без обмеження)
AUDIO_EXT = (".mp3", ".m4a")

# Зібраний застосунок (PyInstaller): ffmpeg лежить усередині .app
FROZEN = getattr(sys, "frozen", False)
FFMPEG_DIR = str(Path(sys._MEIPASS) / "ffmpeg") if FROZEN else None  # noqa: SLF001
APP_SUPPORT = Path.home() / "Library" / "Application Support" / "TapeSync"
LOG_FILE = Path.home() / "Library" / "Logs" / "TapeSync.log"
