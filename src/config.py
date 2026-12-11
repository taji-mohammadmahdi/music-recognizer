"""Project paths and supported audio formats."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MUSIC_DIR = PROJECT_ROOT / "music"
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_FILE = RESULTS_DIR / "results.json"

SUPPORTED_EXTENSIONS = {
    ".mp3", ".m4a", ".aac", ".wav", ".flac",
    ".ogg", ".opus", ".mp4", ".webm",
}
