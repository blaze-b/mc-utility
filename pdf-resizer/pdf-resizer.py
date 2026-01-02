#!/usr/bin/env python3
"""
PDF Resizer - Compress PDF files to less than 1 MB

This script compresses PDF files to reduce their size to less than 1 MB
using various compression techniques.
"""

import os
import sys
import subprocess
import tempfile
from io import BytesIO

try:
    from pypdf import PdfWriter, PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    try:
        from PyPDF2 import PdfWriter, PdfReader
        PYPDF_AVAILABLE = True
    except ImportError:
        PYPDF_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False


def get_file_size_mb(file_path):
    """Get file size in MB."""
    return os.path.getsize(file_path) / (1024 * 1024)


def check_ghostscript():
    """Check if Ghostscript is available."""
    try:
        result = subprocess.run(['gs', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False


def compress_with_ghostscript(input_path, output_path, target_size_mb=1.0):
    """
    Compress PDF using Ghostscript (most effective method).
    
    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file
        target_size_mb (float): Target file size in MB
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not check_ghostscript():
        return False
    
    try:
        # Calculate DPI based on target size
        initial_size_mb = get_file_size_mb(input_path)
        size_ratio = target_size_mb / initial_size_mb
        
        # Start with reasonable DPI and adjust
        dpi_values = [150, 120, 100, 80, 72]
        
        for dpi in dpi_values:
            # Use Ghostscript to compress
            # -dPDFSETTINGS=/screen for maximum compression
            # -dCompatibilityLevel=1.4 for compatibility
            # -dNOPAUSE -dBATCH for non-interactive
            # -sDEVICE=pdfwrite for PDF output
            # -dDownsampleColorImages=true -dColorImageResolution=dpi
            # -dDownsampleGrayImages=true -dGrayImageResolution=dpi
            # -dDownsampleMonoImages=true -dMonoImageResolution=dpi
            
            cmd = [
                'gs',
                '-sDEVICE=pdfwrite',
                '-dCompatibilityLevel=1.4',
                '-dPDFSETTINGS=/screen',  # Maximum compression
                f'-dColorImageResolution={dpi}',
                f'-dGrayImageResolution={dpi}',
                f'-dMonoImageResolution={dpi}',
                '-dNOPAUSE',
                '-dBATCH',
                '-dQUIET',
                f'-sOutputFile={output_path}',
                input_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and os.path.exists(output_path):
                final_size_mb = get_file_size_mb(output_path)
                if final_size_mb <= target_size_mb:
                    return True
                # If still too large but smaller, keep trying lower DPI
                if final_size_mb < initial_size_mb:
                    continue
            else:
                # If command failed, try next DPI
                continue
        
        # If we get here, return the best compression we achieved
        if os.path.exists(output_path):
            return True
        
        return False
        
    except Exception as e:
        print(f"  Ghostscript error: {str(e)}")
        return False


def compress_with_images(input_path, output_path, target_size_mb=1.0):
    """
    Compress PDF by converting pages to images, compressing images, and rebuilding PDF.
    
    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file
        target_size_mb (float): Target file size in MB
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not PDF2IMAGE_AVAILABLE or not PIL_AVAILABLE:
        return False
    
    try:
        # Convert PDF to images with lower DPI
        dpi_values = [150, 120, 100, 80, 72]
        
        for dpi in dpi_values:
            try:
                images = convert_from_path(input_path, dpi=dpi)
            except Exception as e:
                print(f"  Error converting PDF to images: {str(e)}")
                return False
            
            # Compress images
            compressed_images = []
            for img in images:
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Compress image
                buffer = BytesIO()
                quality = 60  # Start with moderate quality
                
                # Try different quality levels
                for q in [60, 50, 40, 30, 20]:
                    buffer = BytesIO()
                    img.save(buffer, format='JPEG', quality=q, optimize=True)
                    if len(buffer.getvalue()) < 200 * 1024:  # Keep images under 200KB each
                        break
                
                compressed_images.append(buffer.getvalue())
            
            # Create new PDF from compressed images
            if compressed_images:
                first_img = Image.open(BytesIO(compressed_images[0]))
                other_imgs = [Image.open(BytesIO(img_data)) for img_data in compressed_images[1:]]
                
                first_img.save(output_path, 'PDF', 
                              resolution=100.0, 
                              save_all=True, 
                              append_images=other_imgs)
                
                final_size_mb = get_file_size_mb(output_path)
                if final_size_mb <= target_size_mb:
                    return True
                # If close enough or significantly reduced, accept it
                if final_size_mb < get_file_size_mb(input_path) * 0.8:
                    return True
        
        return False
        
    except Exception as e:
        print(f"  Image compression error: {str(e)}")
        return False


def compress_pdf_basic(input_path, output_path, target_size_mb=1.0):
    """
    Compress PDF using basic compression techniques.
    
    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file
        target_size_mb (float): Target file size in MB (default: 1.0)
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not PYPDF_AVAILABLE:
        print("✗ Error: pypdf or PyPDF2 is not installed")
        print("  Please install it: pip install pypdf")
        return False
    
    try:
        # Read the PDF
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        # Copy pages with compression
        for page in reader.pages:
            # Compress the page
            page.compress_content_streams()
            writer.add_page(page)
        
        # Remove metadata to save space
        writer.remove_links = True
        writer.remove_images = False
        
        # Write compressed PDF
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        # Check if we achieved target size
        final_size_mb = get_file_size_mb(output_path)
        
        if final_size_mb <= target_size_mb:
            print(f"✓ Successfully compressed PDF")
            print(f"  Input:  {input_path} ({get_file_size_mb(input_path):.2f} MB)")
            print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
            return True
        else:
            print(f"⚠ Warning: PDF is still {final_size_mb:.2f} MB (target: {target_size_mb:.2f} MB)")
            print(f"  Input:  {input_path} ({get_file_size_mb(input_path):.2f} MB)")
            print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
            print(f"  Note: Further compression may require image optimization")
            return True  # Still return True as we did compress it
            
    except Exception as e:
        print(f"✗ Error processing PDF: {str(e)}")
        return False


def compress_pdf_advanced(input_path, output_path, target_size_mb=1.0):
    """
    Compress PDF using advanced techniques including image compression.
    
    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file
        target_size_mb (float): Target file size in MB (default: 1.0)
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not PYPDF_AVAILABLE:
        print("✗ Error: pypdf or PyPDF2 is not installed")
        print("  Please install it: pip install pypdf")
        return False
    
    try:
        # Read the PDF
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        # Add all pages with aggressive compression
        for page_num, page in enumerate(reader.pages):
            try:
                # Compress content streams (this is the main compression)
                page.compress_content_streams()
            except Exception:
                # If compression fails, continue without it
                pass
            
            # Add page to writer
            writer.add_page(page)
        
        # Remove unnecessary metadata and links
        writer.remove_links = True
        
        # Try to remove annotations and other non-essential elements
        try:
            # Remove metadata dictionary to save space
            if hasattr(writer, '_info'):
                writer._info = {}
        except Exception:
            pass
        
        # Write to memory first to check size
        buffer = BytesIO()
        writer.write(buffer)
        buffer_size_mb = len(buffer.getvalue()) / (1024 * 1024)
        
        # If still too large, try additional compression passes
        if buffer_size_mb > target_size_mb:
            # Try re-compressing the result
            temp_buffer = BytesIO(buffer.getvalue())
            temp_reader = PdfReader(temp_buffer)
            writer2 = PdfWriter()
            
            for page in temp_reader.pages:
                try:
                    page.compress_content_streams()
                except Exception:
                    pass
                writer2.add_page(page)
            
            writer2.remove_links = True
            buffer2 = BytesIO()
            writer2.write(buffer2)
            buffer_size_mb = len(buffer2.getvalue()) / (1024 * 1024)
            
            if buffer_size_mb < buffer_size_mb:
                buffer = buffer2
        
        # Write to file
        with open(output_path, 'wb') as output_file:
            output_file.write(buffer.getvalue())
        
        final_size_mb = get_file_size_mb(output_path)
        
        if final_size_mb <= target_size_mb:
            print(f"✓ Successfully compressed PDF")
            print(f"  Input:  {input_path} ({get_file_size_mb(input_path):.2f} MB)")
            print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
            return True
        else:
            print(f"⚠ Warning: PDF is still {final_size_mb:.2f} MB (target: {target_size_mb:.2f} MB)")
            print(f"  Input:  {input_path} ({get_file_size_mb(input_path):.2f} MB)")
            print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
            reduction = ((get_file_size_mb(input_path) - final_size_mb) / get_file_size_mb(input_path)) * 100
            print(f"  Reduction: {reduction:.1f}%")
            
            if final_size_mb > target_size_mb * 1.5:
                print(f"  Note: To reach {target_size_mb:.2f} MB, you may need:")
                print(f"    - Specialized PDF tools (like Ghostscript)")
                print(f"    - Image compression tools")
                print(f"    - PDF optimization software")
            
            return True  # Still return True as we did compress it
        
    except Exception as e:
        print(f"✗ Error processing PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def compress_pdf(input_path, output_path, target_size_mb=1.0):
    """
    Main function to compress PDF files.
    
    Args:
        input_path (str): Path to input PDF file
        output_path (str): Path to output PDF file
        target_size_mb (float): Target file size in MB (default: 1.0)
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Check if input file exists
    if not os.path.exists(input_path):
        print(f"✗ Error: Input file does not exist: {input_path}")
        return False
    
    # Check initial file size
    initial_size_mb = get_file_size_mb(input_path)
    
    if initial_size_mb <= target_size_mb:
        print(f"✓ PDF is already {initial_size_mb:.2f} MB (target: {target_size_mb:.2f} MB)")
        print(f"  No compression needed")
        return True
    
    # Try basic compression first
    print(f"Compressing PDF from {initial_size_mb:.2f} MB to target {target_size_mb:.2f} MB...")
    
    # Try Ghostscript first (most effective)
    print("  Trying Ghostscript compression...")
    if compress_with_ghostscript(input_path, output_path, target_size_mb):
        if os.path.exists(output_path):
            final_size_mb = get_file_size_mb(output_path)
            if final_size_mb <= target_size_mb:
                print(f"✓ Successfully compressed PDF using Ghostscript")
                print(f"  Input:  {input_path} ({initial_size_mb:.2f} MB)")
                print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
                return True
    
    # Try image-based compression if Ghostscript didn't work or wasn't enough
    if os.path.exists(output_path) and get_file_size_mb(output_path) > target_size_mb:
        print("  Trying image-based compression...")
        if compress_with_images(input_path, output_path, target_size_mb):
            if os.path.exists(output_path):
                final_size_mb = get_file_size_mb(output_path)
                if final_size_mb <= target_size_mb:
                    print(f"✓ Successfully compressed PDF using image compression")
                    print(f"  Input:  {input_path} ({initial_size_mb:.2f} MB)")
                    print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
                    return True
    elif not os.path.exists(output_path):
        print("  Trying image-based compression...")
        if compress_with_images(input_path, output_path, target_size_mb):
            if os.path.exists(output_path):
                final_size_mb = get_file_size_mb(output_path)
                if final_size_mb <= target_size_mb:
                    print(f"✓ Successfully compressed PDF using image compression")
                    print(f"  Input:  {input_path} ({initial_size_mb:.2f} MB)")
                    print(f"  Output: {output_path} ({final_size_mb:.2f} MB)")
                    return True
    
    # Fall back to basic pypdf compression
    print("  Trying basic PDF compression...")
    return compress_pdf_advanced(input_path, output_path, target_size_mb)


def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print("PDF Resizer - Compress PDF files to less than 1 MB")
        print("\nUsage: python pdf-resizer.py <input_pdf> [output_pdf] [target_size_mb]")
        print("\nExamples:")
        print("  python pdf-resizer.py document.pdf")
        print("  python pdf-resizer.py document.pdf compressed.pdf")
        print("  python pdf-resizer.py document.pdf compressed.pdf 0.5")
        print("\nNote: Requires pypdf library")
        print("  Install with: pip install pypdf")
        sys.exit(1)
    
    input_path = sys.argv[1]
    
    # Generate output path if not provided
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        # Add _compressed suffix
        base_name = os.path.splitext(input_path)[0]
        ext = os.path.splitext(input_path)[1]
        output_path = f"{base_name}_compressed{ext}"
    
    # Get target size if provided
    target_size_mb = 1.0
    if len(sys.argv) >= 4:
        try:
            target_size_mb = float(sys.argv[3])
        except ValueError:
            print(f"✗ Warning: Invalid target size '{sys.argv[3]}', using default 1.0 MB")
    
    # Compress the PDF
    success = compress_pdf(input_path, output_path, target_size_mb)
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()

