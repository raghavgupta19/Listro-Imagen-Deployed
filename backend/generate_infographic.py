"""
Script: generate_infographic.py
Purpose: 
- Load AI-generated background image
- Detect safe zones for text overlay using OpenCV
- Generate an HTML template dynamically injecting text inside detected zones
- Render HTML using Playwright headless browser
- Export high-resolution PNG for e-commerce use

Requirements:
- Input: path to background image + product data (headline, bullets, icons)
- Output: high-res PNG infographic
- Dynamic font sizing and text wrapping within detected zones
- Support SVG icons inline with text
- Clean layout with flex/grid CSS
"""

import cv2
import numpy as np
import asyncio
import os
import base64
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from playwright.async_api import async_playwright
from typing import List, Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def extract_dominant_colors(image_path: str, n_colors: int = 5) -> List[str]:
    """
    Extract the most vibrant/saturated dominant colors from a product image.
    Uses K-means clustering, then ranks by saturation to find product accent colors.
    Skips near-white, near-black, and near-gray.

    Returns:
        List of hex color strings, most vibrant first.
    """
    img = cv2.imread(image_path)
    if img is None:
        return ['#e84393']

    # Resize for speed
    img_small = cv2.resize(img, (120, 120))
    img_rgb = cv2.cvtColor(img_small, cv2.COLOR_BGR2RGB)
    pixels = img_rgb.reshape(-1, 3).astype(np.float32)

    n = min(n_colors, len(pixels))
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    try:
        _, labels, centers = cv2.kmeans(
            pixels, n, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS
        )
    except Exception:
        return ['#e84393']

    unique_labels, counts = np.unique(labels, return_counts=True)
    sorted_idx = np.argsort(-counts)
    sorted_centers = centers[sorted_idx].astype(int)

    def vibrancy(r, g, b):
        mx, mn = max(r, g, b), min(r, g, b)
        saturation = (mx - mn) / mx if mx > 0 else 0
        lightness = (mx + mn) / 510.0                     # 0..1
        brightness_penalty = 1.0 - abs(lightness - 0.45) * 1.6
        return saturation * max(0.0, brightness_penalty)

    scored = []
    for r, g, b in sorted_centers:
        r, g, b = int(r), int(g), int(b)
        # Skip near-white
        if r > 225 and g > 225 and b > 225:
            continue
        # Skip near-black
        if max(r, g, b) < 35:
            continue
        # Skip near-gray (low saturation)
        sat = (max(r, g, b) - min(r, g, b)) / max(max(r, g, b), 1)
        if sat < 0.20:
            continue
        v = vibrancy(r, g, b)
        scored.append((v, f'#{r:02x}{g:02x}{b:02x}'))

    scored.sort(reverse=True)

    if scored:
        return [c for _, c in scored]

    # Fallback: most dominant color even if neutral
    r, g, b = sorted_centers[0]
    return [f'#{int(r):02x}{int(g):02x}{int(b):02x}']


