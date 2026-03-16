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


def extract_dominant_colors(image_path: str, n_colors: int = 5, safe_zone: Dict = None) -> List[str]:
    """
    Extract the most vibrant/saturated dominant colors from a product image.
    Uses K-means clustering, then ranks by saturation to find product accent colors.
    Now considers safe zones for text placement and validates contrast.
    Skips near-white, near-black, and near-gray.

    Args:
        image_path: Path to the image
        n_colors: Number of colors to extract
        safe_zone: Optional dict with 'x', 'y', 'width', 'height' for text zone

    Returns:
        List of hex color strings, most vibrant first, validated for contrast.
    """
    img = cv2.imread(image_path)
    if img is None:
        logger.warning(f"Could not load image: {image_path}")
        return ['#e84393']

    # If safe zone provided, sample colors from text zone only
    if safe_zone:
        x, y, w, h = safe_zone['x'], safe_zone['y'], safe_zone['width'], safe_zone['height']
        # Ensure bounds are within image
        x, y = max(0, x), max(0, y)
        w = min(w, img.shape[1] - x)
        h = min(h, img.shape[0] - y)
        if w > 0 and h > 0:
            img = img[y:y+h, x:x+w]
            logger.info(f"🎨 Sampling colors from safe zone: {x},{y} {w}x{h}")
        else:
            logger.warning("Invalid safe zone dimensions, using full image")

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
    except Exception as e:
        logger.warning(f"K-means failed: {e}, using fallback color")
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

    def calculate_contrast_ratio(color1, color2):
        """Calculate WCAG contrast ratio between two hex colors"""
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        def relative_luminance(r, g, b):
            def adjust(c):
                c = c / 255.0
                return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
            return 0.2126 * adjust(r) + 0.7152 * adjust(g) + 0.0722 * adjust(b)

        r1, g1, b1 = hex_to_rgb(color1)
        r2, g2, b2 = hex_to_rgb(color2)
        lum1 = relative_luminance(r1, g1, b1)
        lum2 = relative_luminance(r2, g2, b2)
        brighter = max(lum1, lum2)
        darker = min(lum1, lum2)
        return (brighter + 0.05) / (darker + 0.05)

    scored = []
    for r, g, b in sorted_centers:
        r, g, b = int(r), int(g), int(b)
        hex_color = f'#{r:02x}{g:02x}{b:02x}'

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

        # Check contrast against white and black
        contrast_white = calculate_contrast_ratio(hex_color, '#ffffff')
        contrast_black = calculate_contrast_ratio(hex_color, '#000000')

        # Only accept colors with good contrast (WCAG AA standard: 4.5:1)
        if contrast_white >= 4.5 or contrast_black >= 4.5:
            v = vibrancy(r, g, b)
            scored.append((v, hex_color))
            logger.info(f"✅ Accepted color {hex_color} (contrast W:{contrast_white:.1f}, B:{contrast_black:.1f})")
        else:
            logger.info(f"❌ Rejected color {hex_color} (low contrast W:{contrast_white:.1f}, B:{contrast_black:.1f})")

    scored.sort(reverse=True)

    if scored:
        result = [c for _, c in scored]
        logger.info(f"🎨 Extracted {len(result)} valid colors: {result}")
        return result

    # Fallback: most dominant color even if neutral
    r, g, b = sorted_centers[0]
    fallback = f'#{int(r):02x}{int(g):02x}{int(b):02x}'
    logger.warning(f"⚠️ No vibrant colors found, using fallback: {fallback}")
    return [fallback]


