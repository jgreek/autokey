"""macOS Dock app reader."""

import plistlib
from pathlib import Path
from typing import List

DOCK_PLIST = Path.home() / "Library" / "Preferences" / "com.apple.dock.plist"


class DockReader:
    """Reads the list of apps from the macOS Dock."""

    def get_apps(self) -> List[str]:
        """Return app names from the Dock's persistent apps (plistlib reads the binary format)."""
        try:
            with open(DOCK_PLIST, 'rb') as f:
                plist_data = plistlib.load(f)
        except Exception as e:
            print(f"Could not read the Dock plist: {e}")
            return []

        return [
            label
            for app in plist_data.get('persistent-apps', [])
            if (label := app.get('tile-data', {}).get('file-label'))
        ]
