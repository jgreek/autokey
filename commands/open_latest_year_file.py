"""Open the most recent file from the current year's picture archive.

Usage:
  script.py            # current year
"""

import datetime
import subprocess

from paths import PICTURES_DIR

year = datetime.datetime.now().year

subprocess.run([
    '/Users/johngreek/dev/autokey/.venv/bin/python',
    '/Users/johngreek/dev/autokey/commands/vlc_controller.py',
    '--folder', f'{PICTURES_DIR}/{year}',
], check=False)
