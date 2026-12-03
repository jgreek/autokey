#!/usr/bin/env python3
"""Build a playlist of movies added in the last 12 months, play it in VLC, and open the stats report in Brave."""

import os
import subprocess
import sys
import time
from pathlib import Path

from movie_stats import build_report

MOVIES_DIR = Path("/Users/johngreek/Archives/movies")
PLAYLIST_PATH = Path("/Users/johngreek/Archives/playlists/vplaylist_recent.m3u")
VIDEO_EXTS = {".mp4", ".m4v", ".mkv", ".mov", ".avi", ".mpg", ".mpeg", ".wmv", ".flv", ".webm"}
MAX_AGE_SECONDS = 365 * 24 * 60 * 60


def added_time(st: os.stat_result) -> float:
    # Birth time reflects when the file landed in the dir; fall back to mtime.
    return getattr(st, "st_birthtime", st.st_mtime)


def recent_movies() -> list[Path]:
    cutoff = time.time() - MAX_AGE_SECONDS
    found = []
    for path in MOVIES_DIR.rglob("*"):
        if path.suffix.lower() not in VIDEO_EXTS or not path.is_file():
            continue
        t = added_time(path.stat())
        if t >= cutoff:
            found.append((t, path))
    found.sort(reverse=True)  # newest first
    return [p for _, p in found]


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
