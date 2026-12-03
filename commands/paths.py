"""Shared filesystem locations for AutoKey.

Machine-specific locations are not hardcoded. Each one is resolved in order:
  1. an environment variable (e.g. AUTOKEY_ARCHIVES_DIR)
  2. a key in local_paths.json at the repo root (gitignored; see local_paths.example.json)
  3. a generic default under the user's home directory

Any of archives_dir, pictures_dir, movies_dir, playlists_dir, desktop_dir and
image_utils_dir can be overridden; the sub-folders follow archives_dir by default.
"""

import json
import os
import sys
from pathlib import Path

AUTOKEY_DIR = Path(__file__).resolve().parent.parent
COMMANDS_DIR = AUTOKEY_DIR / "commands"

_LOCAL_CONFIG = AUTOKEY_DIR / "local_paths.json"
_local = json.loads(_LOCAL_CONFIG.read_text()) if _LOCAL_CONFIG.exists() else {}


def _setting(key: str, default: Path) -> Path:
    value = os.environ.get(f"AUTOKEY_{key.upper()}") or _local.get(key)
    return Path(value).expanduser() if value else default


def _venv_python(project_dir: Path) -> Path:
    venv_python = project_dir / ".venv" / "bin" / "python"
    return venv_python if venv_python.exists() else Path(sys.executable)


ARCHIVES_DIR = _setting("archives_dir", Path.home() / "Archives")
PICTURES_DIR = _setting("pictures_dir", ARCHIVES_DIR / "pictures")
MOVIES_DIR = _setting("movies_dir", ARCHIVES_DIR / "movies")
PLAYLISTS_DIR = _setting("playlists_dir", ARCHIVES_DIR / "playlists")
DESKTOP_DIR = _setting("desktop_dir", Path.home() / "Desktop")
IMAGE_UTILS_DIR = _setting("image_utils_dir", Path.home() / "dev" / "image_utils")

AUTOKEY_PYTHON = _venv_python(AUTOKEY_DIR)
IMAGE_UTILS_PYTHON = _venv_python(IMAGE_UTILS_DIR)

# {name} placeholders usable in config.json commands.
PLACEHOLDERS = {
    "autokey_dir": AUTOKEY_DIR,
    "commands_dir": COMMANDS_DIR,
    "autokey_python": AUTOKEY_PYTHON,
    "archives_dir": ARCHIVES_DIR,
    "pictures_dir": PICTURES_DIR,
    "movies_dir": MOVIES_DIR,
    "playlists_dir": PLAYLISTS_DIR,
    "desktop_dir": DESKTOP_DIR,
    "image_utils_dir": IMAGE_UTILS_DIR,
    "image_utils_python": IMAGE_UTILS_PYTHON,
}


def year_dir(year: int) -> str:
    """Pictures folder for a year, as the exact string image_utils keys its view log by."""
    return f"{PICTURES_DIR}/{year}"
