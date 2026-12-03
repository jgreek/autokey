#!/usr/bin/env python3
"""Build a playlist of movies added in the last 12 months, play it in VLC, and open the stats report in Brave."""

import subprocess
import sys
import time

from movie_stats import build_report, recent_movies
from paths import MOVIES_DIR, PLAYLISTS_DIR

PLAYLIST_PATH = PLAYLISTS_DIR / "vplaylist_recent.m3u"


def main() -> int:
    movies = recent_movies()
    if not movies:
        print(f"No movies added in the last 12 months in {MOVIES_DIR}")
        return 1

    PLAYLIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    PLAYLIST_PATH.write_text("\n".join(str(p) for p in movies) + "\n")
    print(f"Wrote {len(movies)} movies to {PLAYLIST_PATH}")

    subprocess.run(["pkill", "VLC"], check=False)
    time.sleep(1)
    subprocess.run(["open", "-a", "VLC", str(PLAYLIST_PATH)], check=True)

    build_report()
    return 0


if __name__ == "__main__":
    sys.exit(main())
