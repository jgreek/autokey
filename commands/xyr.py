"""Page through the last year (plus 2 weeks) of images, 40 at a time.

Each run opens the next 40-image "page", oldest-first across images
modified in the last 379 days. The page index persists in a state file
and advances on every run, wrapping back to the oldest page once it runs
past the newest images. The index resets to page 0 whenever the date
changes, so the first run of a new day always starts from the oldest
images again.

Usage:
  script.py                 # advance to the next page (default archive dir)
"""

import argparse
import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from paths import PICTURES_DIR

ARCHIVE_DIR = PICTURES_DIR + "/"
STATE_FILE = Path(__file__).resolve().parent / "data" / "xyr_state.json"
PAGE_SIZE = 40
DAYS = 365 + 14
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

cutoff = (datetime.now() - timedelta(days=DAYS)).timestamp()
dated_files = [
    (f, f.stat().st_mtime)
    for f in Path(args.directory).rglob("*")
    if f.suffix.lower() in IMAGE_EXTENSIONS
]
image_files = [
    f for f, mtime in sorted(dated_files, key=lambda e: e[1]) if mtime >= cutoff
]

if not image_files:
    print("xyr: no images found")
    raise SystemExit(0)

total_pages = (len(image_files) + PAGE_SIZE - 1) // PAGE_SIZE

today_str = datetime.now().strftime("%Y-%m-%d")
state = load_state()
page = state.get("page", 0) if state.get("date") == today_str else 0
page %= total_pages

selected_files = image_files[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]

subprocess.run(["open"] + [str(f) for f in selected_files], check=False)

subprocess.run(
    [
        "/Users/johngreek/dev/autokey/.venv/bin/python",
        "/Users/johngreek/dev/autokey/commands/align_preview_vlc.py",
    ],
    check=False,
)

save_state(today_str, (page + 1) % total_pages)

print(f"xyr: page {page + 1}/{total_pages} ({len(selected_files)} images)")
