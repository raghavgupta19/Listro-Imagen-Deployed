"""Integration wrapper for HTML/Playwright infographic generation.
This module provides a bridge between the Flask API and Playwright HTML-based rendering.
Uses cv2 instead of PIL for image operations (PIL removed from requirements).
"""

import os
import tempfile
import base64
import cv2
import numpy as np
import logging
from typing import Dict, List, Optional, Union
from generate_infographic import generate_infographic, detect_safe_zones, extract_dominant_colors
from utils.icon_engine import enrich_bullets

logger = logging.getLogger(__name__)


def apply_html_overlay(
    base_image: Union[np.ndarray, bytes],
    product_image: Union[np.ndarray, bytes] = None,
    overlay_data: Dict = None,
    theme_color: str = "#e98ea1",
    font_family: str = "'Montserrat', sans-serif"
) -> np.ndarray:
    """
    Apply HTML-based 40/60 layout: 40% product image + 60% text overlay.
    
    Args:
        base_image: OpenCV numpy array or PNG bytes (AI-generated background)
        product_image: OpenCV numpy array or PNG bytes (product photo for 40% zone), optional
        overlay_data: Dictionary containing:
            - headline: Main title text (optional)
            - bullets: List of bullet point dicts [{text, icon_path}, ...]
        theme_color: Hex color for accents
        font_family: CSS font family string
    
    Returns:
        OpenCV numpy array (BGR format, PNG data) with 40% product + 60% text overlay
    """
    logger.info("🎨 Using HTML/Playwright 40/60 layout approach")
    
    # Ensure overlay_data is not None
    if overlay_data is None:
        overlay_data = {}
    
    # Convert input image to file if needed
    # Handle numpy array or bytes input
    if isinstance(base_image, bytes):
        base_image_arr = cv2.imdecode(np.frombuffer(base_image, np.uint8), cv2.IMREAD_COLOR)
    elif isinstance(base_image, np.ndarray):
        base_image_arr = base_image
    else:
        raise ValueError(f"base_image must be numpy array or bytes, got {type(base_image)}")
    
    if product_image is not None:
        if isinstance(product_image, bytes):
            product_image_arr = cv2.imdecode(np.frombuffer(product_image, np.uint8), cv2.IMREAD_COLOR)
        elif isinstance(product_image, np.ndarray):
            product_image_arr = product_image
        else:
            product_image_arr = None
    else:
        product_image_arr = None
    
    # Create temporary directory for processing
    with tempfile.TemporaryDirectory() as temp_dir:
        # Save base image to temp file using cv2
        temp_bg_path = os.path.join(temp_dir, "background.png")
        cv2.imwrite(temp_bg_path, base_image_arr)
        
        # 1. TEMPLATE SELECTION (Now passed from ai/image_generator.py)
        selected_template = overlay_data.get('template_name', 'infographic_template.html')
        suggested_position = overlay_data.get('position', 'right')
        overlay_type_raw = overlay_data.get('overlay_type', '')
        
        # Add variant selection for quotes
        quote_variant = 'default'
        if 'marketing_quote' in overlay_type_raw.lower():
            # Rotate through quote variants
            import random
            variants = ['bold_first', 'all_caps', 'mixed_color']
            quote_variant = random.choice(variants)
            logger.info(f"🎭 Quote variant selected: {quote_variant}")
        
        overlay_data['quote_variant'] = quote_variant
        
        logger.info("\n" + "="*80)
        logger.info("🎭 TEMPLATE SELECTION & RENDERING")
        logger.info("="*80)
        logger.info(f"   📋 Template: {selected_template}")
        logger.info(f"   📍 Text Position: {suggested_position.upper()}")
        logger.info(f"   📊 Overlay Type: {overlay_type_raw}")
        logger.info(f"   🎨 Quote Variant: {quote_variant}")
        logger.info("="*80 + "\n")

        # NOTE: We do NOT overlay the product image anymore because Gemini generates
        # the background WITH the product already naturally positioned in it.
        temp_product_path = None
        logger.info(f"📸 Using AI-generated background with product already integrated")

        # Extract dominant colors from the product image and use as theme_color
        # Now using safe zone for better color selection
        layout_data = overlay_data.get('layout') if overlay_data else None
        safe_zone = layout_data.get('text_zone') if layout_data else None
        extracted_colors = extract_dominant_colors(temp_bg_path, safe_zone=safe_zone)
        product_theme_color = extracted_colors[0] if extracted_colors else theme_color
        logger.info(f"🎨 Product-matched theme color: {product_theme_color} (extracted from {'safe zone' if safe_zone else 'full image'})")

        # Determine text color based on background brightness and layout position
        # (This helps ensure text is readable over bright/dark product windows)
        def _pick_text_color(img_arr, position):
            gray = cv2.cvtColor(img_arr, cv2.COLOR_BGR2GRAY)
            h, w = gray.shape[:2]
            # Choose area where text lives based on suggested position
            if position == 'right':
                crop = gray[:, : int(w * 0.42)]
            elif position == 'left':
                crop = gray[:, int(w * 0.58) :]
            elif position == 'bottom':
                crop = gray[: int(h * 0.42), :]
            elif position == 'top':
                crop = gray[int(h * 0.58) :, :]
            else:
                crop = gray
            mean = float(np.mean(crop)) if crop.size else 128.0
            chosen_color = '#ffffff' if mean < 130 else '#1a1a1a'
            logger.info(f"   💡 Text zone brightness: {mean:.1f} → Text color: {chosen_color} (threshold=130)")
            return chosen_color

        product_text_color = overlay_data.get('text_color')
        if not product_text_color:
            product_text_color = _pick_text_color(base_image_arr, suggested_position)
        else:
            logger.info(f"   🎨 Using Vision-suggested text color: {product_text_color}")

        # Prepare product data for HTML template
        product_data = {
            'headline': overlay_data.get('headline', overlay_data.get('title', '')),
            'bullets': [],
            'theme_color': product_theme_color,
            'text_color': product_text_color,
            'font_family': font_family,
            'overlay_type': overlay_type_raw,
            'template_name': selected_template,
            'position': suggested_position
        }

        # Attempt to interpret the first bullet line as a heading when the input is a list or a string.
        # This allows inputs like "FEATURES:-\nYour bullet 1\nYour bullet 2" to render with a big heading.
        if not product_data['headline']:
            raw_heading_candidate = None
            if isinstance(overlay_data.get('bullets'), str):
                lines = [l.strip() for l in overlay_data['bullets'].split('\n') if l.strip()]
                if lines:
                    raw_heading_candidate = lines[0]
                    overlay_data['bullets'] = '\n'.join(lines[1:])
            elif isinstance(overlay_data.get('bullets'), list) and overlay_data['bullets']:
                first = overlay_data['bullets'][0]
                raw_heading_candidate = first.get('text') if isinstance(first, dict) else str(first)
                if raw_heading_candidate:
                    overlay_data['bullets'] = overlay_data['bullets'][1:]

            if raw_heading_candidate:
                import re
                if re.match(r'^(FEATURES\b|[A-Z0-9 ]{3,}[:\-–—]*$)', raw_heading_candidate.strip(), re.IGNORECASE):
                    cleaned = re.sub(r'[:\-–—]+$', '', raw_heading_candidate).strip()
                    product_data['headline'] = cleaned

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
            
            # Load the generated PNG using cv2 (no PIL)
            result_image = cv2.imread(output_path)
            if result_image is None:
                logger.error(f"❌ Failed to load PNG from {output_path}")
                return None
            logger.info(f"✅ HTML overlay applied successfully - Dimensions: {result_image.shape}")
            
            return result_image
            
        except Exception as e:
            logger.error(f"❌ HTML overlay generation failed: {e}")
            logger.exception("Full traceback:")
            # Return None - no PIL fallback available anymore
            return None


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
        # `headline` is what most HTML templates render as the main title/quote text
        'headline': '',
        'bullets': [],
        'theme_color': '#e98ea1',
        'font_family': "'Montserrat', sans-serif",
        'overlay_type': overlay_type,  # Preserve overlay type for template selection
        'position': overlay_data.get('position', 'right') # Default right, overridden by AI vision
    }
    
    # Extract headline/title — accepts 'headline', 'title', 'heading', or 'main_text'
    standardized['headline'] = overlay_data.get(
        'headline',
        overlay_data.get('title', overlay_data.get('heading', overlay_data.get('main_text', '')))
    )
    
    def _clean(t):
        """
        Normalize bullet/line text coming from the frontend.

        - Strips leading bullet/dash markers
        - Removes leading emoji / symbol sequences that fonts might not support
        - Collapses internal whitespace
        """
        if not t:
            return ''

        import re

        # Strip common bullet markers first
        s = t.lstrip('•·●▪-–—* ').strip()

        # Remove a leading run of non-alphanumeric/non-# characters (emoji, icons, etc.)
        # Example: \"🌸 Boosts Confidence\" → \"Boosts Confidence\"
        s = re.sub(r'^[^A-Za-z0-9#]+', '', s).lstrip()

        # Collapse repeated whitespace
        s = re.sub(r'\\s+', ' ', s)
        return s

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
        cleaned_bullets = []
        for case in use_cases:
            if isinstance(case, dict):
                text_val = _clean(case.get('text', case.get('description', '')))
                icon_val = case.get('icon', '')
            else:
                text_val = _clean(str(case))
                icon_val = ''

            if not text_val:
                continue

            # Shorten very long bullet sentences to the first phrase/sentence for better layout
            # This keeps bullets punchy like high-quality ecommerce creatives.
            if len(text_val) > 110:
                import re
                parts = re.split(r'[.!?]', text_val)
                first_clause = parts[0].strip()
                if len(first_clause) >= 40:
                    text_val = first_clause

            cleaned_bullets.append({
                'text': text_val,
                'icon_svg_path': icon_val
            })

        # Limit to a reasonable number of bullets for visual clarity
        standardized['bullets'] = cleaned_bullets[:6]
        # Some older templates/paths may look for `use_cases` explicitly
        standardized['use_cases'] = [b['text'] for b in standardized['bullets']]
    
    elif overlay_type in ['marketing_quotes', 'marketing_quote']:
        # For marketing quotes, use the quote field directly
        quote_text = overlay_data.get('quote', overlay_data.get('text', ''))
        if quote_text:
            # Clean hallucinated symbols and encoding artifacts
            import re
            quote_text = re.sub(r'[â^~…\.\-]+', ' ', quote_text).strip()
            quote_text = re.sub(r'\s+', ' ', quote_text)
            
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

        # Mirror the author field if present (templates may add it later)
        if 'author' in overlay_data and overlay_data.get('author'):
            standardized['author'] = overlay_data.get('author')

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
