"""xcl / xcy: page through the most viewed images, 40 at a time.

Ranks images by view count from image_utils' view log, most viewed first,
skipping images no longer on disk. See pager.py for paging behaviour.

Usage:
  popular_pager.py               # all-time most viewed  (xcl)
  popular_pager.py --this-year   # most viewed this year (xcy)
"""

import argparse
from datetime import datetime
from pathlib import Path

import pager
from pager import viewlog


def rank_images(rows, since=None, exists=lambda p: Path(p).exists()):
    """Paths ordered by view count (ties: most recently viewed first)."""
    if since:
        rows = [r for r in rows if r[0] >= since]
    counts, last = viewlog.tally(rows)
    ranked = sorted(counts, key=lambda k: (counts[k], last[k]), reverse=True)
    return [p for p in ranked if exists(p)], counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--this-year", action="store_true", help="rank by views made this year")
    args = parser.parse_args()

    name = "xcy" if args.this_year else "xcl"
    since = f"{datetime.now().year}-01-01" if args.this_year else None
    images, counts = rank_images(viewlog.read_history(), since)
    result = pager.open_next_page(name, images)
    if result:
        page, total_pages, selected = result
        print(f"{name}: page {page + 1}/{total_pages} ({len(selected)} images, "
              f"{counts[selected[0]]}-{counts[selected[-1]]} views)")


if __name__ == "__main__":
    main()
