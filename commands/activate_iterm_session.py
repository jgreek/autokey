import subprocess
import time
from typing import Optional


def find_and_activate_iterm_session(identifier: str, run_command: Optional[str] = None) -> bool:
    """
    Find and activate an iTerm2 window/tab containing the specified identifier.

    Args:
        identifier: The identifier text to search for (e.g., '{claude-code-312}')
        run_command: Optional command to run in the session after activation

    Returns:
        True if session was found and activated, False otherwise
    """
    # Build the command execution part
    command_part = ""
    if run_command:
        command_part = f'''
        tell foundSessionRef
            write text "{run_command}"
        end tell'''

    apple_script = f'''
    tell application "iTerm"
        activate
        set foundSession to false
        set targetId to "{identifier}"
        set foundSessionRef to missing value

        repeat with aWindow in windows
            repeat with aTab in tabs of aWindow
                repeat with aSession in sessions of aTab
                    set sessionText to text of aSession

                    -- Check if identifier is in session text
                    if sessionText contains targetId then
                        -- Select the window
                        select aWindow
                        -- Bring tab to front
                        tell aWindow
                            tell aTab
                                select
                            end tell
                        end tell
                        set foundSessionRef to aSession
                        set foundSession to true
                        exit repeat
                    end if
                end repeat
                if foundSession then exit repeat
            end repeat
            if foundSession then exit repeat
        end repeat

        -- Run command if session was found
        if foundSession then{command_part}
        end if

        return foundSession
    end tell
    '''

    try:
        result = subprocess.run(['osascript', '-e', apple_script],
                              capture_output=True, text=True, check=True)
        return result.stdout.strip().lower() == 'true'
    except subprocess.CalledProcessError:
        return False


def create_iterm_window_with_identifier(identifier: str, initial_command: Optional[str] = None) -> None:
    """
    Create a new iTerm2 window with the specified identifier.

    Args:
        identifier: The identifier to set for the new window (e.g., '{claude-code-789}')
        initial_command: Optional command to run in the new window
    """
    # Build the command lines
    command_line = ""
    if initial_command:
        command_line = f'\n            write text "{initial_command}"'

    apple_script = f'''
    tell application "iTerm"
        activate

        -- Create new window
        create window with default profile

        tell current session of current window
            -- Write identifier as a comment (searchable in text buffer)
            write text "# SESSION_ID={identifier}"{command_line}
        end tell
    end tell
    '''

    subprocess.run(['osascript', '-e', apple_script])
    time.sleep(0.5)  # Give time for window creation


def activate_or_create_iterm_session(identifier: str,
                                     create_if_missing: bool = True,
                                     initial_command: Optional[str] = None,
                                     run_command: Optional[str] = None) -> bool:
    """
    Find and activate an iTerm session with the identifier, or create it if not found.

    Args:
        identifier: The identifier to search for or create
        create_if_missing: If True, create a new window if identifier not found
        initial_command: Command to run when creating new window
        run_command: Command to run after activating existing session

    Returns:
        True if session exists or was created, False if not found and not created
    """
    # First try to find existing session
    if find_and_activate_iterm_session(identifier, run_command):
        print(f"Found and activated existing session: {identifier}")
        if run_command:
            print(f"Executed command: {run_command}")
        return True

    # If not found and create_if_missing is True, create new session
    if create_if_missing:
        print(f"Session not found. Creating new session: {identifier}")
        create_iterm_window_with_identifier(identifier, initial_command)
        return True

    print(f"Session not found: {identifier}")
    return False


def switch_between_iterm_sessions(session_ids: list[str]) -> None:
    """
    Cycle through multiple iTerm sessions by their identifiers.

    Args:
        session_ids: List of session identifiers to cycle through
    """
    for session_id in session_ids:
        activate_or_create_iterm_session(session_id)
        time.sleep(1)  # Brief pause between switches


if __name__ == "__main__":
    # Example 1: Look for specific session, create if not found
    target_id = "{claude-code-312}"
    print(f"Searching for iTerm session: {target_id}")
    activate_or_create_iterm_session(target_id)

    time.sleep(2)

    # Example 2: Activate session and run a command
    print(f"\nActivating {target_id} and running command...")
    activate_or_create_iterm_session(
        target_id,
        run_command='echo "Hello from automation at $(date)"'
    )

    time.sleep(2)

    # Example 3: Create a new session with custom identifier and initial command
    new_id = "{claude-code-dev-main}"
    print(f"\nActivating or creating session: {new_id}")
    activate_or_create_iterm_session(
        new_id,
        initial_command="cd ~/dev/autokey && pwd"
    )

    time.sleep(2)

    # Example 4: Activate existing session and run a command
    print(f"\nActivating {new_id} and running git status...")
    activate_or_create_iterm_session(
        new_id,
        run_command="git status"
    )

    time.sleep(2)

    # Example 5: Switch between multiple sessions
    print("\nCycling through sessions...")
    switch_between_iterm_sessions([
        "{claude-code-312}",
        "{claude-code-dev-main}"
    ])
