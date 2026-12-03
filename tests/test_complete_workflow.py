#!/usr/bin/env python3
"""Complete workflow test for iTerm session management"""

import sys
import time
sys.path.append('/Users/johngreek/dev/autokey')

from commands.activate_iterm_session import (
    find_and_activate_iterm_session,
    create_iterm_window_with_identifier,
    activate_or_create_iterm_session
)

def test_complete_workflow():
    """Test the complete workflow with all features"""

    # Create a fresh session for testing
    test_id = "{test-workflow-" + str(int(time.time())) + "}"

    print("=" * 60)
    print("COMPLETE WORKFLOW TEST")
    print("=" * 60)

    # Step 1: Try to find non-existent session
    print(f"\n1. Searching for non-existent session: {test_id}")
    result = find_and_activate_iterm_session(test_id)
    print(f"   Found: {result} (should be False)")

    time.sleep(1)

    # Step 2: Create the session
    print(f"\n2. Creating new session: {test_id}")
    create_iterm_window_with_identifier(test_id, "echo 'New session created!'")
    print("   Session created!")

    time.sleep(2)

    # Step 3: Find the newly created session
    print(f"\n3. Finding the newly created session: {test_id}")
    result = find_and_activate_iterm_session(test_id)
    print(f"   Found: {result} (should be True)")

    time.sleep(2)

    # Step 4: Activate and run a command
    print(f"\n4. Activating session and running 'pwd' command")
    result = find_and_activate_iterm_session(test_id, run_command="pwd")
    print(f"   Command executed: {result}")

    time.sleep(2)

    # Step 5: Run another command
    print(f"\n5. Running 'date' command in the session")
    result = find_and_activate_iterm_session(
        test_id,
        run_command="echo '---' && date && echo 'Current session: {}'".format(test_id)
    )
    print(f"   Command executed: {result}")

    time.sleep(2)

    # Step 6: Test the combined function with run_command
    print(f"\n6. Using activate_or_create with run_command")
    activate_or_create_iterm_session(
        test_id,
        run_command="echo 'This is a test from activate_or_create' && ls -l | head -5"
    )

    time.sleep(2)

    # Step 7: Create another session with initial command
    another_id = "{test-secondary-" + str(int(time.time())) + "}"
    print(f"\n7. Creating another session with initial commands: {another_id}")
    activate_or_create_iterm_session(
        another_id,
        initial_command="cd /tmp && pwd && ls -la | head -5"
    )

    time.sleep(2)

    # Step 8: Switch between the two sessions
    print(f"\n8. Switching between sessions with commands")
    print(f"   Switching to: {test_id}")
    activate_or_create_iterm_session(
        test_id,
        run_command="echo 'Back to first session!'"
    )

    time.sleep(2)

    print(f"   Switching to: {another_id}")
    activate_or_create_iterm_session(
        another_id,
        run_command="echo 'Now in second session!'"
    )

    print("\n" + "=" * 60)
    print("WORKFLOW TEST COMPLETE!")
    print("=" * 60)
    print(f"\nCreated sessions:")
    print(f"  - {test_id}")
    print(f"  - {another_id}")
    print("\nCheck your iTerm windows to see the executed commands!")

if __name__ == "__main__":
    test_complete_workflow()
