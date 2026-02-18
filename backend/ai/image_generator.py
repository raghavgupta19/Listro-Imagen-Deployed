"""
Image Generator for Listro Imagen
---------------------------------
Handles:
1. Passing prompts + reference images to Gemini
2. Applying advanced overlays via overlay engine
3. Returning final Base64 JPEG
"""

import io
import base64
import logging
from typing import List
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageStat

from ai.model_client import get_gemini_client
from ai.prompt_builder import build_prompt
from utils.overlay_renderer import apply_infographic_overlay

logger = logging.getLogger(__name__)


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
    
    # Auto-adjust font sizes based on content
    if total_bullet_chars > 300 or num_bullets > 6:
        heading_size_ratio = 0.032
        text_size_ratio = 0.020
        spacing = 8
    elif total_bullet_chars > 200 or num_bullets > 4:
        heading_size_ratio = 0.038
        text_size_ratio = 0.024
        spacing = 10
    else:
        heading_size_ratio = 0.045
        text_size_ratio = 0.028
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
    
    # Auto-adjust font size based on quote length
    quote_length = len(quote)
    if quote_length > 150:
        font_size_ratio = 0.045
    elif quote_length > 100:
        font_size_ratio = 0.055
    elif quote_length > 60:
        font_size_ratio = 0.065
    else:
        font_size_ratio = 0.075
    
    font = load_font(int(H * font_size_ratio), font_type=font_type)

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
    line_spacing = int(font.size * 0.2)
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

    # Build prompt - use custom prompt if provided, otherwise build from parameters
    if prompt:
        logger.info(f"📝 Using custom prompt from frontend (length: {len(prompt)} chars)")
        final_prompt = prompt
    else:
        logger.info(f"🔧 Building prompt from parameters")
        final_prompt = build_prompt(
            infographic_type=infographic_type,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            font_type=font_type,
            inspirational_tags=inspirational_tags,
        )

    logger.info(f"🧠 Generating infographic type {infographic_type}")
    logger.info(f"💬 Final prompt: {final_prompt}")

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
    
    # Add EXTRA reinforcement prompt to prevent text generation
    text_prevention_reminder = """

🚨 CRITICAL REMINDER BEFORE GENERATION:
- DO NOT add "Infused with..." text at the bottom
- DO NOT add "Contains..." or "Made with..." captions
- DO NOT add ingredient descriptions anywhere
- DO NOT add ANY text, numbers, or words to this photograph
- This is PURE PRODUCT PHOTOGRAPHY ONLY
Generate the photograph WITHOUT ANY TEXT ELEMENTS.
"""
    
    # Prepend reminder to first prompt element
    if isinstance(content[0], str):
        content[0] = content[0] + text_prevention_reminder
    
    logger.info("🚨 Added final text prevention reminder to prompt")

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
    
    # NOTE: We do NOT resize images to prevent blur.
    # Gemini generates at its native resolution and we keep it.
    logger.info(f"ℹ️  No resizing will be applied - keeping Gemini's native output")

    # Apply overlay using new modular overlay engine
    if overlay_type and overlay_data:
        logger.info(f"🎨 Applying MODULAR overlay engine - Type: {overlay_type}")
        logger.info(f"🎨 Overlay data keys: {list(overlay_data.keys())}")
        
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
        logger.info(f"✅ Modular overlay applied successfully - Final dimensions: {final_img.size}")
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

    return {
        "success": True,
        "image": b64
    }
