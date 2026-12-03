#!/usr/bin/env python3
"""Simple test script for iTerm session activation with commands"""

import sys
import time
sys.path.append('/Users/johngreek/dev/autokey')

from commands.activate_iterm_session import find_and_activate_iterm_session, activate_or_create_iterm_session

# Test 1: Find and activate existing session
print("Test 1: Find existing session")
result = find_and_activate_iterm_session("{claude-code-test-456}")
print(f"Result: {result}")

time.sleep(2)

# Test 2: Find session and run a command
print("\nTest 2: Find session and run command")
result = find_and_activate_iterm_session(
    "{claude-code-test-456}",
    run_command="echo 'Test command executed successfully!'"
)
print(f"Result: {result}")

time.sleep(2)

# Test 3: Run a different command
print("\nTest 3: Run date command")
result = find_and_activate_iterm_session(
    "{claude-code-test-456}",
    run_command="date"
)
print(f"Result: {result}")

time.sleep(2)

# Test 4: Use the combined function with run_command
print("\nTest 4: Using activate_or_create with run_command")
activate_or_create_iterm_session(
    "{claude-code-test-456}",
    run_command="ls -la | head -10"
)

print("\nAll tests complete!")
