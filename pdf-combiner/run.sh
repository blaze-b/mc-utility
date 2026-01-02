#!/bin/bash

# PDF Combiner Runner Script
# This script runs the Python PDF combiner with proper environment setup

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "✗ Error: Python 3 is not installed or not in PATH"
    echo "  Please install Python 3 to use this script"
    exit 1
fi

# Check if pypdf is installed
python3 -c "import pypdf" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠ Warning: pypdf is not installed"
    echo "  Attempting to install pypdf..."
    pip3 install --user pypdf 2>/dev/null || pip3 install pypdf --break-system-packages 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "✗ Error: Failed to install pypdf automatically"
        echo ""
        echo "  Please install pypdf manually using one of these methods:"
        echo "  1. pip3 install --user pypdf"
        echo "  2. pip3 install pypdf --break-system-packages"
        echo "  3. Or use a virtual environment:"
        echo "     python3 -m venv venv"
        echo "     source venv/bin/activate"
        echo "     pip install pypdf"
        exit 1
    fi
fi

# Check if tkinter is available (for GUI)
python3 -c "import tkinter" 2>/dev/null
TKINTER_AVAILABLE=$?

# If no arguments and tkinter not available, try system Python for GUI
if [ $# -eq 0 ] && [ $TKINTER_AVAILABLE -ne 0 ]; then
    # Try system Python on macOS
    if [ -f "/usr/bin/python3" ]; then
        SYSTEM_PYTHON_TKINTER=$(/usr/bin/python3 -c "import tkinter" 2>/dev/null && echo "yes" || echo "no")
        if [ "$SYSTEM_PYTHON_TKINTER" = "yes" ]; then
            echo "⚠ tkinter not available in current Python, using system Python for GUI..."
            /usr/bin/python3 "$SCRIPT_DIR/pdf_combiner.py" "$@"
            exit $?
        fi
    fi
    
    echo "⚠ Warning: tkinter is not available (GUI mode will not work)"
    echo ""
    echo "Solutions:"
    echo "1. Use system Python for GUI (macOS):"
    echo "   /usr/bin/python3 $SCRIPT_DIR/pdf_combiner.py"
    echo ""
    echo "2. Install tkinter for Homebrew Python (macOS):"
    echo "   brew install python-tk"
    echo ""
    echo "3. Use CLI mode instead:"
    echo "   $0 output.pdf file1.pdf file2.pdf"
    echo ""
    echo "4. On Linux: sudo apt-get install python3-tk"
    echo ""
    
    # If CLI mode (has arguments), continue anyway
    if [ $# -gt 0 ]; then
        echo "Continuing with CLI mode..."
    else
        exit 1
    fi
fi

# Run the Python script with all arguments passed through
python3 "$SCRIPT_DIR/pdf_combiner.py" "$@"

