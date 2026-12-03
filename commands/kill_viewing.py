"""Undo image_utils viewing history.

Usage:
  kill_viewing.py --minutes 60    # forget images viewed in the last 60 min (xkh)
  kill_viewing.py --minutes 15    # forget images viewed in the last 15 min (xkm)
  kill_viewing.py --year          # reset this year's paging so yyy starts from the newest again (xky)

image_utils keeps two records:
  logs/image_log.json                  {directory: [viewed files]} -> what gets skipped next time
  logs/YYYY/MM/DD/session_log.json     one entry per run, with start_time and files_viewed

Before every change, image_log.json is copied to image_log.json.bak.
"""

import argparse
import datetime
import json
import shutil
from pathlib import Path

from paths import PICTURES_DIR

LOG_DIR = Path('/Users/johngreek/dev/image_utils/logs')
IMAGE_LOG = LOG_DIR / 'image_log.json'
TIME_FMT = '%Y-%m-%d %H:%M:%S'


def load(path):
    with path.open() as f:
        return json.load(f)


def save(path, data):
    with path.open('w') as f:
        json.dump(data, f, indent=2)


def backup():
    shutil.copy2(IMAGE_LOG, IMAGE_LOG.with_suffix('.json.bak'))


def kill_minutes(minutes):
    now = datetime.datetime.now()
    cutoff = now - datetime.timedelta(minutes=minutes)

    # The window can cross midnight, so check every day's session log it touches.
    files_to_remove = set()
    sessions_removed = 0
    day = cutoff.date()
    while day <= now.date():
        session_log = LOG_DIR / day.strftime('%Y/%m/%d') / 'session_log.json'
        if session_log.exists():
            data = load(session_log)
            kept = []
            for session in data.get('sessions', []):
                started = datetime.datetime.strptime(session['start_time'], TIME_FMT)
                if started >= cutoff:
                    files_to_remove.update(session['files_viewed'])
                    sessions_removed += 1
                else:
                    kept.append(session)
            if len(kept) != len(data.get('sessions', [])):
                data['sessions'] = kept
                save(session_log, data)
        day += datetime.timedelta(days=1)

    if not files_to_remove:
        print(f'kill {minutes}m: nothing viewed since {cutoff:%H:%M}')
        return

    backup()
    log_data = load(IMAGE_LOG)
    files_removed = 0
    for directory, viewed in log_data.items():
        if isinstance(viewed, list):
            kept = [f for f in viewed if f not in files_to_remove]
            files_removed += len(viewed) - len(kept)
            log_data[directory] = kept
    save(IMAGE_LOG, log_data)
    print(f'kill {minutes}m: forgot {files_removed} images from {sessions_removed} sessions since {cutoff:%H:%M}')


def kill_year():
    # Must match the -d value xxr.py passes for yyy, since image_log.json is keyed by that string.
    year_dir = f'{PICTURES_DIR}/{datetime.datetime.now().year}'
    log_data = load(IMAGE_LOG)
    count = len(log_data.get(year_dir, []))
    if not count:
        print(f'kill year: nothing viewed in {year_dir}')
        return
    backup()
    log_data[year_dir] = []
    save(IMAGE_LOG, log_data)
    print(f'kill year: reset {count} viewed images in {year_dir}')


parser = argparse.ArgumentParser()
group = parser.add_mutually_exclusive_group(required=True)
group.add_argument('--minutes', type=int, help='Forget images viewed in the last N minutes')
group.add_argument('--year', action='store_true', help="Reset the current year's viewed list (what yyy pages through)")
args = parser.parse_args()

if args.year:
    kill_year()
else:
    kill_minutes(args.minutes)
