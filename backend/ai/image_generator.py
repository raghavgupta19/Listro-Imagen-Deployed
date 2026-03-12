"""
Image Generator for Listro Imagen
---------------------------------
Handles:
1. Passing prompts + reference images to Gemini
2. Applying advanced overlays via overlay engine (PIL-based or HTML/Playwright)
3. Returning final Base64 JPEG
"""

import io
import base64
import logging
import numpy as np
import cv2
from typing import List
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageStat

from ai.model_client import get_gemini_client
from ai.prompt_builder import build_prompt
from utils.overlay_renderer import apply_infographic_overlay
from utils.gcs_manager import upload_image_from_pil
from utils.bigquery_logger import insert_imagen_data

logger = logging.getLogger(__name__)

# Import HTML overlay wrapper
try:
    from html_overlay_wrapper import apply_html_overlay, convert_overlay_data_to_html_format
    HTML_OVERLAY_AVAILABLE = True
    logger.info("✅ HTML OVERLAY MODULE SUCCESSFULLY IMPORTED - Playwright rendering ENABLED")
except ImportError as e:
    HTML_OVERLAY_AVAILABLE = False
    logger.warning(f"❌ HTML overlay wrapper not available - falling back to PIL overlays. Error: {e}")

# Import config for feature flag
try:
    from config import USE_HTML_OVERLAY
    logger.info(f"✅ CONFIG LOADED - USE_HTML_OVERLAY={USE_HTML_OVERLAY}")
except ImportError:
    USE_HTML_OVERLAY = False
    logger.warning("❌ Config not loaded - defaulting USE_HTML_OVERLAY=False")


# ------------------------------
# MINI IMAGE DETECTION AND REMOVAL
# ------------------------------
def remove_mini_product_images(img: Image.Image, corner_threshold=0.30) -> Image.Image:
    """
    Detect and remove small floating product images (like thumbnails in corners).
    Uses edge detection and contour analysis to find suspicious rectangular regions.
    
    Args:
        img: PIL Image to process
        corner_threshold: Portion of image dimensions considered as "corner" area (0.30 = 30%)
    
    Returns:
        PIL Image with mini images removed (inpainted with surrounding background)
    """
    logger.info("🔍 Scanning for mini floating product images...")
    
    # Convert to numpy array and OpenCV format
    img_np = np.array(img)
    img_cv = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    
    h, w = gray.shape
    corner_size_w = int(w * corner_threshold)
    corner_size_h = int(h * corner_threshold)
    
    # Define corner AND edge regions to scan (more comprehensive)
    scan_regions = [
        ("top-left corner", (0, 0, corner_size_w, corner_size_h)),
        ("top-right corner", (w - corner_size_w, 0, w, corner_size_h)),
        ("bottom-left corner", (0, h - corner_size_h, corner_size_w, h)),
        ("bottom-right corner", (w - corner_size_w, h - corner_size_h, w, h)),
        ("top-left edge", (0, 0, int(w * 0.15), int(h * 0.20))),
        ("top-right edge", (int(w * 0.85), 0, w, int(h * 0.20)))
    ]
    
    mask = np.zeros(gray.shape, dtype=np.uint8)
    found_mini_images = 0
    
    for region_name, (x1, y1, x2, y2) in scan_regions:
        # Extract region
        region_roi = gray[y1:y2, x1:x2]
        region_w = x2 - x1
        region_h = y2 - y1
        
        if region_w <= 0 or region_h <= 0:
            continue
        
        # Apply edge detection with more sensitive thresholds
        edges = cv2.Canny(region_roi, 30, 100)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            region_area = region_w * region_h
            
            # Check if contour is suspiciously product-like:
            # - Medium size (3-45% of scan region area) - increased upper bound
            # - Rectangular-ish shape
            if region_area * 0.03 < area < region_area * 0.45:
                x, y, rw, rh = cv2.boundingRect(contour)
                aspect_ratio = rw / rh if rh > 0 else 0
                
                # Rectangular or square shapes (aspect ratio between 0.4 and 2.5)
                # More lenient range to catch various product shapes
                if 0.4 <= aspect_ratio <= 2.5:
                    # Convert coordinates back to full image space
                    abs_x = x1 + x
                    abs_y = y1 + y
                    
                    # Additional check: is it distinct from background?
                    roi = gray[abs_y:abs_y+rh, abs_x:abs_x+rw]
                    if roi.size > 0:
                        roi_std = np.std(roi)
                        
                        # If it has texture/detail (not just plain background)
                        if roi_std > 15:  # Has some detail/texture
                            # Mark this region in mask for inpainting
                            mask[abs_y:abs_y+rh, abs_x:abs_x+rw] = 255
                            found_mini_images += 1
                            logger.warning(f"⚠️  Detected suspicious mini image in {region_name}: {rw}x{rh}px at ({abs_x}, {abs_y}), std={roi_std:.1f}")
    
    if found_mini_images > 0:
        logger.info(f"🔨 Removing {found_mini_images} mini floating product image(s)...")
        
        # Inpaint the detected regions with surrounding background
        # Use larger radius for better blending
        result = cv2.inpaint(img_cv, mask, 10, cv2.INPAINT_TELEA)
        
        # Convert back to PIL
        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        return Image.fromarray(result_rgb)
    else:
        logger.info("✅ No mini floating images detected - image is clean")
        return img


