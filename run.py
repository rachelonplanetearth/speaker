#!/usr/bin/env python3
"""
Launcher script for vibe-to-music application.
This script ensures we use the correct Python interpreter.
"""

import sys
import os
import subprocess

# Explicit Python path that works
PYTHON_PATH = "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3"

# Get the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_SCRIPT = os.path.join(SCRIPT_DIR, "main.py")

def main():
    # Check if the explicit Python path exists
    if os.path.exists(PYTHON_PATH):
        python_cmd = PYTHON_PATH
    else:
        # Fallback to current Python
        python_cmd = sys.executable
        print(f"Warning: {PYTHON_PATH} not found, using {python_cmd}")
    
    # Change to script directory
    os.chdir(SCRIPT_DIR)
    
    # Run main.py with the correct Python
    try:
        subprocess.run([python_cmd, MAIN_SCRIPT], check=False)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error running application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

