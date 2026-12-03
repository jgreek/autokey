"""Cheat sheet display for AutoKey."""

from typing import Any, Callable, Dict, List


class CheatSheetPrinter:
    """Prints the AutoKey cheat sheet to the console."""

    def __init__(self, config: Dict[str, Any], dock_apps: List[str]):
        self.config = config
        self.dock_apps = dock_apps

    def print_cheat_sheet(self) -> None:
        """Print the full cheat sheet to the console."""
        print("\n" + "=" * 60)
        print("AutoKey Cheat Sheet".center(60))
        print("=" * 60)

        self._print_section("Triplet Commands", lambda k: len(k) == 3)
        self._print_section("Function Key Commands", lambda k: k.startswith('f') and k[1:].isdigit(), upper=True)
        self._print_section("Command + Number Shortcuts", lambda k: k.startswith('cmd+'))
        self._print_dock_commands()

        print("\n" + "=" * 60)

    def _print_section(self, title: str, matches: Callable[[str], bool], upper: bool = False) -> None:
        """Print the config entries whose key matches."""
        print(f"\n{title}:")
        print("-" * 60)
        for key, command_config in self.config.items():
            if matches(key):
                label = key.upper() if upper else key
                print(f"{label:<10} {self.get_description(key, command_config)}")

    def _print_dock_commands(self) -> None:
        """Print dock commands section."""
        print("\nDock Commands (Function Keys):")
        print("-" * 60)
        for i, app in enumerate(self.dock_apps[:12], 1):
            print(f"F{i:<9} Activate {app}")

    def get_description(self, key: str, command_config: Dict[str, Any]) -> str:
        """Get a human-readable description for a command."""
        commands = command_config.get("commands", [])
        if commands and 'url' in commands[0]:
            browser = commands[0].get('browser', 'default')
            return f"{command_config.get('description', 'URL')} ({browser})"
        return command_config.get("description", "No description provided")
