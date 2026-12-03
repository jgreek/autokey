#!/usr/bin/env python3
"""
Build script to create AutoKey.app bundle with all necessary files.
"""

import shutil
import subprocess
from pathlib import Path

def build_app():
    script_dir = Path(__file__).parent
    app_path = script_dir / "AutoKey.app"
    resources_path = app_path / "Contents" / "Resources"
    
    print("Building AutoKey.app...")
    
    # Copy Python files to Resources
    files_to_copy = [
        "autokey.py",
        "autokey_tray.py",
        "config.json", 
        "vlc_controller.py",
        "keyboard_rec.py",
        "recorded_sequence.json"
    ]
    
    for file in files_to_copy:
        src = script_dir / file
        if src.exists():
            dst = resources_path / file
            print(f"Copying {file}...")
            shutil.copy2(src, dst)
        else:
            print(f"Warning: {file} not found, skipping...")
    
    # Copy commands directory
    commands_src = script_dir / "commands"
    if commands_src.exists():
        commands_dst = resources_path / "commands"
        if commands_dst.exists():
            shutil.rmtree(commands_dst)
        print("Copying commands directory...")
        shutil.copytree(commands_src, commands_dst)
    
    # Copy data directory if it exists
    data_src = script_dir / "data"
    if data_src.exists():
        data_dst = resources_path / "data"
        if data_dst.exists():
            shutil.rmtree(data_dst)
        print("Copying data directory...")
        shutil.copytree(data_src, data_dst)
    else:
        # Create empty data directory
        (resources_path / "data").mkdir(exist_ok=True)
    
    # Install dependencies using pip
    print("Installing Python dependencies...")
    try:
        subprocess.run([
            "pip", "install", "--target", str(resources_path), "pynput", "rumps"
        ], check=True, capture_output=True)
        print("Dependencies installed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Warning: Failed to install dependencies: {e}")
        print("You may need to install pynput manually in the app bundle.")
    
    print(f"\nAutoKey.app created successfully at: {app_path}")
    print("\nTo use the app:")
    print("1. Double-click AutoKey.app to launch")
    print("2. Grant accessibility permissions when prompted")
    print("3. The app will run in the background and monitor keyboard input")
    print("\nNote: You can also run it from Terminal with:")
    print(f"open '{app_path}'")

if __name__ == "__main__":
    build_app()