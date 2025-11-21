#!/bin/bash
# Run script for vibe-to-music application
# Uses the explicit Python path to ensure correct interpreter

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Use the explicit Python path
PYTHON_PATH="/Library/Frameworks/Python.framework/Versions/3.11/bin/python3"

# Check if Python exists at that path
if [ ! -f "$PYTHON_PATH" ]; then
    echo "Error: Python not found at $PYTHON_PATH"
    echo "Trying to find Python..."
    PYTHON_PATH=$(which python3)
    if [ -z "$PYTHON_PATH" ]; then
        echo "Error: Could not find python3"
        exit 1
    fi
    echo "Using: $PYTHON_PATH"
fi

# Change to script directory and run
cd "$SCRIPT_DIR"
"$PYTHON_PATH" main.py

