"""Shared "page through images 40 at a time" logic for yyl, xyr, xcl and xcy.

Each run opens the next page of images in Preview and arranges the windows. The
page index persists per shortcut in data/<name>_state.json, wraps around at the
end, and resets to page 0 when the date changes, so the first run of a new day
starts from the top again. Opened images are recorded in image_utils' view log.
"""

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import align_preview_vlc
from paths import IMAGE_UTILS_DIR

sys.path.insert(0, str(IMAGE_UTILS_DIR))
import viewlog  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent / "data"
PAGE_SIZE = 40
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp"}


def find_images(directory: Path):
    """All image files under directory, recursively."""
    return [f for f in directory.rglob("*") if f.suffix.lower() in IMAGE_EXTENSIONS]


def pick_page(state, today, total_pages):
    page = state.get("page", 0) if state.get("date") == today else 0
    return page % total_pages


def open_next_page(name, images):
    """Open the next page of images. Returns (page, total_pages, selected) or None if empty."""
    if not images:
        print(f"{name}: no images found")
        return None

    total_pages = (len(images) + PAGE_SIZE - 1) // PAGE_SIZE
    today = date.today().isoformat()
    state_file = DATA_DIR / f"{name}_state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    page = pick_page(state, today, total_pages)
    selected = [str(p) for p in images[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]]

    subprocess.run(["open", *selected], check=False)
    viewlog.log_views(selected, source=name)
    align_preview_vlc.main()

    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps({"date": today, "page": (page + 1) % total_pages}))
    return page, total_pages, selected