def analyze_image_layout(background_image_path: str, product_image_path: str = None) -> Dict:
    """
    Detect where the product is and return STRICTLY non-overlapping layout zones.

    Split rules (enforced hard boundaries):
      • Product in RIGHT half  → text fills LEFT  extreme (0 … ~46 % width)
      • Product in LEFT  half  → text fills RIGHT extreme (~54 % … 100 %)
      • Product in BOTTOM half → text fills TOP   extreme (0 … ~46 % height)
      • Product in TOP   half  → text fills BOTTOM extreme (~54 % … 100 %)

    A mandatory GAP separates the product bbox from the text zone on every side.
    Also returns `dominant_colors` extracted from the image.
    """
    logger.info("🧠 Analyzing image layout — strict non-overlap split")

    img = cv2.imread(background_image_path)
    if img is None:
        logger.error(f"Failed to load image: {background_image_path}")
        return {}

    height, width = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    MARGIN = 60                               # inner padding inside text zone
    GAP    = int(min(width, height) * 0.15)  # 15 % hard gap between product and text

    # ── 1. Edge-based product detection (raw bbox, no padding) ──────────
    blurred = cv2.GaussianBlur(gray, (21, 21), 0)
    edges   = cv2.Canny(blurred, 40, 120)
    kernel  = np.ones((5, 5), np.uint8)
    edges   = cv2.dilate(edges, kernel, iterations=2)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    raw_bbox = None
    if contours:
        sorted_c = sorted(contours, key=cv2.contourArea, reverse=True)
        rx, ry, rw, rh = cv2.boundingRect(sorted_c[0])
        if rw * rh > width * height * 0.04:   # must be >4 % of image
            raw_bbox = (rx, ry, rw, rh)
            logger.info(f"   ✅ Product raw bbox: ({rx},{ry}) {rw}×{rh}")

    # ── 2. Extract dominant colors from the whole image ─────────────────
    dominant_colors = extract_dominant_colors(background_image_path)
    best_color = dominant_colors[0] if dominant_colors else '#e84393'
    logger.info(f"   🎨 Dominant colors: {dominant_colors[:3]}  → using {best_color}")

    # ── 3. Build strictly non-overlapping zones ─────────────────────────
    def _brightness(zone_x, zone_y, zone_w, zone_h):
        zw = min(zone_w, width  - zone_x)
        zh = min(zone_h, height - zone_y)
        if zw <= 0 or zh <= 0:
            return 128.0
        return float(np.mean(gray[zone_y:zone_y + zh, zone_x:zone_x + zw]))

    if raw_bbox:
        rx, ry, rw, rh = raw_bbox
        prod_cx = rx + rw / 2
        prod_cy = ry + rh / 2

        # ── CENTERED PRODUCT: force vertical layout ────────────────────────
        # If product is horizontally centered (35-65% range), use vertical split
        prod_cx_ratio = prod_cx / width
        if 0.35 < prod_cx_ratio < 0.65:
            logger.info(f"   🎯 Product CENTERED ({prod_cx_ratio:.1%}) → forcing vertical layout")
            # Place text at TOP, product at BOTTOM
            split_y = int(height * 0.35)  # text gets top 35%
            tz = {'x': MARGIN, 'y': MARGIN,
                  'width': width - MARGIN * 2, 'height': split_y - MARGIN}
            pz = {'x': 0, 'y': split_y + GAP, 'width': width, 'height': height - split_y - GAP, 'position': 'bottom'}
            avg_brightness = _brightness(tz['x'], tz['y'], tz['width'], tz['height'])
            is_dark = avg_brightness < 128
            
            return {
                'product_zone':      pz,
                'text_zone':         tz,
                'text_color':        'rgb(255,255,255)' if is_dark else 'rgb(26,26,26)',
                'background_brightness': avg_brightness,
                'is_dark_background': is_dark,
                'layout_orientation': 'vertical',
                'dominant_colors':   dominant_colors,
                'best_color':        best_color,
            }

        horiz_offset = abs(prod_cx / width  - 0.5)
        vert_offset  = abs(prod_cy / height - 0.5)

        if horiz_offset >= vert_offset:
            # ── Horizontal split (left / right) ─────────────────────────
            if prod_cx > width * 0.5:
                # Product on RIGHT → text on LEFT extreme
                split_x  = min(rx - GAP, int(width * 0.42))
                split_x  = max(split_x,  MARGIN * 2)   # floor: just enough space for margins
                tz = {'x': MARGIN, 'y': MARGIN,
                      'width': split_x - MARGIN, 'height': height - MARGIN * 2}
                pz_pos = 'right'
            else:
                # Product on LEFT → text on RIGHT extreme
                split_x  = max(rx + rw + GAP, int(width * 0.58))
                split_x  = min(split_x, width - MARGIN * 2)   # cap: leave room for margins
                tz = {'x': split_x, 'y': MARGIN,
                      'width': width - split_x - MARGIN, 'height': height - MARGIN * 2}
                pz_pos = 'left'
            orientation = 'horizontal'
        else:
            # ── Vertical split (top / bottom) ───────────────────────────
            if prod_cy > height * 0.5:
                # Product on BOTTOM → text on TOP extreme
                split_y  = min(ry - GAP, int(height * 0.47))
                split_y  = max(split_y,  MARGIN * 2)   # floor: just enough space for margins
                tz = {'x': MARGIN, 'y': MARGIN,
                      'width': width - MARGIN * 2, 'height': split_y - MARGIN}
                pz_pos = 'bottom'
            else:
                # Product on TOP → text on BOTTOM extreme
                split_y  = max(ry + rh + GAP, int(height * 0.53))
                split_y  = min(split_y, height - MARGIN * 2)   # cap: leave room for margins
                tz = {'x': MARGIN, 'y': split_y,
                      'width': width - MARGIN * 2,
                      'height': height - split_y - MARGIN}
                pz_pos = 'top'
            orientation = 'vertical'

        pz = {'x': rx, 'y': ry, 'width': rw, 'height': rh, 'position': pz_pos}
        avg_brightness = _brightness(tz['x'], tz['y'], tz['width'], tz['height'])
        is_dark = avg_brightness < 128

        logger.info(f"✅ STRICT LAYOUT → product={pz_pos}, text={'left' if pz_pos=='right' else 'right' if pz_pos=='left' else 'top' if pz_pos=='bottom' else 'bottom'}")
        logger.info(f"   Text zone : x={tz['x']} y={tz['y']} w={tz['width']} h={tz['height']}")
        logger.info(f"   Product zone: x={pz['x']} y={pz['y']} w={pz['width']} h={pz['height']}")

        return {
            'product_zone':      pz,
            'text_zone':         tz,
            'text_color':        'rgb(255,255,255)' if is_dark else 'rgb(26,26,26)',
            'background_brightness': avg_brightness,
            'is_dark_background': is_dark,
            'layout_orientation': orientation,
            'dominant_colors':   dominant_colors,
            'best_color':        best_color,
        }

    # ── 4. Fallback: product not detected → left text, right product ────
    logger.warning("⚠️  Product not clearly detected — defaulting to left-text layout")
    # Use 40% width for text panel + explicit gap so the panel never touches the product
    split_x      = int(width * 0.40)
    GAP_fallback = int(width * 0.08)  # 8 % explicit gap between panel and product zone
    tz = {'x': MARGIN, 'y': MARGIN,
          'width': split_x - MARGIN, 'height': height - MARGIN * 2}
    avg_brightness = _brightness(tz['x'], tz['y'], tz['width'], tz['height'])
    is_dark = avg_brightness < 128

    return {
        'product_zone':      {'x': split_x + GAP_fallback, 'y': 0, 'width': width - split_x - GAP_fallback, 'height': height, 'position': 'right'},
        'text_zone':         tz,
        'text_color':        'rgb(255,255,255)' if is_dark else 'rgb(26,26,26)',
        'background_brightness': avg_brightness,
        'is_dark_background': is_dark,
        'layout_orientation': 'horizontal',
        'dominant_colors':   dominant_colors,
        'best_color':        best_color,
    }


