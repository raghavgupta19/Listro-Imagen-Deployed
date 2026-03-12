"""
Integration wrapper for HTML/Playwright infographic generation.
This module provides a bridge between the existing Flask API and the new HTML-based approach.
"""

import os
import tempfile
import base64
import logging
from PIL import Image
from typing import Dict, List, Optional
from generate_infographic import generate_infographic, detect_safe_zones, extract_dominant_colors
from utils.icon_engine import enrich_bullets

logger = logging.getLogger(__name__)


def apply_html_overlay(
    base_image: Image.Image,
    product_image: Image.Image = None,
    overlay_data: Dict = None,
    theme_color: str = "#e98ea1",
    font_family: str = "'Montserrat', sans-serif"
) -> Image.Image:
    """
    Apply HTML-based 40/60 layout: 40% product image + 60% text overlay.
    
    Args:
        base_image: PIL Image object (AI-generated background)
        product_image: PIL Image object (product photo for 40% zone)
        overlay_data: Dictionary containing:
            - headline: Main title text (optional)
            - bullets: List of bullet point dicts [{text, icon_path}, ...]
        theme_color: Hex color for accents
        font_family: CSS font family string
    
    Returns:
        PIL Image with 40% product + 60% text overlay
    """
    logger.info("🎨 Using HTML/Playwright 40/60 layout approach")
    
    # Create temporary directory for processing
    with tempfile.TemporaryDirectory() as temp_dir:
        # Save base image to temp file
        temp_bg_path = os.path.join(temp_dir, "background.png")
        base_image.save(temp_bg_path, format="PNG")
        
        # 1. TEMPLATE SELECTION (Now passed from ai/image_generator.py)
        selected_template = overlay_data.get('template_name', 'infographic_template.html')
        suggested_position = overlay_data.get('position', 'right')
        overlay_type_raw = overlay_data.get('overlay_type', '')
        
        logger.info(f"🎭 Using template: {selected_template} (AI Position: {suggested_position})")

        # NOTE: We do NOT overlay the product image anymore because Gemini generates
        # the background WITH the product already naturally positioned in it.
        temp_product_path = None
        logger.info(f"📸 Using AI-generated background with product already integrated")

        # Extract dominant colors from the product image and use as theme_color
        extracted_colors = extract_dominant_colors(temp_bg_path)
        product_theme_color = extracted_colors[0] if extracted_colors else theme_color
        logger.info(f"🎨 Product-matched theme color: {product_theme_color} (extracted from image)")

        # Prepare product data for HTML template
        product_data = {
            'headline': overlay_data.get('headline', overlay_data.get('title', '')),
            'bullets': [],
            'theme_color': product_theme_color,
            'font_family': font_family,
            'overlay_type': overlay_type_raw,
            'template_name': selected_template,
            'position': suggested_position
        }
        
        # ... (rest of bullet processing and API call)
        
        # Process bullets - convert from various formats
        bullets_raw = overlay_data.get('bullets', overlay_data.get('bullet_points', []))
        
        if isinstance(bullets_raw, list):
            for bullet in bullets_raw:
                if isinstance(bullet, dict):
                    # Already in dict format
                    product_data['bullets'].append({
                        'text': bullet.get('text', bullet.get('content', '')),
                        'icon_svg_path': bullet.get('icon_svg_path', bullet.get('icon', ''))
                    })
                elif isinstance(bullet, str):
                    # Simple string format
                    product_data['bullets'].append({
                        'text': bullet.lstrip('•·●▪-–—* ').strip(),
                        'icon_svg_path': ''
                    })
        elif isinstance(bullets_raw, str):
            # String with line breaks
            for line in bullets_raw.split('\n'):
                line = line.strip()
                if line:
                    product_data['bullets'].append({
                        'text': line.lstrip('•-* '),  # Remove bullet markers
                        'icon_svg_path': ''
                    })

        # Enrich bullets with auto-matched inline SVG icons (icon_engine)
        product_data['bullets'] = enrich_bullets(product_data['bullets'])
        
        # Setup output paths
        temp_html_path = os.path.join(temp_dir, "infographic.html")
        temp_png_path = os.path.join(temp_dir, "output.png")
        
        # Always use 2000x2000 viewport to match the HTML canvas div size
        # The HTML canvas is hardcoded to 2000x2000 CSS pixels, so viewport must match
        # Otherwise Playwright captures at wrong size and coordinates are misaligned
        viewport = (2000, 2000)
        
        logger.info(f"📊 Processing overlay with {len(product_data['bullets'])} bullets")
        logger.info(f"📐 Viewport: {viewport[0]}x{viewport[1]}")
        
        # Generate infographic with 40/60 layout
        try:
            output_path = generate_infographic(
                image_path=temp_bg_path,
                product_data=product_data,
                output_html=temp_html_path,
                output_png=temp_png_path,
                viewport=viewport,
                product_image_path=temp_product_path
            )
            
            # Load the generated PNG
            result_image = Image.open(output_path)
            logger.info("✅ HTML overlay applied successfully")
            
            return result_image
            
        except Exception as e:
            logger.error(f"❌ HTML overlay generation failed: {e}")
            logger.exception("Full traceback:")
            # Fallback to original image
            return base_image


