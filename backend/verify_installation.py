"""
Quick Installation Verification Script

Run this to verify that all components are properly installed.
"""

import sys
import os

def check_imports():
    """Check if all required packages are installed"""
    print("Checking imports...")
    errors = []
    
    try:
        import PIL
        print("✓ Pillow installed")
    except ImportError:
        errors.append("Pillow")
    
    try:
        import cv2
        print("✓ OpenCV installed")
    except ImportError:
        errors.append("opencv-python")
    
    try:
        import numpy
        print("✓ NumPy installed")
    except ImportError:
        errors.append("numpy")
    
    try:
        import cairosvg
        print("✓ cairosvg installed")
    except ImportError:
        print("⚠ cairosvg not installed (optional, will use fallback icons)")
    
    if errors:
        print(f"\n✗ Missing packages: {', '.join(errors)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


def check_fonts():
    """Check if fonts are downloaded"""
    print("\nChecking fonts...")
    fonts_dir = os.path.join(os.path.dirname(__file__), 'assets', 'fonts')
    
    required_fonts = [
        'Montserrat-Regular.ttf',
        'Montserrat-Bold.ttf',
        'Poppins-Regular.ttf',
        'Poppins-Bold.ttf'
    ]
    
    missing = []
    for font in required_fonts:
        font_path = os.path.join(fonts_dir, font)
        if os.path.exists(font_path):
            print(f"✓ {font}")
        else:
            missing.append(font)
    
    if missing:
        print(f"\n⚠ Missing fonts: {', '.join(missing)}")
        print("Some fonts are missing but system will work with defaults")
        return True  # Not critical
    
    return True


def check_icons():
    """Check if icon files exist"""
    print("\nChecking icons...")
    icons_dir = os.path.join(os.path.dirname(__file__), 'assets', 'icons')
    
    if not os.path.exists(icons_dir):
        print("⚠ Icons directory not found")
        return True
    
    icon_files = os.listdir(icons_dir)
    svg_files = [f for f in icon_files if f.endswith('.svg')]
    
    print(f"✓ Found {len(svg_files)} icon files")
    
    return True


def check_modules():
    """Check if custom modules can be imported"""
    print("\nChecking custom modules...")
    
    sys.path.insert(0, os.path.dirname(__file__))
    
    try:
        from utils.zone_detector import ZoneDetector
        print("✓ zone_detector module")
    except Exception as e:
        print(f"✗ zone_detector: {e}")
        return False
    
    try:
        from utils.typography import TypographyEngine
        print("✓ typography module")
    except Exception as e:
        print(f"✗ typography: {e}")
        return False
    
    try:
        from utils.icon_manager import IconManager
        print("✓ icon_manager module")
    except Exception as e:
        print(f"✗ icon_manager: {e}")
        return False
    
    try:
        from utils.layout_engine import LayoutEngine
        print("✓ layout_engine module")
    except Exception as e:
        print(f"✗ layout_engine: {e}")
        return False
    
    try:
        from utils.infographic_types import render_infographic
        print("✓ infographic_types module")
    except Exception as e:
        print(f"✗ infographic_types: {e}")
        return False
    
    try:
        from utils.overlay_renderer import apply_infographic_overlay
        print("✓ overlay_renderer module (main API)")
    except Exception as e:
        print(f"✗ overlay_renderer: {e}")
        return False
    
    return True


def quick_functionality_test():
    """Run a quick functionality test"""
    print("\nRunning quick functionality test...")
    
    try:
        from PIL import Image
        from utils.overlay_renderer import apply_infographic_overlay
        
        # Create test image
        test_image = Image.new('RGB', (512, 512), (200, 200, 200))
        
        # Test overlay
        overlay_data = {
            'heading': 'Test',
            'use_cases': ['Feature 1', 'Feature 2']
        }
        
        theme = {
            'accent_color': (255, 100, 100),
            'text_color': (255, 255, 255)
        }
        
        result = apply_infographic_overlay(
            test_image,
            'use_cases',
            overlay_data,
            theme
        )
        
        if result.size == (512, 512):
            print("✓ Basic overlay rendering works")
            return True
        else:
            print("✗ Unexpected result")
            return False
            
    except Exception as e:
        print(f"✗ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("OVERLAY SYSTEM INSTALLATION CHECK")
    print("=" * 60)
    
    all_passed = True
    
    # Check imports
    if not check_imports():
        all_passed = False
    
    # Check fonts
    if not check_fonts():
        all_passed = False
    
    # Check icons
    if not check_icons():
        all_passed = False
    
    # Check modules
    if not check_modules():
        all_passed = False
    
    # Quick test
    if not quick_functionality_test():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL CHECKS PASSED - System ready to use!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Run: python demo_overlay_system.py")
        print("  2. Check generated demo images")
        print("  3. Read OVERLAY_SYSTEM_README.md for usage")
    else:
        print("✗ Some checks failed - see errors above")
        print("=" * 60)
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
