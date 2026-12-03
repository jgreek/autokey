"""AppleScript helper functions for macOS automation."""

import subprocess


def activate_app(app_name: str, window: str = '') -> None:
    """Activate a macOS application, optionally bringing a specific window to front."""
    script = f'''
    tell application "{app_name}"
        activate
    '''

    if window:
        script += f'''
        set index of window "{window}" to 1
        '''

    script += '''
    end tell
    '''

    subprocess.run(['osascript', '-e', script])
