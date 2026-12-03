"""Configuration management for AutoKey."""

import json
import re
from pathlib import Path
from typing import Dict, Any

from commands.paths import PLACEHOLDERS

_PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")
_HOME_PREFIX = re.compile(r"(?<!\S)~(?=/)")


def expand_paths(value: str) -> str:
    """Fill in {placeholder} paths (see commands/paths.py) and leading ~/ in a command string."""
    def fill(match):
        name = match.group(1)
        if name not in PLACEHOLDERS:
            print(f"Warning: unknown placeholder {{{name}}} in config: {value}")
            return match.group(0)
        return str(PLACEHOLDERS[name])

    value = _PLACEHOLDER.sub(fill, value)
    return _HOME_PREFIX.sub(str(Path.home()), value)


class ConfigManager:
    """Handles loading, saving, and migrating AutoKey configuration."""

    def __init__(self, config_path: Path):
        self.config_path = config_path

    def load(self) -> Dict[str, Any]:
        """Load configuration from file, creating default if needed."""
        if not self.config_path.exists() or self.config_path.stat().st_size == 0:
            default_config = self._get_default_config()
            self.save(default_config)
            return self.expand(default_config)

        with open(self.config_path, 'r') as f:
            config = json.load(f)

        migrated_config = self.migrate(config)

        if migrated_config != config:
            print("Migrating config to new format...")
            self.save(migrated_config)

        return self.expand(migrated_config)

    @staticmethod
    def expand(config: Dict[str, Any]) -> Dict[str, Any]:
        """Return a copy with path placeholders filled in. Never saved back to disk."""
        return {
            key: {
                **entry,
                "commands": [
                    {k: expand_paths(v) if isinstance(v, str) else v for k, v in command.items()}
                    for command in entry["commands"]
                ],
            }
            for key, entry in config.items()
        }

    def save(self, config: Dict[str, Any]) -> None:
        """Save configuration to file."""
        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=2)

    def migrate(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate old config format to new format with descriptions and commands."""
        migrated_config = {}

        for key, value in config.items():
            if isinstance(value, dict) and "commands" in value:
                migrated_config[key] = value
                continue

            if isinstance(value, list):
                migrated_config[key] = {
                    "description": "No description provided",
                    "commands": value
                }

        return migrated_config

    def _get_default_config(self) -> Dict[str, Any]:
        """Return the default configuration."""
        return {
            "aaa": {
                "description": "Open Google Chrome",
                "commands": [
                    {"activate_command": "Google Chrome", "window": "", "delay": 3}
                ]
            },
            "py1": {
                "description": "Run test script",
                "commands": [
                    {
                        "python_command": "{autokey_python} {commands_dir}/script.py -n 5"
                    }
                ]
            }
        }
