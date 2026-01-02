# MC Utility

A collection of utility scripts for various tasks.

## Photo Resizer

Converts JPEG images to JPG format and compresses them to approximately 30 KB.

### Installation

1. Install Python 3.6 or higher
2. Install required dependencies:
   ```bash
   pip install Pillow
   ```

   Or if using a requirements file:
   ```bash
   pip install -r requirements.txt
   ```

### Usage

#### Quick Start (Using Running Script)

**On macOS/Linux:**
```bash
# Make the script executable (first time only)
chmod +x photo-resizer/run.sh

# Run the script
./photo-resizer/run.sh input_image.jpeg
./photo-resizer/run.sh input_image.jpeg output_image.jpg
./photo-resizer/run.sh input_image.jpeg output_image.jpg 25
```

**On Windows:**
```cmd
photo-resizer\run.bat input_image.jpeg
photo-resizer\run.bat input_image.jpeg output_image.jpg
photo-resizer\run.bat input_image.jpeg output_image.jpg 25
```

The running scripts automatically check for dependencies and install them if needed.

#### Direct Python Usage

**Basic Usage:**
Convert a JPEG image to JPG format with 30 KB target size:
```bash
python photo-resizer/image_resizer.py input_image.jpeg
```

**Specify Output File:**
```bash
python photo-resizer/image_resizer.py input_image.jpeg output_image.jpg
```

**Custom Target Size:**
```bash
python photo-resizer/image_resizer.py input_image.jpeg output_image.jpg 25
```

### Examples

```bash
# Using the running script (recommended)
./photo-resizer/run.sh photo.jpeg
./photo-resizer/run.sh photo.jpeg compressed.jpg
./photo-resizer/run.sh photo.jpeg compressed.jpg 25

# Or directly with Python
python photo-resizer/image_resizer.py photo.jpeg
python photo-resizer/image_resizer.py photo.jpeg compressed.jpg
python photo-resizer/image_resizer.py photo.jpeg compressed.jpg 25
```

### Features

- Automatically converts JPEG to JPG format
- Compresses images to target file size (default: 30 KB)
- Optimizes image quality to achieve target size
- Handles RGBA, LA, and P image modes by converting to RGB
- Provides detailed output with file sizes and quality settings

---

## PDF Resizer

Compresses PDF files to less than 1 MB using various compression techniques.

### Installation

1. Install Python 3.6 or higher
2. Install required dependencies:
   ```bash
   pip install pypdf pdf2image Pillow
   ```

   Or if using a requirements file:
   ```bash
   pip install -r requirements.txt
   ```

3. **For best compression results (recommended):**
   - Install Ghostscript:
     - **macOS:** `brew install ghostscript`
     - **Linux:** `sudo apt-get install ghostscript` (Debian/Ubuntu) or `sudo yum install ghostscript` (RHEL/CentOS)
     - **Windows:** Download from [Ghostscript website](https://www.ghostscript.com/download/gsdnld.html)
   
   Ghostscript provides the most effective PDF compression, especially for files with images.

### Usage

#### Quick Start (Using Running Script)

**On macOS/Linux:**
```bash
# Make the script executable (first time only)
chmod +x pdf-resizer/run.sh

# Run the script
./pdf-resizer/run.sh document.pdf
./pdf-resizer/run.sh document.pdf compressed.pdf
./pdf-resizer/run.sh document.pdf compressed.pdf 0.5
```

**On Windows:**
```cmd
pdf-resizer\run.bat document.pdf
pdf-resizer\run.bat document.pdf compressed.pdf
pdf-resizer\run.bat document.pdf compressed.pdf 0.5
```

The running scripts automatically check for dependencies and install them if needed.

#### Direct Python Usage

**Basic Usage:**
Compress a PDF to less than 1 MB:
```bash
python pdf-resizer/pdf-resizer.py document.pdf
```

**Specify Output File:**
```bash
python pdf-resizer/pdf-resizer.py document.pdf compressed.pdf
```

**Custom Target Size:**
```bash
python pdf-resizer/pdf-resizer.py document.pdf compressed.pdf 0.5
```

### Examples

```bash
# Using the running script (recommended)
./pdf-resizer/run.sh document.pdf
./pdf-resizer/run.sh document.pdf compressed.pdf
./pdf-resizer/run.sh document.pdf compressed.pdf 0.5

# Or directly with Python
python pdf-resizer/pdf-resizer.py document.pdf
python pdf-resizer/pdf-resizer.py document.pdf compressed.pdf
python pdf-resizer/pdf-resizer.py document.pdf compressed.pdf 0.5
```

### Features

- Compresses PDF files to target size (default: 1 MB)
- **Multiple compression methods:**
  - Ghostscript (most effective, recommended) - compresses images and content
  - Image-based compression - converts pages to images and rebuilds PDF
  - Basic PDF compression - uses pypdf for content stream compression
- Automatically tries the best available method
- Removes unnecessary metadata
- Automatically skips compression if file is already below target size
- Provides detailed output with file sizes
- Supports custom target sizes (e.g., 0.5 MB for 500 KB)

