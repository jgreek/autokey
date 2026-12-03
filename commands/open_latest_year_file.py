"""qqy: open the most recent file from the current year's picture archive."""

import datetime

from paths import year_dir
from vlc_controller import open_most_recent

open_most_recent(year_dir(datetime.datetime.now().year))
