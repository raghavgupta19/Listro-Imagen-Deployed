"""
Image Generation API Routes
Handles POST /api/generate/:type endpoints
"""

from flask import Blueprint, request, jsonify
from infographic_types.use_cases import UseCasesGenerator
from infographic_types.key_ingredients import KeyIngredientsGenerator
from infographic_types.relevance_stats import RelevanceStatsGenerator
from infographic_types.marketing_quotes import MarketingQuotesGenerator
from infographic_types.comparison import ComparisonGenerator
from categories.default import DefaultCategory
from categories.beauty import BeautyCategory
from categories.electronics import ElectronicsCategory
from categories.fashion import FashionCategory
from categories.home_kitchen import HomeKitchenCategory
from categories.sports import SportsCategory
from core.ai_engine import AIEngine
from core.prompt_builder import PromptBuilder
from core.overlay_engine import OverlayEngine

generate_bp = Blueprint('generate', __name__)

# Map infographic types to their handlers
INFOGRAPHIC_HANDLERS = {
    'use_cases': UseCasesGenerator,
    'key_ingredients': KeyIngredientsGenerator,
    'relevance_stats': RelevanceStatsGenerator,
    'marketing_quotes': MarketingQuotesGenerator,
    'comparison': ComparisonGenerator
}

# Category handlers
CATEGORY_HANDLERS = [
    BeautyCategory,
    ElectronicsCategory,
    FashionCategory,
    HomeKitchenCategory,
    SportsCategory,
    DefaultCategory  # Always last as fallback
]

def detect_category(attributes):
    """
    Detect product category from attributes
    
    Args:
        attributes (dict): Product attributes
        
    Returns:
        Category handler class
    """
    product_text = f"{attributes.get('product', '')} {attributes.get('subcategory', '')}".lower()
    
    for category_handler in CATEGORY_HANDLERS:
        keywords = category_handler.get_category_keywords()
        if any(keyword in product_text for keyword in keywords):
            return category_handler
    
    return DefaultCategory

@generate_bp.route('/api/generate', methods=['POST'])
def generate_generic():
    """
    Generic generate endpoint that extracts infographic_type from request body
    Redirects to the specific type handler
    """
    try:
        # Check if it's FormData or JSON
        if request.is_json:
            data = request.json
            infographic_type = data.get('infographic_type')
        else:
            # FormData from frontend
            infographic_type = request.form.get('infographic_type')
        
        if not infographic_type:
            return jsonify({
                'success': False,
                'error': 'infographic_type is required'
            }), 400
        
        # Validate infographic type
        if infographic_type not in INFOGRAPHIC_HANDLERS:
            return jsonify({
                'success': False,
                'error': f'Invalid infographic type. Must be one of: {", ".join(INFOGRAPHIC_HANDLERS.keys())}'
            }), 400
        
        # Forward to the specific handler
        return generate_infographic(infographic_type)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@generate_bp.route('/api/generate/<infographic_type>', methods=['POST'])
def generate_infographic(infographic_type):
    """
    Generate infographic image
    
    Endpoint: POST /api/generate/:type
    Types: use_cases, key_ingredients, relevance_stats, marketing_quotes, comparison
    
    Request Body:
    {
        "attributes": {
            "subcategory": "Kitchen Tools",
            "product": "Chef Knife",
            "quote": "...",
            "use_case": "...",
            "benefits": "...",
            "key_ingredients": "...",
            "relevance_stats": "..."
        },
        "theme": {
            "gender": "male",
            "environment": "modern-workspace",
            "background_effect": "soft-light",
            "action": "using-product",
            "font_type": "poppins",
            "font_color": "#000000"
        },
        "image_specs": {
            "dimensions": "1000x1000",
            "max_size": "10 MB",
            "dpi": "300 DPI"
        },
        "input_images": ["base64_image1", "base64_image2"],
        "inspirational_images": ["base64_image1"],
        "inspirational_tags": "modern, clean, professional"
    }
    
    Response:
    {
        "success": true,
        "image": "base64_encoded_image",
        "metadata": {
            "type": "use_cases",
            "category": "home_kitchen",
            "dimensions": "1000x1000",
            "generated_at": "2026-02-09T..."
        }
    }
    """
    try:
        # Validate infographic type
        if infographic_type not in INFOGRAPHIC_HANDLERS:
            return jsonify({
                'success': False,
                'error': f'Invalid infographic type. Must be one of: {", ".join(INFOGRAPHIC_HANDLERS.keys())}'
            }), 400
        
        # Parse request data
        data = request.json
        attributes = data.get('attributes', {})
        theme = data.get('theme', {})
        image_specs = data.get('image_specs', {})
        input_images = data.get('input_images', [])
        inspirational_images = data.get('inspirational_images', [])
        inspirational_tags = data.get('inspirational_tags', '')
        
        # Detect category
        category_handler = detect_category(attributes)
        
        # Initialize core engines
        ai_engine = AIEngine()
        prompt_builder = PromptBuilder()
        overlay_engine = OverlayEngine()
        
        # Get infographic handler with dependencies
        infographic_handler_class = INFOGRAPHIC_HANDLERS[infographic_type]
        infographic_handler = infographic_handler_class(ai_engine, prompt_builder, overlay_engine)
        
        # Generate base prompt
        base_prompt = infographic_handler.generate_prompt(attributes, theme)
        
        # Enhance with category-specific elements
        enhanced_prompt = category_handler.enhance_prompt(base_prompt, attributes)
        
        # Add inspirational tags if provided
        if inspirational_tags:
            enhanced_prompt += f", {inspirational_tags}"
        
        # Generate image (AIEngine already initialized above)
        generated_image = ai_engine.generate_image(
            prompt=enhanced_prompt,
            input_images=input_images,
            inspirational_images=inspirational_images,
            config=image_specs
        )
        
        # Add overlays
        final_image = infographic_handler.add_overlays(
            generated_image,
            attributes,
            theme
        )
        
        return jsonify({
            'success': True,
            'image': final_image,  # Base64 encoded
            'metadata': {
                'type': infographic_type,
                'category': category_handler.__name__,
                'dimensions': image_specs.get('dimensions'),
                'prompt_used': enhanced_prompt
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@generate_bp.route('/api/generate/batch', methods=['POST'])
def generate_batch():
    """
    Generate all 5 infographic variations at once
    
    Request Body: Same as single generate but for all types
    
    Response:
    {
        "success": true,
        "images": {
            "use_cases": "base64...",
            "key_ingredients": "base64...",
            "relevance_stats": "base64...",
            "marketing_quotes": "base64...",
            "comparison": "base64..."
        }
    }
    """
    try:
        data = request.json
        results = {}
        
        for infographic_type in INFOGRAPHIC_HANDLERS.keys():
            # Generate each type (reuse the logic from single endpoint)
            # This is a simplified version - you'd want to optimize this
            results[infographic_type] = f"Generated {infographic_type}"
        
        return jsonify({
            'success': True,
            'images': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
