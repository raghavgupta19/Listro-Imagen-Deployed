"""
Advanced Overlay Engine for Listro Imagen
-----------------------------------------
Smart text overlay with auto-layout, color detection, and frosted glass effects.
"""

import io
from typing import List, Dict, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageStat
import logging

logger = logging.getLogger(__name__)


# ==========================================
# FONT LOADING
# ==========================================
def load_font(size: int, bold: bool = False, font_type: str = "Montserrat") -> ImageFont.FreeTypeFont:
    """
    Load font with fallback chain.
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
    
    paths = font_paths.get(font_type, []) + [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except:
            continue
    return ImageFont.load_default()


# ==========================================
# COLOR DETECTION
# ==========================================
def detect_text_color(img: Image.Image) -> Tuple[Tuple[int, int, int], Tuple[int, int, int]]:
    """
    Analyze background brightness on the right third of the image.
    Returns:
        (text_color, accent_color)
        - text_color: white (255,255,255) or charcoal (45,45,45)
        - accent_color: turquoise (64,224,208) or gold (255,215,0)
    """
    W, H = img.size
    
    # Sample the right third where text will be placed
    right_third = img.crop((int(W * 0.6), 0, W, H))
    
    # Convert to grayscale and calculate average brightness
    grayscale = right_third.convert('L')
    stat = ImageStat.Stat(grayscale)
    avg_brightness = stat.mean[0]  # 0-255
    
    # Determine text and accent colors based on brightness
    if avg_brightness > 127:  # Light background
        text_color = (45, 45, 45)  # Charcoal
        accent_color = (255, 140, 0)  # Dark orange/gold
    else:  # Dark background
        text_color = (255, 255, 255)  # White
        accent_color = (64, 224, 208)  # Turquoise
    
    logger.info(f"📊 Background brightness: {avg_brightness:.1f} → Text: {text_color}, Accent: {accent_color}")
    
    return text_color, accent_color


def parse_custom_color(color_str: str) -> Tuple[int, int, int]:
    """
    Parse color string to RGB tuple.
    Supports: 'white', 'black', 'red', 'blue', or hex like '#FFFFFF'
    """
    if not color_str:
        return None
    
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
        'charcoal': (45, 45, 45),
        'turquoise': (64, 224, 208),
        'gold': (255, 215, 0),
    }
    
    color_str = color_str.lower().strip()
    
    if color_str in color_map:
        return color_map[color_str]
    
    # Try hex color
    if color_str.startswith('#'):
        try:
            hex_str = color_str.lstrip('#')
            return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
        except:
            pass
    
    return None


# ==========================================
# TEXT LAYOUT ENGINE
# ==========================================
def layout_text_block(
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    max_width: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: Tuple[int, int, int],
    max_height: int = None,
    min_font_size: int = 12
) -> int:
    """
    Auto-wrap and auto-scale text to fit within width/height constraints.
    
    Args:
        draw: PIL ImageDraw object
        x, y: Starting position
        max_width: Maximum width for text
        text: Text to render
        font: Initial font (will be scaled down if needed)
        color: RGB text color
        max_height: Optional max height constraint
        min_font_size: Minimum font size before giving up
    
    Returns:
        Updated y position after rendering text
    """
    if not text or not text.strip():
        return y
    
    current_font = font
    current_size = font.size
    
    while current_size >= min_font_size:
        # Try to wrap text with current font
        lines = []
        words = text.split()
        current_line = []
        
        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=current_font)
            text_width = bbox[2] - bbox[0]
            
            if text_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(" ".join(current_line))
        
        # Calculate total height
        line_height = current_font.size
        total_height = len(lines) * line_height + (len(lines) - 1) * int(line_height * 0.3)
        
        # Check if it fits
        if max_height is None or total_height <= max_height:
            # Render the text
            current_y = y
            for line in lines:
                draw.text((x, current_y), line, fill=color, font=current_font)
                current_y += int(line_height * 1.3)
            return current_y
        
        # Scale down font and retry
        current_size = int(current_size * 0.9)
        current_font = load_font(current_size, bold=current_font.font.style == 'Bold' if hasattr(current_font, 'font') else False)
    
    # Fallback: render with minimum font even if it overflows
    logger.warning(f"⚠️ Text too long, rendering with minimum font size")
    current_y = y
    lines = []
    words = text.split()
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=current_font)
        text_width = bbox[2] - bbox[0]
        
        if text_width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(" ".join(current_line))
    
    for line in lines:
        draw.text((x, current_y), line, fill=color, font=current_font)
        current_y += int(current_font.size * 1.3)
    
    return current_y


# ==========================================
# HELPER: DRAW CIRCULAR IMAGE
# ==========================================
def draw_circle_image(
    img: Image.Image,
    ingredient_img: Image.Image,
    center_x: int,
    center_y: int,
    diameter: int
) -> None:
    """
    Draw an ingredient image as a circle.
    
    Args:
        img: Target RGBA image to draw on
        ingredient_img: Source ingredient image
        center_x: X coordinate of circle center
        center_y: Y coordinate of circle center
        diameter: Circle diameter in pixels
    """
    # Resize ingredient image to square
    ingredient_square = ingredient_img.resize((diameter, diameter), Image.Resampling.LANCZOS)
    
    # Create circular mask
    mask = Image.new('L', (diameter, diameter), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse((0, 0, diameter, diameter), fill=255)
    
    # Paste circular image
    paste_x = center_x - diameter // 2
    paste_y = center_y - diameter // 2
    img.paste(ingredient_square, (paste_x, paste_y), mask)


# ==========================================
# HELPER: DRAW INGREDIENT CLUSTER
# ==========================================
def draw_ingredient_cluster(
    img: Image.Image,
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    width: int,
    title: str,
    bullets: List[str],
    title_font: ImageFont.FreeTypeFont,
    bullet_font: ImageFont.FreeTypeFont,
    text_color: Tuple[int, int, int],
    accent_color: Tuple[int, int, int],
    bg_color: Tuple[int, int, int, int],
    radius: int,
    padding: int,
    ingredient_img: Image.Image = None,
    icon_size: int = 120
) -> int:
    """
    Draw a single ingredient cluster with optional circular icon.
    
    Args:
        img: Target RGBA image
        draw: ImageDraw instance
        x: Left x coordinate
        y: Top y coordinate
        width: Cluster width
        title: Ingredient title
        bullets: Bullet points
        title_font, bullet_font: Fonts to use
        text_color: Text color
        accent_color: Accent color for title
        bg_color: Background RGBA color
        radius: Corner radius
        padding: Internal padding
        ingredient_img: Optional ingredient icon
        icon_size: Icon diameter
    
    Returns:
        Bottom Y coordinate of the cluster
    """
    start_y = y
    content_x = x + padding
    content_width = width - 2 * padding
    
    # PHASE 1: Calculate all wrapped lines first
    # Title word wrapping
    title_lines = []
    if title:
        words = title.split()
        current_line = []
        
        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=title_font)
            if bbox[2] - bbox[0] <= content_width:
                current_line.append(word)
            else:
                if current_line:
                    title_lines.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            title_lines.append(" ".join(current_line))
    
    # Bullets word wrapping - store all wrapped lines
    all_bullet_lines = []
    for bullet in bullets:
        words = bullet.split()
        current_line = []
        bullet_wrapped = []
        
        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=bullet_font)
            bullet_width = content_width - int(bullet_font.size * 0.8)
            
            if bbox[2] - bbox[0] <= bullet_width:
                current_line.append(word)
            else:
                if current_line:
                    bullet_wrapped.append(" ".join(current_line))
                current_line = [word]
        if current_line:
            bullet_wrapped.append(" ".join(current_line))
        
        all_bullet_lines.append(bullet_wrapped)
    
    # PHASE 2: Calculate total height
    height = padding * 2  # Top and bottom padding
    
    if ingredient_img:
        height += icon_size + int(padding * 0.5)
    
    if title_lines:
        height += len(title_lines) * title_font.size + int(title_font.size * 0.5)
    
    for bullet_wrapped in all_bullet_lines:
        height += len(bullet_wrapped) * bullet_font.size + int(bullet_font.size * 0.3)
    
    # PHASE 3: Draw background rectangle
    cluster_bottom = start_y + height
    draw.rounded_rectangle(
        (x, start_y, x + width, cluster_bottom),
        radius=radius,
        fill=bg_color
    )
    
    # PHASE 4: Draw content
    content_y = start_y + padding
    
    # Draw circular icon if provided
    if ingredient_img:
        icon_center_x = content_x + content_width // 2
        icon_center_y = content_y + icon_size // 2
        draw_circle_image(img, ingredient_img, icon_center_x, icon_center_y, icon_size)
        content_y += icon_size + int(padding * 0.5)
    
    # Draw title
    if title_lines:
        for line in title_lines:
            draw.text((content_x, content_y), line.upper(), fill=accent_color, font=title_font)
            content_y += title_font.size
        content_y += int(title_font.size * 0.5)
    
    # Draw bullets
    for bullet_wrapped in all_bullet_lines:
        if not bullet_wrapped:
            continue
        
        # Draw bullet dot for first line
        dot_radius = int(bullet_font.size * 0.2)
        dot_y = content_y + int(bullet_font.size * 0.3)
        draw.ellipse(
            (content_x, dot_y,
             content_x + dot_radius * 2, dot_y + dot_radius * 2),
            fill=text_color
        )
        
        # Draw bullet text lines
        bullet_text_x = content_x + dot_radius * 3 + int(bullet_font.size * 0.2)
        for line in bullet_wrapped:
            draw.text((bullet_text_x, content_y), line, fill=text_color, font=bullet_font)
            content_y += bullet_font.size
        
        content_y += int(bullet_font.size * 0.3)
    
    logger.info(f"🎨 Drew cluster at y={start_y}, height={height}, bottom={cluster_bottom}")
    return cluster_bottom


# ==========================================
# INGREDIENT CLUSTERS OVERLAY (SIMPLIFIED)
# ==========================================
def apply_ingredient_clusters_overlay(
    base_img: Image.Image,
    data: Dict
) -> Image.Image:
    """
    Apply ingredient clusters overlay - simple vertical stacking.
    NO fallbacks, NO complex layouts, ONLY ingredient clusters.
    
    Args:
        base_img: Base image
        data: {
            "left_title": "MORINGA",
            "left_bullets": ["Smoothens", "Anti-aging", "Reduces inflammation"],
            "right_title": "TURMERIC",
            "right_bullets": ["Improves texture", "Adds glow", "Repairs UV damage"]
        }
    
    Returns:
        Image with ingredient clusters
    """
    font_type = "Montserrat"  # Default font
    img = base_img.copy().convert("RGBA")
    W, H = img.size
    draw = ImageDraw.Draw(img)
    
    logger.info(f"🚀 apply_ingredient_clusters_overlay START")
    logger.info(f"   Image size: {W}x{H}")
    logger.info(f"   Data keys: {list(data.keys())}")
    
    # Extract data
    left_title = data.get("left_title", "")
    left_bullets = data.get("left_bullets", [])
    left_icon = data.get("left_icon")  # Optional image
    
    right_title = data.get("right_title", "")
    right_bullets = data.get("right_bullets", [])
    right_icon = data.get("right_icon")  # Optional image
    
    logger.info(f"🎨 INGREDIENT CLUSTERS:")
    logger.info(f"   Cluster 1: '{left_title}' with {len(left_bullets)} bullets")
    logger.info(f"   Cluster 2: '{right_title}' with {len(right_bullets)} bullets")
    
    # SMART PARSING: Handle comma-separated ingredients as fallback
    # If both titles are identical and no bullets, parse as comma-separated list
    if left_title == right_title and len(left_bullets) == 0 and len(right_bullets) == 0 and ',' in left_title:
        logger.info("⚠️ Detected duplicate titles with commas - splitting into separate ingredients")
        ingredients = [ing.strip() for ing in left_title.split(',') if ing.strip()]
        
        if len(ingredients) >= 2:
            left_title = ingredients[0]
            right_title = ingredients[1]
            logger.info(f"   Split to: '{left_title}' and '{right_title}'")
        elif len(ingredients) == 1:
            left_title = ingredients[0]
            right_title = ""
    
    # Skip duplicate clusters
    if left_title == right_title and left_title != "":
        logger.warning(f"⚠️ Skipping duplicate cluster: '{right_title}'")
        right_title = ""
        right_bullets = []
    
    # Positioning (right side of image)
    cluster_x = int(W * 0.60)  # Start at 60% from left (right 40%)
    cluster_width = int(W * 0.32)  # 32% of width
    
    # Font sizes - smaller for cleaner look
    title_size = int(W * 0.038)  # 3.8% of width (smaller)
    bullet_size = int(W * 0.022)  # 2.2% of width (smaller)
    
    title_font = load_font(title_size, bold=True, font_type=font_type)
    bullet_font = load_font(bullet_size, bold=False, font_type=font_type)
    
    # Colors
    teal_color = (0, 212, 192)  # #00D4C0
    text_color = (60, 60, 60)  # Darker gray for better readability
    bg_color = (255, 255, 255, 235)  # White semi-transparent (more opaque)
    
    # Draw cluster 1
    y1 = int(H * 0.18)  # Start at 18% from top
    cluster1_height = 0
    if left_title and left_title.strip():  # Only draw if there's actual content
        logger.info(f"📦 Drawing Cluster 1 at y={y1}")
        logger.info(f"   Title: '{left_title}'")
        logger.info(f"   Bullets: {left_bullets}")
        cluster1_height = draw_single_ingredient_cluster(
            img, draw, cluster_x, y1, cluster_width,
            left_title, left_bullets, left_icon,
            title_font, bullet_font,
            teal_color, text_color, bg_color
        )
        logger.info(f"✅ Cluster 1 height: {cluster1_height}")
    else:
        logger.info("⏭️ Skipping Cluster 1 - no title")
    
    # Draw cluster 2 below cluster 1
    y2 = y1 + cluster1_height + (40 if cluster1_height > 0 else 0)  # Only add gap if cluster 1 exists
    if right_title and right_title.strip():  # Only draw if there's actual content
        logger.info(f"📦 Drawing Cluster 2 at y={y2}")
        logger.info(f"   Title: '{right_title}'")
        logger.info(f"   Bullets: {right_bullets}")
        cluster2_height = draw_single_ingredient_cluster(
            img, draw, cluster_x, y2, cluster_width,
            right_title, right_bullets, right_icon,
            title_font, bullet_font,
            teal_color, text_color, bg_color
        )
        logger.info(f"✅ Cluster 2 height: {cluster2_height}")
    else:
        logger.info("⏭️ Skipping Cluster 2 - no title")
    
    logger.info(f"✅ Ingredient clusters overlay complete")
    return img.convert("RGB")


def draw_single_ingredient_cluster(
    img: Image.Image,
    draw: ImageDraw.Draw,
    x: int,
    y: int,
    width: int,
    title: str,
    bullets: List[str],
    icon_img: Image.Image,
    title_font: ImageFont.FreeTypeFont,
    bullet_font: ImageFont.FreeTypeFont,
    title_color: Tuple[int, int, int],
    text_color: Tuple[int, int, int],
    bg_color: Tuple[int, int, int, int]
) -> int:
    """
    Draw a single ingredient cluster.
    
    Returns:
        Total height of the cluster
    """
    padding = 15  # Reduced padding
    icon_size = 60  # Smaller icon
    
    # Calculate content
    content_y = y + padding
    content_x = x + padding
    content_width = width - 2 * padding
    
    # Calculate height needed
    cluster_height = padding * 2
    
    # Icon
    if icon_img:
        cluster_height += icon_size + 8
    
    # Title (always add some height for title)
    if title:
        bbox = draw.textbbox((0, 0), title.upper(), font=title_font)
        title_height = bbox[3] - bbox[1]
        cluster_height += title_height + 8
    
    # Bullets (only if present)
    if bullets and len(bullets) > 0:
        for bullet in bullets:
            # Word wrap calculation
            words = bullet.split()
            lines = 1
            current_width = 0
            for word in words:
                word_bbox = draw.textbbox((0, 0), word + " ", font=bullet_font)
                word_width = word_bbox[2] - word_bbox[0]
                if current_width + word_width > content_width - 25:
                    lines += 1
                    current_width = word_width
                else:
                    current_width += word_width
            
            bullet_height = lines * bullet_font.size
            cluster_height += bullet_height + 6
    
    # Draw background with subtle shadow effect
    # Shadow
    shadow_offset = 3
    draw.rounded_rectangle(
        (x + shadow_offset, y + shadow_offset, x + width + shadow_offset, y + cluster_height + shadow_offset),
        radius=12,
        fill=(0, 0, 0, 30)
    )
    # Main box
    draw.rounded_rectangle(
        (x, y, x + width, y + cluster_height),
        radius=12,
        fill=bg_color
    )
    
    # Draw icon (circular)
    if icon_img:
        icon_center_x = content_x + content_width // 2
        icon_center_y = content_y + icon_size // 2
        draw_circle_image(img, icon_img, icon_center_x, icon_center_y, icon_size)
        content_y += icon_size + 8
    
    # Draw title
    if title:
        draw.text((content_x, content_y), title.upper(), fill=title_color, font=title_font)
        bbox = draw.textbbox((content_x, content_y), title.upper(), font=title_font)
        content_y = bbox[3] + 8
    
    # Draw bullets (only if present)
    if bullets and len(bullets) > 0:
        for bullet in bullets:
            # Bullet dot
            dot_radius = 3
            dot_y = content_y + bullet_font.size // 2
            draw.ellipse(
                (content_x, dot_y - dot_radius, content_x + dot_radius * 2, dot_y + dot_radius),
                fill=text_color
            )
            
            # Bullet text with word wrap
            bullet_x = content_x + dot_radius * 2 + 6
            words = bullet.split()
            current_line = []
            
            for word in words:
                test_line = " ".join(current_line + [word])
                bbox = draw.textbbox((0, 0), test_line, font=bullet_font)
                if bbox[2] - bbox[0] <= content_width - 25:
                    current_line.append(word)
                else:
                    if current_line:
                        draw.text((bullet_x, content_y), " ".join(current_line), fill=text_color, font=bullet_font)
                        content_y += bullet_font.size
                    current_line = [word]
            
            if current_line:
                draw.text((bullet_x, content_y), " ".join(current_line), fill=text_color, font=bullet_font)
                content_y += bullet_font.size
            
            content_y += 6
    
    return cluster_height


# ==========================================
# TWO-COLUMN INGREDIENTS LAYOUT
# ==========================================
def render_two_column_ingredients(
    base_img: Image.Image,
    data: Dict,
    font_type: str = "Montserrat",
    custom_text_color: str = None
) -> Image.Image:
    """
    Create MORINGA / TURMERIC style two-column ingredient layout.
    
    Args:
        base_img: Base image
        data: {
            "left_title": "Moringa",
            "left_bullets": ["Smoothens", "Reduces inflammation", "Anti-aging"],
            "right_title": "Turmeric",
            "right_bullets": ["Improves texture", "Adds glow", "Repairs UV damage"]
        }
        font_type: Font family to use
        custom_text_color: Optional custom color (overrides auto-detection)
    
    Returns:
        Image with overlay
    """
    img = base_img.copy().convert("RGBA")
    W, H = img.size
    
    # Panel dimensions (right 40% of image)
    panel_width = int(W * 0.40)
    panel_x0 = W - panel_width
    margin_x = int(W * 0.03)
    margin_y = int(H * 0.08)
    
    panel_x0 = max(panel_x0 - margin_x, int(W * 0.55))  # Ensure it starts at reasonable position
    panel_y0 = margin_y
    panel_y1 = H - margin_y
    
    # Blur background behind panel
    region = img.crop((panel_x0, panel_y0, W, panel_y1))
    region = region.filter(ImageFilter.GaussianBlur(20))
    img.paste(region, (panel_x0, panel_y0))
    
    # Semi-transparent overlay
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_overlay = ImageDraw.Draw(overlay)
    draw_overlay.rounded_rectangle(
        (panel_x0, panel_y0, W - int(W * 0.02), panel_y1),
        radius=int(H * 0.025),
        fill=(255, 255, 255, 200)  # Light semi-transparent white
    )
    img = Image.alpha_composite(img, overlay)
    
    # Detect or use custom text colors
    if custom_text_color:
        parsed_color = parse_custom_color(custom_text_color)
        text_color = parsed_color if parsed_color else detect_text_color(base_img)[0]
        accent_color = (255, 140, 0)  # Default accent
    else:
        text_color, accent_color = detect_text_color(base_img)
    
    # Font sizes
    title_size = int(H * 0.042)
    bullet_size = int(H * 0.026)
    
    title_font = load_font(title_size, bold=True, font_type=font_type)
    bullet_font = load_font(bullet_size, bold=False, font_type=font_type)
    
    draw = ImageDraw.Draw(img)
    
    # Column setup
    inner_padding = int(panel_width * 0.08)
    col_width = (panel_width - 3 * inner_padding) // 2
    
    left_col_x = panel_x0 + inner_padding
    right_col_x = panel_x0 + inner_padding + col_width + inner_padding
    
    start_y = panel_y0 + inner_padding
    max_height = panel_y1 - panel_y0 - 2 * inner_padding
    
    # LEFT COLUMN
    y = start_y
    
    # Left title
    left_title = data.get("left_title", "")
    if left_title:
        y = layout_text_block(
            draw, left_col_x, y, col_width,
            left_title.upper(), title_font, accent_color
        )
        y += int(title_size * 0.3)
    
    # Left bullets
    left_bullets = data.get("left_bullets", [])
    for bullet in left_bullets:
        if y > panel_y1 - inner_padding:
            break
        # Draw bullet dot
        dot_radius = int(bullet_size * 0.15)
        draw.ellipse(
            (left_col_x, y + int(bullet_size * 0.35), 
             left_col_x + dot_radius * 2, y + int(bullet_size * 0.35) + dot_radius * 2),
            fill=text_color
        )
        # Draw bullet text
        bullet_x = left_col_x + dot_radius * 2 + int(bullet_size * 0.3)
        y = layout_text_block(
            draw, bullet_x, y, col_width - dot_radius * 2 - int(bullet_size * 0.3),
            bullet, bullet_font, text_color
        )
        y += int(bullet_size * 0.4)
    
    # RIGHT COLUMN
    y = start_y
    
    # Right title
    right_title = data.get("right_title", "")
    if right_title:
        y = layout_text_block(
            draw, right_col_x, y, col_width,
            right_title.upper(), title_font, accent_color
        )
        y += int(title_size * 0.3)
    
    # Right bullets
    right_bullets = data.get("right_bullets", [])
    for bullet in right_bullets:
        if y > panel_y1 - inner_padding:
            break
        # Draw bullet dot
        dot_radius = int(bullet_size * 0.15)
        draw.ellipse(
            (right_col_x, y + int(bullet_size * 0.35),
             right_col_x + dot_radius * 2, y + int(bullet_size * 0.35) + dot_radius * 2),
            fill=text_color
        )
        # Draw bullet text
        bullet_x = right_col_x + dot_radius * 2 + int(bullet_size * 0.3)
        y = layout_text_block(
            draw, bullet_x, y, col_width - dot_radius * 2 - int(bullet_size * 0.3),
            bullet, bullet_font, text_color
        )
        y += int(bullet_size * 0.4)
    
    return img.convert("RGB")


# ==========================================
# SINGLE-COLUMN LAYOUT
# ==========================================            
def render_single_column(
    base_img: Image.Image,
    heading: str,
    bullets: List[str],
    font_type: str = "Montserrat",
    custom_text_color: str = None
) -> Image.Image:
    """
    Create single-column layout for use cases, relevance, comparison, etc.
    
    Args:
        base_img: Base image
        heading: Heading text
        bullets: List of bullet points
        font_type: Font family
        custom_text_color: Optional custom color
    
    Returns:
        Image with overlay
    """
    img = base_img.copy().convert("RGBA")
    W, H = img.size
    
    # Panel dimensions (right 38% of image) - no box, just text area
    margin = int(W * 0.04)
    panel_width = int(W * 0.38)
    panel_x0 = W - panel_width - margin
    panel_y0 = int(H * 0.15)
    panel_y1 = int(H * 0.85)
    
    # No background box - text directly on image
    
    # Detect or use custom colors
    if custom_text_color:
        parsed_color = parse_custom_color(custom_text_color)
        text_color = parsed_color if parsed_color else (255, 255, 255)
        accent_color = (64, 224, 208)  # Turquoise
    else:
        text_color, accent_color = detect_text_color(base_img)
    
    # Font sizes based on content
    total_chars = len(heading) + sum(len(b) for b in bullets)
    num_bullets = len(bullets)
    
    if total_chars > 300 or num_bullets > 6:
        heading_size = int(H * 0.032)
        bullet_size = int(H * 0.022)
    elif total_chars > 200 or num_bullets > 4:
        heading_size = int(H * 0.038)
        bullet_size = int(H * 0.026)
    else:
        heading_size = int(H * 0.044)
        bullet_size = int(H * 0.030)
    
    heading_font = load_font(heading_size, bold=True, font_type=font_type)
    bullet_font = load_font(bullet_size, bold=False, font_type=font_type)
    
    draw = ImageDraw.Draw(img)
    
    # Layout parameters
    inner_padding = int(panel_width * 0.12)
    text_x = panel_x0 + inner_padding
    text_width = panel_width - 2 * inner_padding
    y = panel_y0 + inner_padding
    max_y = panel_y1 - inner_padding
    
    # Render heading
    if heading:
        y = layout_text_block(
            draw, text_x, y, text_width,
            heading, heading_font, accent_color
        )
        y += int(heading_size * 0.5)
    
    # Render bullets
    for bullet in bullets:
        if y > max_y - bullet_size:
            break
        
        # Bullet dot
        dot_radius = int(bullet_size * 0.18)
        draw.ellipse(
            (text_x, y + int(bullet_size * 0.3),
             text_x + dot_radius * 2, y + int(bullet_size * 0.3) + dot_radius * 2),
            fill=text_color
        )
        
        # Bullet text
        bullet_x = text_x + dot_radius * 2 + int(bullet_size * 0.4)
        y = layout_text_block(
            draw, bullet_x, y,
            text_width - dot_radius * 2 - int(bullet_size * 0.4),
            bullet, bullet_font, text_color,
            max_height=max_y - y
        )
        y += int(bullet_size * 0.5)
    
    return img.convert("RGB")


# ==========================================
# MARKETING QUOTE OVERLAY
# ==========================================
def render_quote(
    base_img: Image.Image,
    quote: str,
    font_type: str = "Montserrat",
    custom_text_color: str = None
) -> Image.Image:
    """
    Create centered marketing quote overlay.
    
    Args:
        base_img: Base image
        quote: Quote text
        font_type: Font family
        custom_text_color: Optional custom color
    
    Returns:
        Image with overlay
    """
    img = base_img.copy().convert("RGBA")
    W, H = img.size
    
    # Detect or use custom colors
    if custom_text_color:
        parsed_color = parse_custom_color(custom_text_color)
        text_color = parsed_color if parsed_color else (255, 255, 255)
    else:
        text_color, _ = detect_text_color(base_img)
    
    # Auto-adjust font size based on quote length (reduced sizes)
    quote_length = len(quote)
    if quote_length > 150:
        font_size = int(H * 0.030)  # Reduced from 0.045
    elif quote_length > 100:
        font_size = int(H * 0.038)  # Reduced from 0.055
    elif quote_length > 60:
        font_size = int(H * 0.045)  # Reduced from 0.065
    else:
        font_size = int(H * 0.050)  # Reduced from 0.075
    
    font = load_font(font_size, bold=True, font_type=font_type)
    draw = ImageDraw.Draw(img)
    
    # Center area positioning (increased max width for better layout)
    max_width = int(W * 0.60)  # Increased from 0.50
    x_start = W - int(W * 0.55)  # Adjusted from 0.45
    
    # Word wrap
    lines = []
    words = quote.split()
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        text_width = bbox[2] - bbox[0]
        
        if text_width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(" ".join(current_line))
    
    # Center vertically
    line_height = font.size
    line_spacing = int(line_height * 0.25)
    total_height = len(lines) * line_height + (len(lines) - 1) * line_spacing
    y = (H - total_height) // 2
    
    # Draw with subtle shadow for readability
    for line in lines:
        # Shadow
        draw.text((x_start + 2, y + 2), line, fill=(0, 0, 0, 100), font=font)
        # Main text
        draw.text((x_start, y), line, fill=text_color, font=font)
        y += line_height + line_spacing
    
    return img.convert("RGB")


# ==========================================
# MAIN OVERLAY DISPATCHER
# ==========================================
def make_overlay(
    base_img: Image.Image,
    overlay_type: str,
    text_data: Dict,
    font_type: str = "Montserrat",
    custom_text_color: str = None
) -> Image.Image:
    """
    Main overlay dispatcher - DIRECT ROUTING ONLY.
    
    Args:
        base_img: Base image from AI
        overlay_type: "use_case" | "ingredients" | "relevance" | "marketing" | "comparison"
        text_data: Data structure for the specific overlay type
        font_type: Font family to use
        custom_text_color: Optional custom color override
    
    Returns:
        Final image with overlay
    """
    logger.info(f"🎨 Creating {overlay_type} overlay")
    
    if overlay_type == "ingredients":
        logger.info("⚠️  FORCING INGREDIENT CLUSTERS OVERLAY - NO FALLBACKS")
        return apply_ingredient_clusters_overlay(base_img, text_data)
    
    elif overlay_type == "marketing":
        quote = text_data.get("quote", "")
        return render_quote(base_img, quote, font_type, custom_text_color)
    
    else:
        # use_case, relevance, comparison - single column
        heading = text_data.get("heading", "")
        bullets = text_data.get("bullets", [])
        return render_single_column(base_img, heading, bullets, font_type, custom_text_color)


# ==========================================
# PUBLIC API
# ==========================================
def apply_overlay(
    base_img: Image.Image,
    overlay_type: str,
    data: Dict,
    font_type: str = "Montserrat",
    custom_text_color: str = None
) -> Image.Image:
    """
    Public API for applying overlays.
    DIRECT ROUTING - NO FALLBACKS FOR INGREDIENTS.
    
    Args:
        base_img: Base image (PIL Image)
        overlay_type: Type of overlay to apply
        data: Data dictionary for the overlay
        font_type: Font family
        custom_text_color: Optional custom color
    
    Returns:
        Final PIL Image in RGB mode
    """
    logger.info(f"🔍 apply_overlay called with type: {overlay_type}")
    
    # FORCE DIRECT ROUTING FOR INGREDIENTS
    if overlay_type == "ingredients":
        logger.info("🔥 DIRECT ROUTE: Calling apply_ingredient_clusters_overlay")
        return apply_ingredient_clusters_overlay(base_img, data)
    
    # Other types go through make_overlay
    try:
        result = make_overlay(base_img, overlay_type, data, font_type, custom_text_color)
        logger.info(f"✅ Overlay applied successfully")
        return result
    except Exception as e:
        logger.error(f"❌ Overlay failed: {e}")
        logger.exception("Full traceback:")
        return base_img.convert("RGB")
