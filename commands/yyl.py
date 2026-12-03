"""yyl: page through the most recent images in the archive, newest first, 40 at a time.

See pager.py for paging behaviour (daily reset, wrap-around, view logging).
"""

import argparse
from pathlib import Path

import pager
from paths import PICTURES_DIR

parser = argparse.ArgumentParser()
parser.add_argument("-d", "--directory", type=Path, default=PICTURES_DIR)
args = parser.parse_args()

images = sorted(pager.find_images(args.directory), key=lambda f: f.stat().st_mtime, reverse=True)
result = pager.open_next_page("yyl", images)
if result:
    page, total_pages, selected = result
    print(f"yyl: page {page + 1}/{total_pages} ({len(selected)} images)")
