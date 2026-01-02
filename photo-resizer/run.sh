#!/bin/bash

# Image Resizer Runner Script
# This script runs the Python image resizer with proper environment setup

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "✗ Error: Python 3 is not installed or not in PATH"
    echo "  Please install Python 3 to use this script"
    exit 1
fi

# Check if Pillow is installed
python3 -c "import PIL" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠ Warning: Pillow is not installed"
    echo "  Attempting to install Pillow..."
    pip3 install --user Pillow 2>/dev/null || pip3 install Pillow --break-system-packages 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "✗ Error: Failed to install Pillow automatically"
        echo ""
        echo "  Please install Pillow manually using one of these methods:"
        echo "  1. pip3 install --user Pillow"
        echo "  2. pip3 install Pillow --break-system-packages"
        echo "  3. Or use a virtual environment:"
        echo "     python3 -m venv venv"
        echo "     source venv/bin/activate"
        echo "     pip install Pillow"
        exit 1
    fi
fi

# Run the Python script with all arguments passed through
python3 "$SCRIPT_DIR/image_resizer.py" "$@"

