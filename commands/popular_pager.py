"""Page through the most viewed images, 40 at a time.

Ranks images by view count from image_utils' view log (logs/views/history.log),
most viewed first. Each run opens the next 40-image "page"; the page index
persists in a state file, wraps around at the end, and resets to page 0 when
the date changes (same behaviour as xyr). Images that no longer exist on disk
are skipped. Opened images are recorded back into the view log.

Usage:
  popular_pager.py               # all-time most viewed  (xcl)
  popular_pager.py --this-year   # most viewed this year (xcy)
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

IMAGE_UTILS = Path("/Users/johngreek/dev/image_utils")
sys.path.insert(0, str(IMAGE_UTILS))
import viewlog  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent / "data"
PAGE_SIZE = 40


def rank_images(rows, since=None, exists=lambda p: Path(p).exists()):
    """Paths ordered by view count (ties: most recently viewed first)."""
    if since:
        rows = [r for r in rows if r[0] >= since]
    counts, last = viewlog.tally(rows)
    ranked = sorted(counts, key=lambda k: (counts[k], last[k]), reverse=True)
    return [p for p in ranked if exists(p)], counts


def pick_page(state, today, total_pages):
    page = state.get("page", 0) if state.get("date") == today else 0
    return page % total_pages


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--this-year", action="store_true", help="rank by views made this year")
    args = parser.parse_args()

    now = datetime.now()
    name = "xcy" if args.this_year else "xcl"
    since = f"{now.year}-01-01" if args.this_year else None
    state_file = DATA_DIR / f"{name}_state.json"

    images, counts = rank_images(viewlog.read_history(), since)
    if not images:
        print(f"{name}: no viewed images found")
        return

    total_pages = (len(images) + PAGE_SIZE - 1) // PAGE_SIZE
    today = now.strftime("%Y-%m-%d")
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    page = pick_page(state, today, total_pages)
    selected = images[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]

    subprocess.run(["open"] + selected, check=False)
    subprocess.run(
        [
            "/Users/johngreek/dev/autokey/.venv/bin/python",
            "/Users/johngreek/dev/autokey/commands/align_preview_vlc.py",
        ],
        check=False,
    )
    viewlog.log_views(selected, source=name)

    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps({"date": today, "page": (page + 1) % total_pages}))

    print(f"{name}: page {page + 1}/{total_pages} ({len(selected)} images, "
          f"{counts[selected[0]]}-{counts[selected[-1]]} views)")


if __name__ == "__main__":
    main()
