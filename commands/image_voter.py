#!/usr/bin/env python3
"""
Image Voter - Tracks votes for files viewed in Preview app.
Gets the active Preview window's file path and increments vote count in CSV.
"""

import csv
import subprocess
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
VOTED_FILES_CSV = DATA_DIR / "voted_files.csv"


def get_preview_active_file() -> str | None:
    """Get the file path of the active Preview window using AppleScript."""
    applescript = '''
    tell application "Preview"
        if (count of windows) > 0 then
            set frontDoc to document of front window
            set filePath to path of frontDoc
            return filePath
        else
            return ""
        end if
    end tell
    '''

    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        else:
            if result.stderr:
                print(f"AppleScript error: {result.stderr.strip()}")
            return None
    except subprocess.TimeoutExpired:
        print("Timeout getting Preview file path")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def load_voted_files() -> list[dict]:
    """Load voted files from CSV, maintaining order by count (descending)."""
    if not VOTED_FILES_CSV.exists():
        return []

    entries = []
    with open(VOTED_FILES_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["count"] = int(row["count"])
            entries.append(row)

    return entries


def save_voted_files(entries: list[dict]) -> None:
    """Save voted files to CSV, sorted by count descending."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Sort by count descending
    entries.sort(key=lambda x: x["count"], reverse=True)

    with open(VOTED_FILES_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file_path", "count", "last_voted", "filename"])
        writer.writeheader()
        writer.writerows(entries)


def vote_for_file(file_path: str) -> int:
    """Add a vote for the given file. Returns the new vote count."""
    entries = load_voted_files()
    now = datetime.now().isoformat(timespec="seconds")
    filename = Path(file_path).name

    # Find existing entry
    for entry in entries:
        if entry["file_path"] == file_path:
            entry["count"] += 1
            entry["last_voted"] = now
            entry["filename"] = filename
            save_voted_files(entries)
            return entry["count"]

    # New entry
    new_entry = {
        "file_path": file_path,
        "count": 1,
        "last_voted": now,
        "filename": filename
    }
    entries.append(new_entry)
    save_voted_files(entries)
    return 1


def main():
    file_path = get_preview_active_file()

    if not file_path:
        print("No active Preview document found")
        return 1

    count = vote_for_file(file_path)
    filename = Path(file_path).name
    print(f"Voted for: {filename}")
    print(f"Total votes: {count}")
    print(f"Path: {file_path}")
    return 0


if __name__ == "__main__":
    exit(main())
