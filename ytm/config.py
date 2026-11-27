from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
DEFAULT_DIR = str(Path.home() / "Music" / "YTM Manager")
MANIFEST = ".ytm_manifest.json"  # {playlist_id: {video_id: відносний шлях}}
FORMATS = ("mp3", "m4a")
QUALITIES = ("0", "320", "256", "192", "128")  # "0" = найкраща VBR
