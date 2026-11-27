import sys
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
DEFAULT_DIR = str(Path.home() / "Music" / "TapeSync")
MANIFEST = ".tapesync.json"  # {playlist_id: {video_id: відносний шлях}}
FORMATS = ("mp3", "m4a")
QUALITIES = ("0", "320", "256", "192", "128")  # "0" = найкраща VBR

# Зібраний застосунок (PyInstaller): ffmpeg лежить усередині .app
FROZEN = getattr(sys, "frozen", False)
FFMPEG_DIR = str(Path(sys._MEIPASS) / "ffmpeg") if FROZEN else None  # noqa: SLF001
APP_SUPPORT = Path.home() / "Library" / "Application Support" / "TapeSync"
LOG_FILE = Path.home() / "Library" / "Logs" / "TapeSync.log"
