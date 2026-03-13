"""
Test script for HTML/Playwright infographic generation system.
This script validates the new overlay approach without requiring full API setup.
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

print("="*70)
print("🧪 TESTING HTML/PLAYWRIGHT INFOGRAPHIC GENERATION SYSTEM")
print("="*70)

# Test 1: Check dependencies
print("\n📦 Test 1: Checking Dependencies...")
try:
    import cv2
    print("   ✅ OpenCV installed")
except ImportError:
    print("   ❌ OpenCV not found - run: pip install opencv-python-headless")
    sys.exit(1)

try:
    import jinja2
    print("   ✅ Jinja2 installed")
except ImportError:
    print("   ❌ Jinja2 not found - run: pip install Jinja2")
    sys.exit(1)

try:
    import playwright
    print("   ✅ Playwright installed")
except ImportError:
    print("   ❌ Playwright not found - run: pip install playwright")
    sys.exit(1)

try:
    from playwright.async_api import async_playwright
    print("   ✅ Playwright async API available")
except ImportError:
    print("   ❌ Playwright async API not available")
    sys.exit(1)

# Test 2: Check if Playwright browsers are installed
print("\n🎭 Test 2: Checking Playwright Browsers...")
import subprocess
result = subprocess.run(
    ["playwright", "install", "--dry-run", "chromium"],
    capture_output=True,
    text=True
)
if "chromium" in result.stdout.lower() or result.returncode == 0:
    print("   ✅ Playwright browsers are configured")
else:
    print("   ⚠️  Playwright browsers may not be installed")
    print("   Run: playwright install chromium")

# Test 3: Check template file exists
print("\n📄 Test 3: Checking Template File...")
template_path = Path(__file__).parent / "templates" / "infographic_template.html"
if template_path.exists():
    print(f"   ✅ Template found: {template_path}")
else:
    print(f"   ❌ Template not found: {template_path}")
    sys.exit(1)

# Test 4: Import main module
print("\n📥 Test 4: Importing Main Module...")
try:
    from generate_infographic import (
        detect_safe_zones,
        generate_html,
        render_html_to_png,
        generate_infographic
    )
    print("   ✅ Successfully imported generate_infographic module")
except Exception as e:
    print(f"   ❌ Failed to import: {e}")
    sys.exit(1)

# Test 5: Import wrapper module
print("\n📥 Test 5: Importing Wrapper Module...")
try:
    from html_overlay_wrapper import (
        apply_html_overlay,
        convert_overlay_data_to_html_format
    )
    print("   ✅ Successfully imported html_overlay_wrapper module")
except Exception as e:
    print(f"   ❌ Failed to import: {e}")
    sys.exit(1)

# Test 6: Create a test image
print("\n🖼️  Test 6: Creating Test Image...")
try:
    from PIL import Image, ImageDraw
    import numpy as np
    
    # Create a gradient test image
    test_img = Image.new('RGB', (2000, 2000))
    draw = ImageDraw.Draw(test_img)
    
    # Create gradient background
    for i in range(2000):
        color_val = int(255 * (i / 2000))
        draw.rectangle([(0, i), (2000, i+1)], fill=(color_val, 100, 200-color_val))
    
    test_img_path = Path(__file__).parent / "test_background.png"
    test_img.save(test_img_path)
    print(f"   ✅ Test image created: {test_img_path}")
except Exception as e:
    print(f"   ❌ Failed to create test image: {e}")
    sys.exit(1)

# Test 7: Test zone detection
print("\n🔍 Test 7: Testing Zone Detection...")
try:
    zones = detect_safe_zones(str(test_img_path), num_zones=4)
    print(f"   ✅ Detected {len(zones)} safe zones")
    print(f"   ℹ️  Best zone score: {zones[0]['contrast_score']:.3f}")
    print(f"   ℹ️  Recommended text color: {zones[0]['recommended_text_color']}")
except Exception as e:
    print(f"   ❌ Zone detection failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 8: Test HTML generation
print("\n🎨 Test 8: Testing HTML Generation...")
try:
    product_data = {
        'headline': "Test Product Benefits",
        'bullets': [
            {'text': 'Feature 1: High quality ingredients', 'icon_svg_path': ''},
            {'text': 'Feature 2: Clinically tested formula', 'icon_svg_path': ''},
            {'text': 'Feature 3: Safe for all skin types', 'icon_svg_path': ''},
        ],
        'theme_color': '#e98ea1',
        'font_family': "'Montserrat', sans-serif",
        'safe_zones': zones,
        'background_image_path': str(test_img_path)
    }
    
    output_html = Path(__file__).parent / "test_output.html"
    generate_html(
        str(template_path),
        str(output_html),
        product_data
    )
    
    if output_html.exists():
        print(f"   ✅ HTML generated: {output_html}")
        print(f"   ℹ️  File size: {output_html.stat().st_size} bytes")
    else:
        print(f"   ❌ HTML file not created")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ HTML generation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 9: Test Playwright rendering
print("\n🎬 Test 9: Testing Playwright Rendering...")
print("   ⏳ This may take 2-3 seconds...")
try:
    import asyncio
    
    output_png = Path(__file__).parent / "test_output.png"
    asyncio.run(render_html_to_png(
        str(output_html),
        str(output_png),
        viewport=(2000, 2000)
    ))
    
    if output_png.exists():
        print(f"   ✅ PNG rendered: {output_png}")
        print(f"   ℹ️  File size: {output_png.stat().st_size / 1024:.1f} KB")
        
        # Check dimensions
        rendered_img = Image.open(output_png)
        print(f"   ℹ️  Dimensions: {rendered_img.size[0]}x{rendered_img.size[1]}")
    else:
        print(f"   ❌ PNG file not created")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Playwright rendering failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 10: Test full pipeline
print("\n🚀 Test 10: Testing Full Pipeline...")
try:
    final_output = Path(__file__).parent / "test_final_infographic.png"
    
    generate_infographic(
        image_path=str(test_img_path),
        product_data={
            'headline': "Complete Pipeline Test",
            'bullets': [
                {'text': 'End-to-end test of HTML overlay system', 'icon_svg_path': ''},
                {'text': 'Zone detection + HTML + Playwright', 'icon_svg_path': ''},
                {'text': 'All components working together', 'icon_svg_path': ''},
            ],
            'theme_color': '#4CAF50',
            'font_family': "'Montserrat', sans-serif"
        },
        output_html=str(Path(__file__).parent / "test_final.html"),
        output_png=str(final_output),
        viewport=(2000, 2000)
    )
    
    if final_output.exists():
        print(f"   ✅ Full pipeline successful!")
        print(f"   ℹ️  Output: {final_output}")
    else:
        print(f"   ❌ Pipeline failed to produce output")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Full pipeline failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 11: Test wrapper integration
print("\n🔗 Test 11: Testing Wrapper Integration...")
try:
    base_pil_image = Image.open(test_img_path)
    
    overlay_data = {
        'headline': 'Wrapper Test',
        'bullets': [
            {'text': 'Testing PIL Image input', 'icon_svg_path': ''},
            {'text': 'Testing wrapper conversion', 'icon_svg_path': ''},
        ]
    }
    
    result_img = apply_html_overlay(
        base_image=base_pil_image,
        overlay_data=overlay_data,
        theme_color='#FF5722',
        font_family="'Montserrat', sans-serif"
    )
    
    if result_img and isinstance(result_img, Image.Image):
        print(f"   ✅ Wrapper integration successful")
        print(f"   ℹ️  Output type: {type(result_img)}")
        print(f"   ℹ️  Output size: {result_img.size}")
        
        wrapper_output = Path(__file__).parent / "test_wrapper_output.png"
        result_img.save(wrapper_output)
        print(f"   ℹ️  Saved to: {wrapper_output}")
    else:
        print(f"   ❌ Wrapper returned invalid result")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Wrapper integration failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Cleanup option
print("\n🧹 Cleanup...")
print("   Test files created:")
print(f"   - {test_img_path}")
print(f"   - {output_html}")
print(f"   - {output_png}")
print(f"   - {final_output}")
print(f"   - {wrapper_output}")
print("\n   To remove test files, run:")
print("   rm backend/test_*.png backend/test_*.html")

print("\n" + "="*70)
print("✅ ALL TESTS PASSED! HTML/Playwright system is working correctly.")
print("="*70)
print("\n💡 Next Steps:")
print("   1. Set USE_HTML_OVERLAY=true in backend/.env")
print("   2. Restart your Flask application")
print("   3. Test with actual API requests")
print("   4. Monitor logs for 'HTML Overlay Mode: ENABLED ✨'")
print("="*70)
