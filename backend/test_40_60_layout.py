"""
Test script for intelligent 40/60 layout system
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from generate_infographic import analyze_image_layout, generate_infographic
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')

def test_layout_analysis():
    """Test the intelligent layout analysis"""
    print("\n" + "="*70)
    print("🧪 TESTING INTELLIGENT 40/60 LAYOUT SYSTEM")
    print("="*70 + "\n")
    
    # Find a test image
    test_images = [
        "ai_generated_background.png",
        "test_background.png",
        "backend/test_output.png"
    ]
    
    test_image = None
    for img in test_images:
        if os.path.exists(img):
            test_image = img
            break
    
    if not test_image:
        print("❌ No test image found. Please ensure you have a test image.")
        return
    
    print(f"📸 Testing with image: {test_image}\n")
    
    # Test layout analysis
    layout = analyze_image_layout(test_image)
    
    if layout:
        print("\n✅ Layout Analysis Complete!")
        print(f"\n📊 Layout Details:")
        print(f"   Optimal Position: {layout['product_zone']['position']}")
        print(f"   Orientation: {layout['layout_orientation']}")
        print(f"   Layout Score: {layout['layout_score']:.3f}")
        print(f"\n🖼️  Product Zone (40%):")
        print(f"   Position: ({layout['product_zone']['x']}, {layout['product_zone']['y']})")
        print(f"   Size: {layout['product_zone']['width']} x {layout['product_zone']['height']}px")
        print(f"\n📝 Text Zone (60%):")
        print(f"   Position: ({layout['text_zone']['x']}, {layout['text_zone']['y']})")
        print(f"   Size: {layout['text_zone']['width']} x {layout['text_zone']['height']}px")
        print(f"   Background: {'Dark' if layout['is_dark_background'] else 'Light'}")
        print(f"   Text Color: {layout['text_color']}")
        print(f"   Background Brightness: {layout['background_brightness']:.1f}/255")
        
        # Test full generation
        print("\n" + "-"*70)
        print("🎨 Testing Full Infographic Generation...")
        print("-"*70 + "\n")
        
        product_data = {
            'headline': "Premium Quality",
            'bullets': [
                {'text': 'Advanced formula for best results', 'icon_svg_path': None},
                {'text': 'Clinically tested and proven', 'icon_svg_path': None},
                {'text': 'Safe for daily use', 'icon_svg_path': None},
            ],
            'theme_color': '#FF6B9D',
            'font_family': "'Montserrat', sans-serif"
        }
        
        output_html = "/tmp/test_infographic_40_60.html"
        output_png = "/tmp/test_infographic_40_60.png"
        
        result = generate_infographic(
            image_path=test_image,
            product_data=product_data,
            output_html=output_html,
            output_png=output_png
        )
        
        if os.path.exists(result):
            file_size = os.path.getsize(result) / 1024
            print(f"\n✅ Test Complete!")
            print(f"   Output: {result}")
            print(f"   Size: {file_size:.1f} KB")
            print(f"   HTML: {output_html}")
        else:
            print(f"\n❌ Generation failed")
    else:
        print("❌ Layout analysis failed")

if __name__ == "__main__":
    test_layout_analysis()
