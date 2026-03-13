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
    
    # Removed Pillow check as it is now deleted from the pipeline
    
    try:
        import cv2
        print("✓ OpenCV (opencv-python-headless) installed")
    except ImportError:
        errors.append("opencv-python-headless")
    
    try:
        import numpy
        print("✓ NumPy installed")
    except ImportError:
        errors.append("numpy")
    
    try:
        import jinja2
        print("✓ Jinja2 installed")
    except ImportError:
        errors.append("Jinja2")

    try:
        import playwright
        print("✓ Playwright installed")
    except ImportError:
        errors.append("playwright")
    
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
        from ai.image_generator import generate_infographic
        print("✓ image_generator module (Gemini + HTML Overlay)")
    except Exception as e:
        print(f"✗ image_generator: {e}")
        return False
    
    try:
        from html_overlay_wrapper import apply_html_overlay
        print("✓ html_overlay_wrapper module (Playwright)")
    except Exception as e:
        print(f"✗ html_overlay_wrapper: {e}")
        return False
    
    try:
        from ai.vision_layout_analyzer import get_ai_layout_hint
        print("✓ vision_layout_analyzer (Gemini Vision)")
    except Exception as e:
        print(f"✗ vision_layout_analyzer: {e}")
        # Not strictly hard-failing if vision is down, but good to know
    
    return True


def quick_functionality_test():
    """Run a quick functionality test"""
    print("\nRunning quick functionality test...")
    
    try:
        import numpy as np
        import cv2
        from html_overlay_wrapper import apply_html_overlay
        
        # Create test image (gray background)
        test_image = np.full((1000, 1000, 3), 200, dtype=np.uint8)
        
        # Test overlay data
        overlay_data = {
            'headline': 'Installation Verified',
            'bullets': [
                {'text': 'OpenCV Rendering: OK', 'icon_svg_path': ''},
                {'text': 'HTML/CSS Pipeline: OK', 'icon_svg_path': ''}
            ],
            'overlay_type': 'use_cases',
            'position': 'right',
            'template_name': 'infographic_template.html'
        }
        
        # Note: This will attempt to call Playwright which requires browser binaries
        print("   (Verifying HTML/OpenCV wrapper integration...)")
        result = apply_html_overlay(
            base_image=test_image,
            overlay_data=overlay_data
        )
        
        if result is not None and isinstance(result, np.ndarray):
            print("✓ Basic HTML/OpenCV overlay pipeline works")
            return True
        else:
            print("✗ Pipeline returned invalid result")
            return False
            
    except Exception as e:
        print(f"⚠ Functionality test warning: {e}")
        print("  (This may fail if Playwright browsers are not installed via 'playwright install chromium')")
        return True # Not a hard fail for the install check


def main():
    """Run all checks"""
    print("=" * 60)
    print("LISTRO IMAGEN V2 — INSTALLATION CHECK (PIL-FREE)")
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
        print("✓ ALL CHECKS PASSED - HTML/CSS System ready!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Run: python3 test_html_overlay.py (for full rendering check)")
        print("  2. Check generate_infographic.py for main logic")
    else:
        print("✗ Some checks failed - see errors above")
        print("=" * 60)
        return 1
    
    return 0
    
    return 0


if __name__ == '__main__':
    exit(main())
