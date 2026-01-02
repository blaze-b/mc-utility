#!/usr/bin/env python3
"""
Image Resizer - Convert JPEG to JPG and compress to ~30 KB

This script converts JPEG images to JPG format and compresses them
to approximately 30 KB in size.
"""

import os
import sys
from PIL import Image
import io


def compress_image(input_path, output_path, target_size_kb=30):
    """
    Compress an image to approximately the target size in KB.
    
    Args:
        input_path (str): Path to input image file
        output_path (str): Path to output image file
        target_size_kb (int): Target file size in KB (default: 30)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Open the image
        with Image.open(input_path) as img:
            # Convert to RGB if necessary (removes alpha channel, etc.)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Create a white background
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = rgb_img
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Target size in bytes
            target_size_bytes = target_size_kb * 1024
            
            # Binary search for optimal quality
            quality_min = 1
            quality_max = 95
            quality = 85  # Start with a reasonable quality
            
            best_quality = quality
            best_size = float('inf')
            
            # Try to find the best quality that gets us close to target size
            for _ in range(20):  # Max 20 iterations
                # Save to memory buffer to check size
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=quality, optimize=True)
                size = buffer.tell()
                
                if abs(size - target_size_bytes) < abs(best_size - target_size_bytes):
                    best_size = size
                    best_quality = quality
                
                if size < target_size_bytes:
                    # Too small, increase quality
                    quality_min = quality
                    quality = (quality + quality_max) // 2
                else:
                    # Too large, decrease quality
                    quality_max = quality
                    quality = (quality_min + quality) // 2
                
                if quality_min >= quality_max - 1:
                    break
            
            # Save with best quality found
            img.save(output_path, format='JPEG', quality=best_quality, optimize=True)
            
            # Get final file size
            final_size = os.path.getsize(output_path)
            final_size_kb = final_size / 1024
            
            print(f"✓ Successfully compressed image")
            print(f"  Input:  {input_path} ({os.path.getsize(input_path) / 1024:.2f} KB)")
            print(f"  Output: {output_path} ({final_size_kb:.2f} KB)")
            print(f"  Quality: {best_quality}")
            
            return True
            
    except FileNotFoundError:
        print(f"✗ Error: File not found: {input_path}")
        return False
    except Exception as e:
        print(f"✗ Error processing image: {str(e)}")
        return False


def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print("Usage: python image_resizer.py <input_image> [output_image] [target_size_kb]")
        print("\nExamples:")
        print("  python image_resizer.py photo.jpeg")
        print("  python image_resizer.py photo.jpeg photo.jpg")
        print("  python image_resizer.py photo.jpeg photo.jpg 30")
        sys.exit(1)
    
    input_path = sys.argv[1]
    
    # Generate output path if not provided
    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        # Change extension to .jpg
        base_name = os.path.splitext(input_path)[0]
        output_path = f"{base_name}.jpg"
    
    # Get target size if provided
    target_size_kb = 30
    if len(sys.argv) >= 4:
        try:
            target_size_kb = int(sys.argv[3])
        except ValueError:
            print(f"✗ Warning: Invalid target size '{sys.argv[3]}', using default 30 KB")
    
    # Check if input file exists
    if not os.path.exists(input_path):
        print(f"✗ Error: Input file does not exist: {input_path}")
        sys.exit(1)
    
    # Compress the image
    success = compress_image(input_path, output_path, target_size_kb)
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()