def analyze_image_layout(background_image_path: str, product_image_path: str = None) -> Dict:
    """
    Detect where the product is and return STRICTLY non-overlapping layout zones.
    Enhanced with overlap prevention and zone scoring for better text placement.

    Split rules (enforced hard boundaries):
      • Product in RIGHT half  → text fills LEFT  extreme (0 … ~46 % width)
      • Product in LEFT  half  → text fills RIGHT extreme (~54 % … 100 %)
      • Product in BOTTOM half → text fills TOP   extreme (0 … ~46 % height)
      • Product in TOP   half  → text fills BOTTOM extreme (~54 % … 100 %)

    A mandatory GAP separates the product bbox from the text zone on every side.
    Also returns `dominant_colors` extracted from the image.
    """
    logger.info("🧠 Analyzing image layout — strict non-overlap split with enhanced safety")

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

    # ── 3. Build strictly non-overlapping zones with overlap prevention ─────────────────────────
    def score_zone(zone, image_gray):
        """Score a zone based on size and visual emptiness/cleanliness"""
        x, y, w, h = zone['x'], zone['y'], zone['width'], zone['height']
        
        # Size score (larger zones are better, up to a point)
        area = w * h
        max_area = width * height * 0.4  # 40% of image is ideal
        size_score = min(area / max_area, 1.0)  # Cap at 1.0
        
        # Emptiness score (lower std dev = more uniform/empty)
        if w > 0 and h > 0:
            roi = image_gray[y:y+h, x:x+w]
            if roi.size > 0:
                std_dev = np.std(roi)
                # Lower std dev is better (more uniform)
                emptiness_score = max(0, 1.0 - (std_dev / 50.0))  # Normalize, lower std is better
            else:
                emptiness_score = 0
        else:
            emptiness_score = 0
            
        total_score = (size_score * 0.6) + (emptiness_score * 0.4)
        logger.info(f"   Zone score: size={size_score:.2f}, empty={emptiness_score:.2f}, total={total_score:.2f}")
        return total_score

    def check_overlap(zone1, zone2):
        """Check if two zones overlap"""
        return not (zone1['x'] + zone1['width'] <= zone2['x'] or
                   zone2['x'] + zone2['width'] <= zone1['x'] or
                   zone1['y'] + zone1['height'] <= zone2['y'] or
                   zone2['y'] + zone2['height'] <= zone1['y'])

    def adjust_zone_for_no_overlap(text_zone, product_bbox):
        """Adjust text zone to ensure no overlap with product"""
        if not product_bbox:
            return text_zone

        px, py, pw, ph = product_bbox
        tx, ty, tw, th = text_zone['x'], text_zone['y'], text_zone['width'], text_zone['height']

        # Check for overlap and adjust
        if check_overlap(text_zone, {'x': px, 'y': py, 'width': pw, 'height': ph}):
            logger.warning("⚠️ Text zone overlaps product, adjusting...")

            # Try to move text zone away from product
            if tx < px:  # text on left, product on right
                new_tx = max(MARGIN, px - GAP - tw)
                if new_tx + tw <= px - GAP:
                    text_zone['x'] = new_tx
                    logger.info(f"   Adjusted text zone x to {new_tx}")
            elif tx > px:  # text on right, product on left
                new_tx = min(width - MARGIN - tw, px + pw + GAP)
                if new_tx >= px + pw + GAP:
                    text_zone['x'] = new_tx
                    logger.info(f"   Adjusted text zone x to {new_tx}")

        return text_zone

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
            tz = adjust_zone_for_no_overlap(tz, raw_bbox)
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
                tz = adjust_zone_for_no_overlap(tz, raw_bbox)
                pz_pos = 'right'
            else:
                # Product on LEFT → text on RIGHT extreme
                split_x  = max(rx + rw + GAP, int(width * 0.58))
                split_x  = min(split_x, width - MARGIN * 2)   # cap: leave room for margins
                tz = {'x': split_x, 'y': MARGIN,
                      'width': width - split_x - MARGIN, 'height': height - MARGIN * 2}
                tz = adjust_zone_for_no_overlap(tz, raw_bbox)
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
                tz = adjust_zone_for_no_overlap(tz, raw_bbox)
                pz_pos = 'bottom'
            else:
                # Product on TOP → text on BOTTOM extreme
                split_y  = max(ry + rh + GAP, int(height * 0.53))
                split_y  = min(split_y, height - MARGIN * 2)   # cap: leave room for margins
                tz = {'x': MARGIN, 'y': split_y,
                      'width': width - MARGIN * 2,
                      'height': height - split_y - MARGIN}
                tz = adjust_zone_for_no_overlap(tz, raw_bbox)
                pz_pos = 'top'
            orientation = 'vertical'

        pz = {'x': rx, 'y': ry, 'width': rw, 'height': rh, 'position': pz_pos}
        avg_brightness = _brightness(tz['x'], tz['y'], tz['width'], tz['height'])
        # Lower threshold (110 instead of 128) to favor white text on medium backgrounds
        is_dark = avg_brightness < 110

        # Score the text zone
        zone_score = score_zone(tz, gray)

        logger.info(f"✅ STRICT LAYOUT → product={pz_pos}, text={'left' if pz_pos=='right' else 'right' if pz_pos=='left' else 'top' if pz_pos=='bottom' else 'bottom'}")
        logger.info(f"   Text zone : x={tz['x']} y={tz['y']} w={tz['width']} h={tz['height']}")
        logger.info(f"   Product zone: x={pz['x']} y={pz['y']} w={pz['width']} h={pz['height']}")
        logger.info(f"   Brightness: {avg_brightness:.1f} → {'DARK (White Text)' if is_dark else 'LIGHT (Dark Text)'}")
        logger.info(f"   Zone score: {zone_score:.2f}")

        return {
            'product_zone':      pz,
            'text_zone':         tz,
            'text_color':        'rgb(255,255,255)' if is_dark else 'rgb(20,20,20)',
            'background_brightness': avg_brightness,
            'is_dark_background': is_dark,
            'layout_orientation': orientation,
            'dominant_colors':   dominant_colors,
            'best_color':        best_color,
            'zone_score':        zone_score,
        }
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
    Main orchestration: uses AI-verified position for text overlay on generated background.
    
    Args:
        image_path: Path to AI-generated background image
        product_data: Dictionary with headline, bullets, theme, position, etc.
        output_html: Path to save intermediate HTML
        output_png: Path to save final PNG
        viewport: Viewport size for rendering
        product_image_path: Path to product image (optional, defaults to background)
    
    Returns:
        Path to generated PNG file
    """
    logger.info("="*70)
    logger.info(f"🚀 HTML OVERLAY GENERATION (AI Position: {product_data.get('position', 'right').upper()})")
    logger.info("="*70)
    
    product_data['background_image_path'] = image_path
    product_data['product_image_path'] = product_image_path or image_path
    
    # The template relies on product_data['position'] directly via CSS classes
    # e.g., `<body class=\"layout-{{ position }}\">`
    logger.info(f"📐 Using CSS Flexbox/Grid for layout instead of OpenCV math.")
    
    # Step 1: Generate HTML
    generate_html(None, output_html, product_data)
    
    # Step 2: Render to PNG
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
