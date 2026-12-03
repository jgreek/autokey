"""Archive Desktop files, then arrange the Preview and VLC windows.

Run as a script or call main(): moves everything on the Desktop into the
current year's pictures folder, then sends the window-layout shortcuts.
"""

import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from paths import DESKTOP_DIR, PICTURES_DIR


def transfer_files_to_yearly_archive(source_dir: Path, destination_base: Path) -> None:
    """Move everything in source_dir into destination_base/<current year>, skipping name clashes."""
    destination_dir = destination_base / str(datetime.now().year)
    destination_dir.mkdir(parents=True, exist_ok=True)

    for item in source_dir.iterdir():
        destination_item = destination_dir / item.name
        if destination_item.exists():
            print(f"Warning: {item.name} already exists in destination. Skipping...")
            continue
        try:
            shutil.move(str(item), str(destination_item))
            print(f"Moved: {item.name}")
        except Exception as e:
            print(f"Error moving {item.name}: {e}")


def osascript(script: str) -> None:
    subprocess.run(['osascript', '-e', script])


def switch_to_app(app_name: str) -> None:
    osascript(f'tell application "{app_name}" to activate')


def send_keyboard_shortcut(key: str, cmd: bool = False, opt: bool = False, shift: bool = False) -> None:
    """Press key with the given modifiers via System Events."""
    modifiers = [name for name, on in
                 (('command down', cmd), ('option down', opt), ('shift down', shift)) if on]
    osascript(f'tell application "System Events" to keystroke "{key}" using {{{", ".join(modifiers)}}}')
    time.sleep(0.2)  # Small delay between keypresses


def run_preview_vlc_sequence() -> None:
    """Execute the Preview and VLC window-layout shortcut sequence."""
    send_keyboard_shortcut('h', cmd=True, opt=True)
    switch_to_app("Preview")
    for key in ('1', 'e', 'w'):
        send_keyboard_shortcut(key, cmd=True, opt=True)
    switch_to_app("VLC")
    send_keyboard_shortcut('r', cmd=True, opt=True)
    switch_to_app("Preview")


def main() -> None:
    transfer_files_to_yearly_archive(DESKTOP_DIR, PICTURES_DIR)
    run_preview_vlc_sequence()


if __name__ == "__main__":
    main()
