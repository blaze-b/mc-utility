#!/bin/bash

# PDF Resizer Runner Script
# This script runs the Python PDF resizer with proper environment setup

# ./run.sh Meera_B9749065_Passport.pdf Meera_B9749065_Passport_Reduced.pdf 0.5
# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "✗ Error: Python 3 is not installed or not in PATH"
    echo "  Please install Python 3 to use this script"
    exit 1
fi

# Check if pypdf is installed
python3 -c "import pypdf" 2>/dev/null || python3 -c "import PyPDF2" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠ Warning: pypdf or PyPDF2 is not installed"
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

# Check if pdf2image is installed (optional but recommended)
python3 -c "import pdf2image" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠ Note: pdf2image is not installed (optional but recommended for better compression)"
    echo "  Install with: pip3 install pdf2image"
    echo "  On macOS, you may also need: brew install poppler"
fi

# Check if Ghostscript is available (optional but highly recommended)
if ! command -v gs &> /dev/null; then
    echo "⚠ Note: Ghostscript is not installed (optional but highly recommended for best compression)"
    echo "  Install with:"
    echo "    macOS: brew install ghostscript"
    echo "    Linux: sudo apt-get install ghostscript (or sudo yum install ghostscript)"
fi

# Run the Python script with all arguments passed through
python3 "$SCRIPT_DIR/pdf-resizer.py" "$@"

