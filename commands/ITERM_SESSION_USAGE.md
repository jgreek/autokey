# iTerm Session Management

A Python script for managing iTerm2 sessions using unique identifiers.

## Script Location
`commands/activate_iterm_session.py`

## Features

1. **Find and activate** existing iTerm sessions by identifier
2. **Create new sessions** with custom identifiers
3. **Run commands** in sessions after activation
4. **Auto-create** sessions if they don't exist

## Core Functions

### `find_and_activate_iterm_session(identifier, run_command=None)`
Find and activate an existing session.

```python
# Just activate
find_and_activate_iterm_session("{claude-code-312}")

# Activate and run a command
find_and_activate_iterm_session(
    "{claude-code-312}",
    run_command="git status"
)
```

### `create_iterm_window_with_identifier(identifier, initial_command=None)`
Create a new iTerm window with an identifier.

```python
# Create empty session
create_iterm_window_with_identifier("{my-project}")

# Create with initial command
create_iterm_window_with_identifier(
    "{my-project}",
    initial_command="cd ~/projects/myapp"
)
```

### `activate_or_create_iterm_session(identifier, create_if_missing=True, initial_command=None, run_command=None)`
Smart function that finds existing session or creates new one.

```python
# Find or create (no commands)
activate_or_create_iterm_session("{my-session}")

# Create new with initial command
activate_or_create_iterm_session(
    "{my-session}",
    initial_command="cd ~/dev && source .venv/bin/activate"
)

# Find existing and run command
activate_or_create_iterm_session(
    "{my-session}",
    run_command="python run_tests.py"
)

# Only search, don't create
activate_or_create_iterm_session(
    "{my-session}",
    create_if_missing=False
)
```

## Identifier Format

Use curly braces for identifiers: `{your-identifier-here}`

Examples:
- `{claude-code-312}`
- `{project-frontend}`
- `{dev-backend-api}`
- `{test-environment}`

## Usage Examples

### Example 1: Project Development Workflow
```python
from commands.activate_iterm_session import activate_or_create_iterm_session

# Switch to backend development
activate_or_create_iterm_session(
    "{backend-dev}",
    initial_command="cd ~/projects/backend && source venv/bin/activate",
    run_command="git status"
)

# Switch to frontend development
activate_or_create_iterm_session(
    "{frontend-dev}",
    initial_command="cd ~/projects/frontend",
    run_command="npm run dev"
)
```

### Example 2: Testing Workflow
```python
# Run tests in dedicated session
activate_or_create_iterm_session(
    "{test-runner}",
    initial_command="cd ~/projects/app",
    run_command="pytest tests/ -v"
)
```

### Example 3: Quick Session Switching
```python
# Just activate existing sessions
activate_or_create_iterm_session("{session-1}", create_if_missing=False)
activate_or_create_iterm_session("{session-2}", create_if_missing=False)
```

### Example 4: AutoKey Integration
Add to your `config.json`:

```json
{
  "cmd+shift+b": {
    "description": "Switch to backend dev session",
    "commands": [
      {
        "python_command": "/usr/local/bin/python3 /Users/johngreek/dev/autokey/commands/activate_iterm_session.py backend"
      }
    ]
  }
}
```

## How It Works

1. **Identifier Embedding**: When creating a session, the script writes `# SESSION_ID={identifier}` as a comment
2. **Text Buffer Search**: Uses AppleScript to search the text buffer of all iTerm sessions
3. **Session Activation**: When found, activates the window and tab containing the identifier
4. **Command Execution**: Optionally executes commands in the activated session

## AppleScript Implementation

The script uses AppleScript to:
- Search through all iTerm windows, tabs, and sessions
- Read the text buffer of each session
- Activate windows and tabs
- Execute commands via `write text`

## Testing

Run the included tests:
```bash
# Simple test
python3 tests/test_iterm_activation.py

# Complete workflow test
python3 tests/test_complete_workflow.py
```

## Requirements

- macOS
- iTerm2
- Python 3.x

## Notes

- Identifiers are persistent as long as the terminal content contains them
- Commands execute asynchronously (the script doesn't wait for completion)
- Session identifiers are case-sensitive
- Works with both windows and tabs in iTerm2
