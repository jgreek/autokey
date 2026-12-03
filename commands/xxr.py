"""Open a year's pictures archive in VLC.

Usage:
  script.py --offset -1          # last year (relative)
  script.py --year 2023          # explicit year
  script.py --offset 0 -n 20     # current year, 20 images
"""

import argparse
import subprocess
import datetime

from paths import PICTURES_DIR

parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group()
group.add_argument('--offset', type=int, default=0, help='Year offset from current (0=this year, -1=last year, ...)')
group.add_argument('--year', type=int, help='Explicit year')
parser.add_argument('-n', '--count', type=int, default=40)
parser.add_argument('-s', '--sort', default='newest')
args = parser.parse_args()

year = args.year if args.year else datetime.datetime.now().year + args.offset

subprocess.run([
    '/Users/johngreek/dev/image_utils/.venv/bin/python',
    '/Users/johngreek/dev/image_utils/utils.py',
    '-d', f'{PICTURES_DIR}/{year}',
    '-s', args.sort,
    '-n', str(args.count),
], check=False)

subprocess.run([
    '/Users/johngreek/dev/autokey/.venv/bin/python',
    '/Users/johngreek/dev/autokey/commands/align_preview_vlc.py',
], check=False)