# ------------------------------
# JPEG BYTE CONSTRAINTS
# ------------------------------
MIN_JPEG_BYTES = 101 * 1024
MAX_JPEG_BYTES = 199 * 1024


# ------------------------------
# FONT HELPERS
# ------------------------------
def load_font(size, bold=False, font_type="Montserrat"):
    """
    Load font with specified type and size.
    Supports: Montserrat, Arial, Times New Roman, Helvetica
    """
    font_paths = {
        "Montserrat": [
            "Montserrat-Bold.ttf" if bold else "Montserrat-Regular.ttf",
        ],
        "Arial": [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
        "Times New Roman": [
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ],
        "Helvetica": [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    }
    
    # Try custom font type first
    paths = font_paths.get(font_type, []) + [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except:
            continue
    return ImageFont.load_default()


def parse_color(color_str):
    """
    Parse color string to RGB tuple.
    Supports: 'white', 'black', 'red', 'blue', 'yellow', 'green', or hex like '#FFFFFF'
    """
    color_map = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'red': (255, 0, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'green': (0, 255, 0),
        'orange': (255, 165, 0),
        'purple': (128, 0, 128),
        'pink': (255, 192, 203),
        'gray': (128, 128, 128),
        'grey': (128, 128, 128),
    }
    
    if not color_str:
        return (255, 255, 255)  # Default white
    
    color_str = color_str.lower().strip()
    
    # Check color map
    if color_str in color_map:
        return color_map[color_str]
    
    # Try hex color
    if color_str.startswith('#'):
        try:
            hex_str = color_str.lstrip('#')
            return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
        except:
            pass
    
    return (255, 255, 255)  # Default white


# ------------------------------
# JPEG Encoder – Ultra High Quality
# ------------------------------
def encode_jpeg(img: Image.Image, target_dimensions=None):
    """Encode image to JPEG with ultra-high quality settings.
    
    NO RESIZING - Keep Gemini's original output dimensions to prevent blur.
    
    Args:
        img: PIL Image to encode
        target_dimensions: IGNORED - kept for compatibility
        
    Returns:
        Base64 encoded JPEG string
    """
    if img.mode != "RGB":
        img = img.convert("RGB")
    
    # NO RESIZING - Keep original dimensions from Gemini to prevent blur
    logger.info(f"📐 Encoding image at native resolution: {img.size}")
    
    # Ultra-high quality JPEG encoding
    # quality=100: Maximum quality for production images
    # optimize=True: Optimize encoding without quality loss
    # subsampling=0: 4:4:4 chroma subsampling (no color downsampling)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=100, optimize=True, subsampling=0)
    data = buf.getvalue()
    
    size_kb = len(data) / 1024
    logger.info(f"📦 Ultra-HQ JPEG encoded: {size_kb:.1f} KB (quality=100, subsampling=0, dimensions={img.size})")

    return base64.b64encode(data).decode("utf-8")


# ------------------------------
# TEXT OVERLAY (Use Cases / Ingredients / Comparison)
# ------------------------------
def overlay_text_block(base_img: Image.Image, heading: str, bullet_points: List[str], font_type="Montserrat", font_color="white"):
    """
    Creates a frosted glass text block on the right side.
    Used for infographic types 1, 2, 3, 5.
    Auto-adjusts font size based on content length.
    """

    img = base_img.copy().convert("RGBA")
    W, H = img.size

    # Box area (right side)
    margin = int(W * 0.05)
    box_width = int(W * 0.35)
    box_x0 = W - box_width - margin
    box_y0 = int(H * 0.20)
    box_y1 = int(H * 0.80)

    # NO BLUR - Keep image sharp and clean
    # region = img.crop((box_x0, box_y0, W - margin, box_y1))
    # region = region.filter(ImageFilter.GaussianBlur(15))
    # img.paste(region, (box_x0, box_y0))

    # Apply semi-transparent overlay without blur
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle(
        (box_x0, box_y0, W - margin, box_y1),
        radius=25,
        fill=(0, 0, 0, 150)
    )
    img = Image.alpha_composite(img, overlay)

    # Parse font color
    text_color = parse_color(font_color)

    # Calculate total content to determine optimal font size
    total_bullet_chars = sum(len(bp) for bp in bullet_points)
    num_bullets = len(bullet_points)
    
    # Auto-adjust font sizes based on content (15% increase)
    if total_bullet_chars > 300 or num_bullets > 6:
        heading_size_ratio = 0.0368  # 0.032 * 1.15
        text_size_ratio = 0.023      # 0.020 * 1.15
        spacing = 8
    elif total_bullet_chars > 200 or num_bullets > 4:
        heading_size_ratio = 0.0437  # 0.038 * 1.15
        text_size_ratio = 0.0276     # 0.024 * 1.15
        spacing = 10
    else:
        heading_size_ratio = 0.05175 # 0.045 * 1.15
        text_size_ratio = 0.0322     # 0.028 * 1.15
        spacing = 12

    # Draw text
    draw = ImageDraw.Draw(img)
    heading_font = load_font(int(H * heading_size_ratio), bold=True, font_type=font_type)
    text_font = load_font(int(H * text_size_ratio), font_type=font_type)

    x = box_x0 + 40
    y = box_y0 + 40
    max_text_width = box_width - 80  # Account for padding

    # Heading - word wrap if needed
    heading_lines = []
    words = heading.split()
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        if draw.textlength(test_line, font=heading_font) < max_text_width:
            current_line.append(word)
        else:
            if current_line:
                heading_lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        heading_lines.append(" ".join(current_line))
    
    for line in heading_lines:
        draw.text((x, y), line, fill=text_color, font=heading_font)
        y += heading_font.size + 5
    
    y += 15  # Space after heading

    # Bullet points with word wrapping
    available_height = box_y1 - y - 40
    
    for bp in bullet_points:
        # Word wrap bullet points
        bp_lines = []
        words = bp.split()
        current_line = []
        
        for word in words:
            test_line = " ".join(current_line + [word])
            bullet_prefix = "• " if not current_line else "  "
            if draw.textlength(bullet_prefix + test_line, font=text_font) < max_text_width:
                current_line.append(word)
            else:
                if current_line:
                    bp_lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            bp_lines.append(" ".join(current_line))
        
        # Draw bullet lines
        for i, line in enumerate(bp_lines):
            if y + text_font.size > box_y1 - 20:  # Stop if out of space
                break
            prefix = "• " if i == 0 else "  "
            draw.text((x, y), prefix + line, fill=text_color, font=text_font)
            y += text_font.size + spacing
        
        if y + text_font.size > box_y1 - 20:
            break

    return img.convert("RGB")


# ------------------------------
# QUOTE OVERLAY (Marketing Quotes)
# ------------------------------
def overlay_quote(base_img: Image.Image, quote: str, font_type="Montserrat", font_color="white"):
    img = base_img.copy().convert("RGBA")
    W, H = img.size

    draw = ImageDraw.Draw(img)
    
    # Parse font color
    text_color = parse_color(font_color)
    
    # INCREASED font sizes - Bold, impactful style like "PLAY LOUD. PLAY BOLD."
    # Auto-adjust font size based on quote length (15% increase applied)
    quote_length = len(quote)
    if quote_length > 150:
        font_size_ratio = 0.07475  # 0.065 * 1.15
    elif quote_length > 100:
        font_size_ratio = 0.092    # 0.080 * 1.15
    elif quote_length > 60:
        font_size_ratio = 0.10925  # 0.095 * 1.15
    else:
        font_size_ratio = 0.1265   # 0.110 * 1.15
    
    # Use BOLD font for impactful look
    font = load_font(int(H * font_size_ratio), bold=True, font_type=font_type)

    # center area - word wrap
    lines = []
    words = quote.split()
    curr = []
    max_width = int(W * 0.45)

    for w in words:
        test = " ".join(curr + [w])
        if draw.textlength(test, font) < max_width:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))

    # Center vertically
    line_spacing = int(font.size * 0.3)  # Slightly increased spacing for better readability
    total_height = len(lines) * font.size + (len(lines) - 1) * line_spacing
    y = (H - total_height) // 2

    # Draw each line
    for line in lines:
        x = W - int(W * 0.40)
        draw.text((x, y), line, fill=text_color, font=font)
        y += font.size + line_spacing

    return img.convert("RGB")


# ------------------------------
# MAIN GENERATOR
# ------------------------------
def generate_infographic(
    infographic_type: int,
    image_specs: dict,
    attributes: dict,
    theme: str,
    background_effect: str,
    action: str,
    font_type: str,
    inspirational_tags: list,
    input_images: List[bytes],
    inspirational_images: List[bytes],
    overlay_text: str = "",        # use cases / usp / stats / quote
    overlay_type: str = None,      # NEW: overlay type for overlay engine
    overlay_data: dict = None,     # NEW: structured overlay data
    prompt: str = "",              # NEW: optional custom prompt from frontend
):
    """
    Generates any of the 5 infographics.
    Now integrates the advanced overlay engine.
    """

    gemini = get_gemini_client()

    # ── ROTATION & POSITIONING LOGIC ──
    # Select variation based on timestamp to ensure rotation
    import time
    timestamp_ms = int(time.time() * 1000)
    variation_id = (timestamp_ms % 5) # 0-4
    
    # Selection of template and positioning based on infographic type
    selected_template = ""
    suggested_position = "right" # Default fallback
    
    if overlay_type in ['marketing_quotes', 'marketing_quote']:
        # V1: Center text (needs product TOP or BOTTOM) -> Use BOTTOM
        # V2: Left text panel -> Needs product RIGHT
        # V3: Top header/text -> Needs product BOTTOM
        # V4: Left text (editorial) -> Needs product RIGHT
        # V5: Diagonal/Left -> Needs product RIGHT
        templates = ['quote_v1.html', 'quote_v2.html', 'quote_v3.html', 'quote_v4.html', 'quote_v5.html']
        positions = ['bottom', 'right', 'bottom', 'right', 'right']
        selected_template = templates[variation_id]
        suggested_position = positions[variation_id]
        logger.info(f"🎭 Rotation: Quote Variation {variation_id+1} -> {selected_template} (Pos: {suggested_position})")
    elif overlay_type in ['use_cases', 'use_case']:
        # V1: Bottom product (bubbles above) -> Needs BOTTOM
        # V2: Right checklist -> Needs LEFT (Wait, template might be Left-aligned checklist)
        # Let's check template use_case_v2 - typically checklist is Left
        # use_case_v1: usually centered/bubble
        # use_case_v2: checklist (Left) -> Needs product RIGHT
        # use_case_v3: grid -> flexible but often Top-heavy -> Needs product BOTTOM
        # use_case_v4: numbered (Left) -> Needs product RIGHT
        # use_case_v5: split (Left panel) -> Needs product RIGHT
        templates = ['use_case_v1.html', 'use_case_v2.html', 'use_case_v3.html', 'use_case_v4.html', 'use_case_v5.html']
        positions = ['bottom', 'right', 'bottom', 'right', 'right']
        selected_template = templates[variation_id]
        suggested_position = positions[variation_id]
        logger.info(f"📊 Rotation: Use Case Variation {variation_id+1} -> {selected_template} (Pos: {suggested_position})")
    else:
        # For other types, use standard default positioning
        suggested_position = "right"

    # Build prompt - ALWAYS use prompt_builder for detailed rules enforcement
    # Frontend's custom prompt is too simple and bypasses critical rules
    if prompt and len(prompt) > 1000:
        # Only use custom prompt if it's detailed (> 1000 chars)
        logger.info(f"📝 Using custom detailed prompt from frontend (length: {len(prompt)} chars)")
        final_prompt = prompt
    else:
        if prompt:
            logger.warning(f"⚠️  Frontend sent simple prompt ({len(prompt)} chars) - IGNORING to enforce detailed rules")
        logger.info(f"🔧 Building prompt from parameters using prompt_builder for FULL RULE ENFORCEMENT")
        final_prompt = build_prompt(
            infographic_type=infographic_type,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            font_type=font_type,
            inspirational_tags=inspirational_tags,
            position=suggested_position  # Pass the dynamic position
        )

    logger.info(f"🧠 Generating infographic type {infographic_type}")
    logger.info(f"💬 Final prompt length: {len(final_prompt)} characters")
    logger.info("="*80)
    logger.info("FULL PROMPT BEING SENT TO GEMINI:")
    logger.info("="*80)
    logger.info(final_prompt)
    logger.info("="*80)

    # Build content parts
    content = [final_prompt]

    # Add product input images
    num_input_images = min(len(input_images), 2)
    for i, raw in enumerate(input_images[:2]):
        img = Image.open(io.BytesIO(raw))
        logger.info(f"🖼️  Added input image {i+1}: {img.size} {img.mode}")
        content.append(img)

    # Add inspirational images
    num_inspiration_images = min(len(inspirational_images), 2)
    for i, raw in enumerate(inspirational_images[:2]):
        img = Image.open(io.BytesIO(raw))
        logger.info(f"✨ Added inspiration image {i+1}: {img.size} {img.mode}")
        content.append(img)
    
    logger.info(f"🎬 Calling Gemini with {len(content)} content parts ({num_input_images} input images, {num_inspiration_images} inspiration images)")

    # Generation config to reinforce quality and constraints
    generation_config = {
        "temperature": 0.7,  # Lower temperature for more predictable outputs
        "max_output_tokens": 8192,
        "top_p": 0.9,  # Nucleus sampling for better quality control
    }
    
    # Add EXTRA reinforcement prompt to prevent text generation AND floating images AND human elements
    aggressive_enforcement = """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨🚨🚨 ABSOLUTE FINAL ENFORCEMENT - READ THIS BEFORE GENERATING 🚨🚨🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

THIS IMAGE WILL BE 100% REJECTED IF IT CONTAINS:

❌ FLOATING PRODUCT IMAGES - Examples of FORBIDDEN content:
   • Small watch image in corner (like a product thumbnail)
   • Inset product photo overlaid on main image
   • Multiple product views (side by side, collage style)
   • Product "icon" or "feature image" floating anywhere
   • ANY separate product image that isn't the main hero product
   
❌ ADDITIONAL ITEMS IN BACKGROUND - Examples of FORBIDDEN content:
   • Props, ingredients, or decorative elements (leaves, flowers, stones)
   • Other products, bottles, containers, or manufactured items
   • Accessories, tools, devices, or companion items
   • Any objects other than the main product
   • Background should be COMPLETELY CLEAN and EMPTY
   
❌ HUMAN BODY PARTS - If gender is NOT selected:
   • Hand wearing watch → ABSOLUTELY FORBIDDEN
   • Arm with watch on wrist → ABSOLUTELY FORBIDDEN
   • Fingers touching or holding product → ABSOLUTELY FORBIDDEN
   • Any human skin, body parts, or anatomy → ABSOLUTELY FORBIDDEN
   • Person modeling the product → ABSOLUTELY FORBIDDEN

❌ TEXT ELEMENTS:
   • "Infused with...", "Contains...", "Made with..." → FORBIDDEN
   • ANY words, letters, numbers anywhere → FORBIDDEN

✅ WHAT TO GENERATE INSTEAD:
   • Complete, clean background scene across entire image
   • ONE product naturally positioned with ample clean space (2.5x product area)
   • NO small thumbnail images of the product
   • NO additional items, props, or objects in background
   • NO hands, arms, or human body parts visible (if gender not selected)
   • Clean, minimal, professional product photography
   • Background is completely empty except for the main product

🚨 CRITICAL: If you're thinking about adding:
- A small product image in the corner → STOP! This is FORBIDDEN
- Props or decorative elements → STOP! Background must be CLEAN and EMPTY
- A hand wearing/holding the watch → STOP! This is FORBIDDEN (if gender not selected)

These are STRICTLY FORBIDDEN and will result in 100% rejection.

NOW GENERATE A CLEAN PRODUCT PHOTOGRAPH WITH EMPTY BACKGROUND FOLLOWING THESE RULES.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    # Prepend aggressive enforcement to first prompt element
    if isinstance(content[0], str):
        content[0] = content[0] + aggressive_enforcement
    
    logger.info("🚨 Added AGGRESSIVE enforcement reminder to prompt (floating images + human elements)")

    # Call Gemini with generation config
    response = gemini.generate_content(
        content,
        generation_config=generation_config
    )

    ai_image_bytes = None

    for cand in response.candidates:
        for part in cand.content.parts:
            if hasattr(part, "inline_data") and part.inline_data.data:
                ai_image_bytes = part.inline_data.data
                break

    if not ai_image_bytes:
        logger.error("❌ No image returned by Gemini model")
        raise RuntimeError("No image returned by the model.")

    logger.info(f"✅ Gemini returned image data: {len(ai_image_bytes)} bytes")
    
    base_img = Image.open(io.BytesIO(ai_image_bytes)).convert("RGB")
    logger.info(f"📐 Gemini base image dimensions: {base_img.size[0]}x{base_img.size[1]} pixels")
    
    # POST-PROCESSING: Remove any mini floating product images that Gemini added
    base_img = remove_mini_product_images(base_img, corner_threshold=0.25)
    
    # NOTE: We do NOT resize images to prevent blur.
    # Gemini generates at its native resolution and we keep it.
    logger.info(f"ℹ️  No resizing will be applied - keeping Gemini's native output")
    
    # Store reference to first product image for HTML overlay (40/60 layout)
    product_img = None
    if input_images and len(input_images) > 0:
        try:
            product_img = Image.open(io.BytesIO(input_images[0])).convert("RGBA")
            logger.info(f"📦 Product image loaded: {product_img.size}")
        except Exception as e:
            logger.warning(f"⚠️  Could not load product image: {e}")

    # Apply overlay using new modular overlay engine
    if overlay_type and overlay_data:
        logger.info(f"🎨 Applying MODULAR overlay engine - Type: {overlay_type}")
        logger.info(f"🎨 Overlay data keys: {list(overlay_data.keys())}")
        
        # Check if HTML overlay should be used
        use_html = USE_HTML_OVERLAY and HTML_OVERLAY_AVAILABLE
        logger.info(f"🎭 HTML Overlay Mode: {'ENABLED ✨' if use_html else 'DISABLED (using PIL)'}")
        
        if use_html:
            # NEW APPROACH: HTML/Playwright rendering
            logger.info("🚀 Using HTML/Playwright rendering approach")
            
            # Convert overlay data to standardized format
            html_data = convert_overlay_data_to_html_format(overlay_type, overlay_data)
            
            # Extract theme color from attributes
            theme_color = attributes.get('theme_color', '#e98ea1')
            # Only use font_color as theme accent if it's an explicit non-empty hex
            font_color_val = attributes.get('font_color', '')
            if font_color_val and isinstance(font_color_val, str) and font_color_val.startswith('#') and len(font_color_val) >= 4:
                theme_color = font_color_val
            
            # Add selected template and position to overlay data
            html_data['template_name'] = selected_template
            html_data['position'] = suggested_position

            final_img = apply_html_overlay(
                base_image=base_img,
                product_image=product_img,
                overlay_data=html_data,
                theme_color=theme_color,
                font_family=f"'{font_type or 'Montserrat'}', sans-serif"
            )
            logger.info(f"✅ HTML overlay applied - Final dimensions: {final_img.size}")
        else:
            # LEGACY APPROACH: PIL-based overlay
            logger.info("🎨 Using legacy PIL-based overlay rendering")
            
            # Prepare theme for overlay
            theme_config = {
                'accent_color': (255, 107, 107),  # Default coral
                'text_color': (255, 255, 255),     # White text
                'bg_overlay': (0, 0, 0, 180)       # Semi-transparent black
            }
            
            # Parse font color if provided
            font_color_str = attributes.get('font_color', '#FFFFFF')
            if font_color_str and font_color_str.startswith('#'):
                try:
                    r = int(font_color_str[1:3], 16)
                    g = int(font_color_str[3:5], 16)
                    b = int(font_color_str[5:7], 16)
                    theme_config['text_color'] = (r, g, b)
                except:
                    pass
            
            # Image specs for layout hints
            # No preferred zone - let intelligent zone detector analyze image and find best position
            image_specs_layout = {}
            
            final_img = apply_infographic_overlay(
                base_image=base_img,
                overlay_type=overlay_type,
                overlay_data=overlay_data,
                theme=theme_config,
                image_specs=image_specs_layout
            )
            logger.info(f"✅ PIL overlay applied successfully - Final dimensions: {final_img.size}")
    elif overlay_text:
        # Fallback to legacy overlay for backward compatibility (only if new overlay wasn't used)
        logger.info(f"🎨 Using LEGACY overlay for type {infographic_type}")
        if infographic_type in [1, 2, 3, 5]:
            bullets = [x.strip() for x in overlay_text.split("\n") if x.strip()]
            heading = bullets[0] if bullets else ""
            bullet_list = bullets[1:] if len(bullets) > 1 else bullets
            final_img = overlay_text_block(base_img, heading, bullet_list, font_type=font_type or "Montserrat", font_color=attributes.get('font_color', 'white'))
        elif infographic_type == 4:
            final_img = overlay_quote(base_img, overlay_text, font_type=font_type or "Montserrat", font_color=attributes.get('font_color', 'white'))
        else:
            final_img = base_img
        logger.info(f"✅ Legacy overlay applied successfully")
    else:
        # No overlay
        logger.info(f"ℹ️  No overlay requested - using base image as-is")
        final_img = base_img

    logger.info(f"🔄 Encoding final image to ultra-high quality JPEG...")
    logger.info(f"📐 Final image dimensions: {final_img.size}")
    b64 = encode_jpeg(final_img)
    output_size = len(b64) * 3 / 4  # Approximate size in bytes
    logger.info(f"✅ Final ultra-HQ JPEG encoded: ~{int(output_size/1024)} KB (base64: {len(b64)} chars)")

    # ── Upload to Google Cloud Storage ────────────────────────────────
    # Generate filename with infographic info and timestamp
    infographic_type_names = {
        1: "use_cases",
        2: "ingredients",
        3: "statistics",
        4: "quote",
        5: "comparison"
    }
    type_name = infographic_type_names.get(infographic_type, "unknown")
    product = attributes.get("product", "product").replace(" ", "_")[:30]
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    image_filename = f"infographic_{type_name}_{product}_{timestamp}.jpg"
    
    # Upload to GCS with subfolder structure
    gcs_url = upload_image_from_pil(
        final_img,
        image_name=image_filename,
        subfolder=f"infographics/{type_name}",
        format="JPEG"
    )
    
    if gcs_url:
        logger.info(f"☁️  Image saved to GCS: {gcs_url}")
    else:
        logger.warning("⚠️  Failed to upload to GCS, but returning image to client")

    # ── Log to BigQuery ────────────────────────────────────────
    email = attributes.get("email", "unknown@example.com")
    seller_name = attributes.get("seller", "")
    sku = attributes.get("asin", "")
    
    insert_imagen_data(
        email=email,
        seller_name=seller_name,
        sku=sku,
        gcs_link=gcs_url if gcs_url else "Failed to upload",
        status="Unapproved",
        timestamp=datetime.utcnow()
    )

    return {
        "success": True,
        "image": b64,
        "gcs_url": gcs_url
    }
