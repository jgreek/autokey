"""Page through the most recent images in the archive, 40 at a time.

Each run opens the next 40-image "page", newest-first across the whole
archive. The page index persists in a state file and advances on every
run, wrapping back to the newest page once it runs past the oldest
images. The index resets to page 0 whenever the date changes, so the
first run of a new day always starts from the newest images again.

Usage:
  script.py                 # advance to the next page (default archive dir)
"""

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

from paths import PICTURES_DIR

ARCHIVE_DIR = PICTURES_DIR + "/"
STATE_FILE = Path(__file__).resolve().parent / "data" / "yyl_state.json"
PAGE_SIZE = 40
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp"}


def load_state():
    if STATE_FILE.exists():
        with STATE_FILE.open("r") as f:
            return json.load(f)
    return {}


def save_state(date_str, page):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with STATE_FILE.open("w") as f:
        json.dump({"date": date_str, "page": page}, f)


parser = argparse.ArgumentParser()
parser.add_argument("-d", "--directory", default=ARCHIVE_DIR)
args = parser.parse_args()

image_files = [
    f for f in Path(args.directory).rglob("*") if f.suffix.lower() in IMAGE_EXTENSIONS
]
image_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

if not image_files:
    print("yyl: no images found")
    raise SystemExit(0)

total_pages = (len(image_files) + PAGE_SIZE - 1) // PAGE_SIZE

today_str = datetime.now().strftime("%Y-%m-%d")
state = load_state()
page = state.get("page", 0) if state.get("date") == today_str else 0
page %= total_pages

selected_files = image_files[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]

subprocess.run(["open"] + [str(f) for f in selected_files], check=False)

# Record views in image_utils' per-image view counts
subprocess.run(
    [
        "/Users/johngreek/dev/image_utils/.venv/bin/python",
        "/Users/johngreek/dev/image_utils/viewlog.py",
        "add",
        "yyl",
    ]
    + [str(f) for f in selected_files],
    check=False,
)

subprocess.run(
    [
        "/Users/johngreek/dev/autokey/.venv/bin/python",
        "/Users/johngreek/dev/autokey/commands/align_preview_vlc.py",
    ],
    check=False,
)

save_state(today_str, (page + 1) % total_pages)

print(f"yyl: page {page + 1}/{total_pages} ({len(selected_files)} images)")