def detect_safe_zones(image_path: str, num_zones: int = 4) -> List[Dict]:
    """
    DEPRECATED: Legacy function for backward compatibility.
    Use analyze_image_layout() for intelligent 40/60 split.
    """
    logger.warning("⚠️  detect_safe_zones() is deprecated, use analyze_image_layout()")
    
    img = cv2.imread(image_path)
    if img is None:
        return []
    
    height, width = img.shape[:2]
    zones = []
    
    # Return simple fallback zones
    zone_width = width // 2
    zone_height = height // 2
    
    for i in range(4):
        x = (i % 2) * zone_width
        y = (i // 2) * zone_height
        zones.append({
            'x': x,
            'y': y,
            'width': zone_width,
            'height': zone_height,
            'contrast_score': 0.5,
            'recommended_text_color': 'white',
            'avg_intensity': 128
        })
    
    return zones[:num_zones]


def generate_html(template_path: str, output_html_path: str, data: Dict):
    """
    Renders infographic HTML with 40% product image + 60% text overlay.
    
    Args:
        template_path: Path to Jinja2 HTML template
        output_html_path: Path to save rendered HTML
        data: Dictionary containing:
            - background_image_path: path to AI-generated background image
            - product_image_path: path to product image (optional)
            - headline: main title text
            - bullets: list of dicts [{text, icon_svg_path}, ...]
            - layout: layout config from analyze_image_layout()
            - theme_color: hex color for accents
            - font_family: CSS font family
            - overlay_type: type of overlay (e.g., 'marketing_quotes')
    """
    logger.info(f"🎨 Generating HTML with 40% product + 60% text layout")
    
    # Select template: prioritize explicit template_name, then overlay_type specific, then default
    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    template_name = data.get('template_name')
    
    if template_name:
        logger.info(f"🎭 Using explicit template: {template_name}")
        template_path = os.path.join(template_dir, template_name)
    else:
        overlay_type = data.get('overlay_type', '')
        if overlay_type in ['marketing_quotes', 'marketing_quote']:
            logger.info("🎭 Using default marketing quote template")
            template_path = os.path.join(template_dir, 'marketing_quote_template.html')
        else:
            logger.info("📊 Using default infographic template")
            template_path = os.path.join(template_dir, 'infographic_template.html')
    
    # Convert background image to base64
    with open(data['background_image_path'], 'rb') as f:
        img_data = f.read()
        img_base64 = base64.b64encode(img_data).decode('utf-8')
        ext = Path(data['background_image_path']).suffix.lower()
        mime_type = 'image/png' if ext == '.png' else 'image/jpeg'
        data['background_image_data'] = f"data:{mime_type};base64,{img_base64}"
    
    # Convert product image to base64 if provided
    if 'product_image_path' in data and data['product_image_path']:
        if os.path.exists(data['product_image_path']):
            with open(data['product_image_path'], 'rb') as f:
                prod_data = f.read()
                prod_base64 = base64.b64encode(prod_data).decode('utf-8')
                ext = Path(data['product_image_path']).suffix.lower()
                mime_type = 'image/png' if ext == '.png' else 'image/jpeg'
                data['product_image_data'] = f"data:{mime_type};base64,{prod_base64}"
        else:
            data['product_image_data'] = None
    else:
        data['product_image_data'] = None
    
    # Load and encode SVG icons
    for bullet in data.get('bullets', []):
        if 'icon_svg_path' in bullet and bullet['icon_svg_path']:
            icon_path = bullet['icon_svg_path']
            if os.path.exists(icon_path):
                with open(icon_path, 'r', encoding='utf-8') as f:
                    bullet['icon_svg_content'] = f.read()
            else:
                bullet['icon_svg_content'] = None
    
    # Setup Jinja2 environment
    template_dir = os.path.dirname(template_path) or '.'
    template_name = os.path.basename(template_path)
    
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template(template_name)
    
    # Render HTML
    html_content = template.render(data)
    
    # Save to file
    with open(output_html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    logger.info(f"✅ HTML saved to: {output_html_path}")


async def render_html_to_png(html_path: str, output_png_path: str, viewport: Tuple[int, int] = (2000, 2000)):
    """
    Render HTML to high-resolution PNG using Playwright headless browser.
    
    Args:
        html_path: Absolute path to HTML file
        output_png_path: Path to save PNG output
        viewport: Tuple of (width, height) for viewport size
    """
    logger.info(f"🎬 Rendering HTML to PNG using Playwright")
    logger.info(f"   Viewport: {viewport[0]}x{viewport[1]}")
    
    html_path_abs = os.path.abspath(html_path)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': viewport[0], 'height': viewport[1]})
        
        # Load HTML file
        await page.goto(f'file://{html_path_abs}')
        
        # Wait for any web fonts to load
        await page.wait_for_timeout(1000)  # 1 second for fonts/rendering
        
        # Take screenshot
        await page.screenshot(path=output_png_path, full_page=True)
        await browser.close()
    
    logger.info(f"✅ PNG saved to: {output_png_path}")


def generate_infographic(
    image_path: str, 
    product_data: Dict, 
    output_html: str, 
    output_png: str,
    viewport: Tuple[int, int] = (2000, 2000),
    product_image_path: str = None
) -> str:
    """
    Main orchestration: 40% product image + 60% text overlay on AI-generated background.
    
    Args:
        image_path: Path to AI-generated background image
        product_data: Dictionary with headline, bullets, theme, etc.
        output_html: Path to save intermediate HTML
        output_png: Path to save final PNG
        viewport: Viewport size for rendering
        product_image_path: Path to product image (optional, defaults to background)
    
    Returns:
        Path to generated PNG file
    """
    logger.info("="*70)
    logger.info("🚀 40% PRODUCT IMAGE + 60% TEXT OVERLAY GENERATION")
    logger.info("="*70)
    
    # Step 1: Analyze layout - detects product in IMAGE coordinates (e.g. 1024x1024)
    layout = analyze_image_layout(image_path, product_image_path)
    
    # Step 2: CRITICAL - Scale coordinates from image space to canvas space (2000x2000)
    # The HTML canvas is ALWAYS 2000x2000 CSS pixels. Gemini outputs 1024x1024.
    # Without scaling: text at CSS x=734 maps to image x=376, but product goes to image x=694
    # With scaling: coordinates are correctly mapped to the rendered canvas
    if layout and 'text_zone' in layout:
        img_data = cv2.imread(image_path)
        if img_data is not None:
            img_h, img_w = img_data.shape[:2]
            canvas_w, canvas_h = 2000, 2000  # Must match CSS canvas dimensions
            scale_x = canvas_w / img_w
            scale_y = canvas_h / img_h
            
            # Scale text zone
            tz = layout['text_zone']
            orig_x, orig_y, orig_w, orig_h = tz['x'], tz['y'], tz['width'], tz['height']
            tz['x'] = int(tz['x'] * scale_x)
            tz['y'] = int(tz['y'] * scale_y)
            tz['width'] = int(tz['width'] * scale_x)
            tz['height'] = int(tz['height'] * scale_y)
            
            # Scale product zone too (for debug/reference)
            if 'product_zone' in layout:
                pz = layout['product_zone']
                pz['x'] = int(pz['x'] * scale_x)
                pz['y'] = int(pz['y'] * scale_y)
                pz['width'] = int(pz['width'] * scale_x)
                pz['height'] = int(pz['height'] * scale_y)
            
            logger.info(f"📐 Coordinate scaling: image {img_w}x{img_h} → canvas {canvas_w}x{canvas_h} (scale {scale_x:.2f}x{scale_y:.2f})")
            logger.info(f"   Text zone: ({orig_x},{orig_y}) {orig_w}x{orig_h} → ({tz['x']},{tz['y']}) {tz['width']}x{tz['height']} CSS px")
    
    product_data.update(layout)  # Flatten layout into product_data (text_color, etc.)
    product_data['layout'] = layout # Keep as nested for backward compatibility
    product_data['background_image_path'] = image_path
    product_data['product_image_path'] = product_image_path or image_path
    
    # Step 3: Generate HTML with correctly-scaled layout
    # Template selection is handled inside generate_html based on product_data
    generate_html(None, output_html, product_data)
    
    # Step 4: Render to PNG (viewport must match canvas size = 2000x2000)
    asyncio.run(render_html_to_png(output_html, output_png, viewport))
    
    logger.info("="*70)
    logger.info(f"✅ INFOGRAPHIC COMPLETE: {output_png}")
    logger.info("="*70)
    
    return output_png


# Example usage and testing
if __name__ == "__main__":
    # Example product data structure
    example_product_data = {
        'headline': "Key Benefits",
        'bullets': [
            {'text': 'Resurfaces & controls sebum in oily, acne-prone skin.', 'icon_svg_path': 'backend/assets/icons/sebum.svg'},
            {'text': 'Glycolic Acid enhances texture and cell turnover.', 'icon_svg_path': 'backend/assets/icons/glycolic.svg'},
            {'text': 'Salicylic Acid, an FDA-approved acne treatment, exfoliates and reduces sebum.', 'icon_svg_path': 'backend/assets/icons/salicylic.svg'},
            {'text': 'Apple Amino Acids-derived surfactant minimizes enlarged pores.', 'icon_svg_path': 'backend/assets/icons/apple.svg'},
            {'text': 'Sulphate-free, gentle, & safe for oily, acne-prone skin.', 'icon_svg_path': 'backend/assets/icons/sulphate.svg'},
        ],
        'theme_color': '#e98ea1',
        'font_family': "'Montserrat', sans-serif"
    }
    
    # Test with a sample image
    generate_infographic(
        image_path="ai_generated_background.png",
        product_data=example_product_data,
        output_html="output_infographic.html",
        output_png="final_infographic.png",
        viewport=(2000, 2000)
    )
