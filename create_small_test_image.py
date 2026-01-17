#!/usr/bin/env python3
"""
Create a smaller test image to avoid UDP packet size issues
"""

from PIL import Image
import os

def create_small_test_image():
    """Create a small test image that fits in UDP packets"""
    print("Creating small test image for UDP transmission...")
    
    # Create a simple small image (400x300 pixels)
    width, height = 400, 300
    
    # Create a colorful test image
    from PIL import ImageDraw
    
    # Create new image
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw some test patterns
    # Rectangle
    draw.rectangle([50, 50, 150, 150], fill='red', outline='black')
    # Circle
    draw.ellipse([200, 50, 300, 150], fill='blue', outline='black')
    # Triangle
    draw.polygon([350, 150, 300, 250, 400, 250], fill='green', outline='black')
    
    # Add some text
    draw.text((100, 200), "FANET Test", fill='black')
    draw.text((100, 220), "Adaptive vs Static", fill='black')
    
    # Save with high quality first to check size
    img.save('test_small.jpg', quality=95, optimize=True)
    
    # Check file size
    size_kb = os.path.getsize('test_small.jpg') / 1024
    print(f"Small test image created: {size_kb:.1f}KB")
    
    if size_kb > 30:
        print("Image still too large, creating even smaller...")
        # Resize further
        img_small = img.resize((300, 225), Image.Resampling.LANCZOS)
        img_small.save('test_small.jpg', quality=90, optimize=True)
        size_kb = os.path.getsize('test_small.jpg') / 1024
        print(f"Final small test image: {size_kb:.1f}KB")
    
    if size_kb < 50:
        print("✅ Image size should work with UDP")
    else:
        print("❌ Image may still be too large for UDP")
    
    return size_kb

if __name__ == "__main__":
    create_small_test_image()
