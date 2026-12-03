#!/usr/bin/env python3
"""Open the most recently modified image in a folder."""

import argparse
import subprocess
from pathlib import Path

DEFAULT_EXTENSIONS = ['.jpg', '.jpeg', '.png']


def get_most_recent_file(folder_path, extensions=None):
    """Return the newest file in folder_path with one of the extensions (case-insensitive), or None."""
    folder = Path(folder_path).expanduser()
    if not folder.exists():
        print(f"Folder does not exist: {folder}")
        return None

    exts = {e.lower() for e in (extensions or DEFAULT_EXTENSIONS)}
    files = [f for f in folder.iterdir() if f.suffix.lower() in exts]
    if not files:
        print(f"No files with extensions {sorted(exts)} found in: {folder}")
        return None
    return str(max(files, key=lambda f: f.stat().st_mtime))


def open_most_recent(folder_path, extensions=None) -> None:
    recent_file = get_most_recent_file(folder_path, extensions)
    if recent_file:
        subprocess.run(['open', recent_file], check=False)
        print(f"Opened: {recent_file}")


def main():
    parser = argparse.ArgumentParser(description='Open the most recent image in a folder')
    parser.add_argument('--folder', '-f', default='~/Desktop', help='Folder to search for recent file')
    parser.add_argument('--extensions', '-e', nargs='+', default=DEFAULT_EXTENSIONS,
                        help='File extensions to search for')
    args = parser.parse_args()
    open_most_recent(args.folder, args.extensions)


if __name__ == "__main__":
    main()
