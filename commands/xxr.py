"""Open images from a year's pictures archive in Preview (via image_utils), then arrange windows.

Usage:
  script.py --offset -1          # last year (relative)
  script.py --year 2023          # explicit year
  script.py --offset 0 -n 20     # current year, 20 images
"""

import argparse
import datetime
import subprocess

import align_preview_vlc
from paths import IMAGE_UTILS_DIR, IMAGE_UTILS_PYTHON, year_dir

parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group()
group.add_argument('--offset', type=int, default=0, help='Year offset from current (0=this year, -1=last year, ...)')
group.add_argument('--year', type=int, help='Explicit year')
parser.add_argument('-n', '--count', type=int, default=40)
parser.add_argument('-s', '--sort', default='newest')
args = parser.parse_args()

year = args.year if args.year else datetime.datetime.now().year + args.offset

subprocess.run([
    IMAGE_UTILS_PYTHON,
    IMAGE_UTILS_DIR / 'utils.py',
    '-d', year_dir(year),
    '-s', args.sort,
    '-n', str(args.count),
], check=False)

align_preview_vlc.main()
