"""
Overlay System Demo and Test Script

This script demonstrates all 5 infographic types with example data.
Use this to test the overlay system with sample images.
"""

import sys
import os
from PIL import Image

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.overlay_renderer import apply_infographic_overlay


def demo_use_cases():
    """Demo: Use Cases / Benefits infographic"""
    print("\n=== Use Cases Demo ===")
    
    # Sample overlay data
    overlay_data = {
        'heading': 'Top Benefits',
        'use_cases': [
            'Reduces wrinkles by 40% in 4 weeks',
            'Natural organic ingredients',
            'Dermatologist tested and approved',
            'Suitable for all skin types'
        ],
        'icons': ['sparkle', 'leaf', 'shield', 'checkmark']
    }
    
    theme = {
        'accent_color': (255, 107, 107),  # Coral red
        'text_color': (255, 255, 255)      # White
    }
    
    # Create sample image (or load your own)
    sample_image = Image.new('RGB', (1024, 1024), (230, 180, 150))
    
    result = apply_infographic_overlay(
        sample_image,
        'use_cases',
        overlay_data,
        theme
    )
    
    output_path = 'demo_use_cases.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def demo_key_ingredients():
    """Demo: Key Ingredients infographic"""
    print("\n=== Key Ingredients Demo ===")
    
    overlay_data = {
        'heading': 'Key Ingredients',
        'ingredients': [
            'Hyaluronic Acid - Deep hydration',
            'Vitamin C - Brightening effect',
            'Retinol - Anti-aging properties',
            'Aloe Vera - Soothing & calming'
        ],
        'icons': ['drop', 'sun', 'sparkle', 'leaf']
    }
    
    theme = {
        'accent_color': (76, 175, 80),   # Green
        'text_color': (255, 255, 255)
    }
    
    sample_image = Image.new('RGB', (1024, 1024), (200, 220, 200))
    
    result = apply_infographic_overlay(
        sample_image,
        'key_ingredients',
        overlay_data,
        theme
    )
    
    output_path = 'demo_ingredients.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def demo_statistics():
    """Demo: Statistics infographic"""
    print("\n=== Statistics Demo ===")
    
    overlay_data = {
        'heading': 'Proven Results',
        'stats': [
            {'value': '92%', 'label': 'Customer Satisfaction'},
            {'value': '10M+', 'label': 'Products Sold Worldwide'},
            {'value': '4.8★', 'label': 'Average Rating'}
        ],
        'layout': 'vertical'
    }
    
    theme = {
        'accent_color': (33, 150, 243),  # Blue
        'text_color': (255, 255, 255)
    }
    
    sample_image = Image.new('RGB', (1024, 1024), (180, 200, 220))
    
    result = apply_infographic_overlay(
        sample_image,
        'statistics',
        overlay_data,
        theme
    )
    
    output_path = 'demo_statistics.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def demo_marketing_quote():
    """Demo: Marketing Quote infographic"""
    print("\n=== Marketing Quote Demo ===")
    
    overlay_data = {
        'quote': 'Transform your skin with the power of nature',
        'author': 'Dr. Sarah Johnson, Dermatologist'
    }
    
    theme = {
        'accent_color': (255, 193, 7),   # Amber
        'text_color': (255, 255, 255)
    }
    
    sample_image = Image.new('RGB', (1024, 1024), (220, 200, 180))
    
    result = apply_infographic_overlay(
        sample_image,
        'marketing_quote',
        overlay_data,
        theme
    )
    
    output_path = 'demo_quote.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def demo_comparison():
    """Demo: Comparison infographic"""
    print("\n=== Comparison Demo ===")
    
    overlay_data = {
        'left': {
            'title': 'Before',
            'points': [
                'Dry and dull skin',
                'Visible fine lines',
                'Uneven texture',
                'Dark spots'
            ]
        },
        'right': {
            'title': 'After',
            'points': [
                'Hydrated and glowing',
                'Smooth appearance',
                'Even skin tone',
                'Radiant complexion'
            ]
        }
    }
    
    theme = {
        'accent_color': (156, 39, 176),  # Purple
        'text_color': (255, 255, 255)
    }
    
    sample_image = Image.new('RGB', (1024, 1024), (210, 190, 220))
    
    result = apply_infographic_overlay(
        sample_image,
        'comparison',
        overlay_data,
        theme
    )
    
    output_path = 'demo_comparison.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def demo_with_real_image(image_path: str):
    """
    Demo with a real product image.
    
    Args:
        image_path: Path to your product image
    """
    print(f"\n=== Testing with real image: {image_path} ===")
    
    if not os.path.exists(image_path):
        print(f"✗ Image not found: {image_path}")
        return
    
    # Load image
    base_image = Image.open(image_path)
    
    # Test with use cases overlay
    overlay_data = {
        'heading': 'Why Choose This Product',
        'use_cases': [
            'Premium quality materials',
            'Eco-friendly and sustainable',
            'Award-winning design',
            'Trusted by millions'
        ],
        'icons': ['sparkle', 'recycle', 'heart', 'checkmark']
    }
    
    theme = {
        'accent_color': (255, 87, 34),   # Deep Orange
        'text_color': (255, 255, 255)
    }
    
    # Optional: Specify preferred zone
    image_specs = {
        'preferred_zone': 'right'  # Can be 'left', 'right', 'top', 'bottom'
    }
    
    result = apply_infographic_overlay(
        base_image,
        'use_cases',
        overlay_data,
        theme,
        image_specs
    )
    
    output_path = 'demo_real_image_result.jpg'
    result.save(output_path, quality=95)
    print(f"✓ Saved to {output_path}")
    return result


def run_all_demos():
    """Run all demo functions"""
    print("=" * 60)
    print("OVERLAY SYSTEM DEMO")
    print("=" * 60)
    print("\nGenerating demo images for all 5 infographic types...")
    
    try:
        demo_use_cases()
        demo_key_ingredients()
        demo_statistics()
        demo_marketing_quote()
        demo_comparison()
        
        print("\n" + "=" * 60)
        print("✓ All demos completed successfully!")
        print("=" * 60)
        print("\nGenerated files:")
        print("  - demo_use_cases.jpg")
        print("  - demo_ingredients.jpg")
        print("  - demo_statistics.jpg")
        print("  - demo_quote.jpg")
        print("  - demo_comparison.jpg")
        
    except Exception as e:
        print(f"\n✗ Error during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    # Run all demos
    run_all_demos()
    
    # Uncomment to test with a real image:
    # demo_with_real_image('path/to/your/product/image.jpg')
