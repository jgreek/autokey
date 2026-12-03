"""xyr: page through the last year (plus 2 weeks) of images, oldest first, 40 at a time.

See pager.py for paging behaviour (daily reset, wrap-around, view logging).
"""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import pager
from paths import PICTURES_DIR

DAYS = 365 + 14

parser = argparse.ArgumentParser()
parser.add_argument("-d", "--directory", type=Path, default=PICTURES_DIR)
args = parser.parse_args()

cutoff = (datetime.now() - timedelta(days=DAYS)).timestamp()
dated = [(f, f.stat().st_mtime) for f in pager.find_images(args.directory)]
images = [f for f, mtime in sorted(dated, key=lambda e: e[1]) if mtime >= cutoff]
result = pager.open_next_page("xyr", images)
if result:
    page, total_pages, selected = result
    print(f"xyr: page {page + 1}/{total_pages} ({len(selected)} images)")