def convert_overlay_data_to_html_format(overlay_type: str, overlay_data: Dict) -> Dict:
    """
    Convert various overlay data formats to standardized format for HTML rendering.
    
    Args:
        overlay_type: Type of overlay (e.g., 'key_ingredients', 'use_cases', etc.)
        overlay_data: Raw overlay data from API
    
    Returns:
        Standardized dictionary for HTML template
    """
    standardized = {
        'headline': '',
        'bullets': [],
        'theme_color': '#e98ea1',
        'font_family': "'Montserrat', sans-serif",
        'overlay_type': overlay_type  # Preserve overlay type for template selection
    }
    
    # Extract headline/title — accepts 'headline', 'title', 'heading', or 'main_text'
    standardized['headline'] = overlay_data.get(
        'headline',
        overlay_data.get('title', overlay_data.get('heading', overlay_data.get('main_text', '')))
    )
    
    def _clean(t):
        """Strip leading bullet/dash markers and whitespace from text."""
        return t.lstrip('•·●▪-–—* ').strip() if t else ''

    # Extract bullets based on overlay type
    if overlay_type == 'key_ingredients':
        ingredients = overlay_data.get('ingredients', [])
        for ing in ingredients:
            if isinstance(ing, dict):
                name = _clean(ing.get('name', ''))
                benefit = _clean(ing.get('benefit', ''))
                text = f"{name}: {benefit}" if benefit else name
                standardized['bullets'].append({
                    'text': text,
                    'icon_svg_path': ing.get('icon', '')
                })
    
    elif overlay_type == 'use_cases':
        use_cases = overlay_data.get('use_cases', overlay_data.get('bullets', []))
        for case in use_cases:
            if isinstance(case, dict):
                standardized['bullets'].append({
                    'text': _clean(case.get('text', case.get('description', ''))),
                    'icon_svg_path': case.get('icon', '')
                })
            elif isinstance(case, str):
                standardized['bullets'].append({
                    'text': _clean(case),
                    'icon_svg_path': ''
                })
    
    elif overlay_type in ['marketing_quotes', 'marketing_quote']:
        # For marketing quotes, use the quote field directly
        quote_text = overlay_data.get('quote', overlay_data.get('text', ''))
        if quote_text:
            # Split quote into lines for display
            quote_lines = [line.strip() for line in quote_text.split('\n') if line.strip()]
            # For HTML templates, we want the FULL quote in headline usually, 
            # as the template handles wrapping and scaling.
            standardized['headline'] = quote_text
            # Keep bullets for transition if needed
            if len(quote_lines) > 1:
                standardized['bullets'] = [{'text': line, 'icon_svg_path': ''} for line in quote_lines[1:]]
            standardized['quote'] = quote_text
            standardized['overlay_type'] = 'marketing_quotes'
        else:
            # Fallback if no quote text
            standardized['headline'] = overlay_data.get('headline', '')
            standardized['overlay_type'] = 'marketing_quotes'

    elif overlay_type in ['relevance_stats', 'statistics', 'stats']:
        # For statistics, extract value/label pairs
        stats = overlay_data.get('stats', [])
        standardized['headline'] = overlay_data.get('heading', 'PROVEN RESULTS')
        standardized['overlay_type'] = 'relevance_stats' # Use standard type for template
        
        for stat in stats:
            if isinstance(stat, dict):
                val = stat.get('value', '')
                lab = stat.get('label', '')
                if val or lab:
                    standardized['bullets'].append({
                        'text': f"{val} {lab}".strip(),
                        'icon_svg_path': 'sparkle' # Use generic sparkle icon for stats
                    })
    
    elif overlay_type == 'comparison':
        # For comparisons, extract as needed
        bullets = overlay_data.get('bullets', overlay_data.get('points', []))
        for bullet in bullets:
            if isinstance(bullet, dict):
                standardized['bullets'].append({
                    'text': _clean(bullet.get('text', '')),
                    'icon_svg_path': bullet.get('icon', '')
                })
            elif isinstance(bullet, str):
                standardized['bullets'].append({
                    'text': _clean(bullet),
                    'icon_svg_path': ''
                })
    
    else:
        # Generic extraction
        bullets = overlay_data.get('bullets', overlay_data.get('items', []))
        if isinstance(bullets, list):
            for bullet in bullets:
                if isinstance(bullet, dict):
                    standardized['bullets'].append({
                        'text': _clean(bullet.get('text', bullet.get('content', ''))),
                        'icon_svg_path': bullet.get('icon', bullet.get('icon_svg_path', ''))
                    })
                elif isinstance(bullet, str):
                    standardized['bullets'].append({
                        'text': _clean(bullet),
                        'icon_svg_path': ''
                    })
    
    # Extract theme color if provided
    if 'theme_color' in overlay_data:
        standardized['theme_color'] = overlay_data['theme_color']
    if 'accent_color' in overlay_data:
        standardized['theme_color'] = overlay_data['accent_color']
    
    # Extract font family if provided
    if 'font_family' in overlay_data:
        standardized['font_family'] = overlay_data['font_family']
    
    # Auto-enrich all bullets with icon SVGs via icon engine
    standardized['bullets'] = enrich_bullets(standardized['bullets'])

    return standardized
