"""
Icon Manager for Infographic Overlay System

Handles SVG icon loading, conversion to PNG, and rendering with proper sizing.
"""

import os
from PIL import Image
import io
import logging
from typing import Tuple, Optional, Dict
import base64

logger = logging.getLogger(__name__)

# Try to import cairosvg
try:
    import cairosvg
    CAIROSVG_AVAILABLE = True
except ImportError:
    CAIROSVG_AVAILABLE = False
    logger.warning("cairosvg not available, SVG icons will use fallback")


class IconManager:
    """
    Manages loading and rendering of SVG icons.
    """
    
    def __init__(self, icons_dir: str = None):
        """
        Initialize icon manager.
        
        Args:
            icons_dir: Path to icons directory (default: backend/assets/icons)
        """
        if icons_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            icons_dir = os.path.join(base_dir, 'assets', 'icons')
        
        self.icons_dir = icons_dir
        self._icon_cache: Dict[str, Image.Image] = {}
        
        # Ensure icons directory exists
        os.makedirs(icons_dir, exist_ok=True)
        
        # Icon mappings
        self.icon_files = {
            'leaf': 'leaf.svg',
            'drop': 'drop.svg',
            'droplet': 'drop.svg',
            'water': 'drop.svg',
            'shield': 'shield.svg',
            'protection': 'shield.svg',
            'sparkle': 'sparkle.svg',
            'star': 'sparkle.svg',
            'shine': 'sparkle.svg',
            'sun': 'sun.svg',
            'brightness': 'sun.svg',
            'clock': 'clock.svg',
            'time': 'clock.svg',
            'checkmark': 'checkmark.svg',
            'check': 'checkmark.svg',
            'tick': 'checkmark.svg',
            'arrow_up': 'arrow-up.svg',
            'arrow_down': 'arrow-down.svg',
            'arrow_left': 'arrow-left.svg',
            'arrow_right': 'arrow-right.svg',
            'heart': 'heart.svg',
            'like': 'heart.svg',
            'recycle': 'recycle.svg',
            'eco': 'recycle.svg',
        }
        
        # Fallback simple shapes if SVG not available
        self._create_fallback_icons()
    
    def _create_fallback_icons(self):
        """
        Create simple fallback icons if SVG files don't exist.
        """
        # These will be simple colored circles as fallback
        self.fallback_colors = {
            'leaf': (76, 175, 80),      # Green
            'drop': (33, 150, 243),     # Blue
            'shield': (255, 152, 0),    # Orange
            'sparkle': (255, 235, 59),  # Yellow
            'sun': (255, 193, 7),       # Amber
            'clock': (158, 158, 158),   # Gray
            'checkmark': (76, 175, 80), # Green
            'heart': (244, 67, 54),     # Red
            'recycle': (76, 175, 80),   # Green
        }
    
    def get_icon(
        self,
        icon_name: str,
        size: int = 64,
        color: Optional[Tuple[int, int, int]] = None
    ) -> Optional[Image.Image]:
        """
        Load and convert SVG icon to PNG.
        
        Args:
            icon_name: Icon identifier (e.g., 'leaf', 'drop', 'shield')
            size: Desired icon size in pixels
            color: Optional RGB color to tint the icon
        
        Returns:
            PIL Image object with transparency, or None if failed
        """
        cache_key = f"{icon_name}_{size}_{color}"
        
        if cache_key in self._icon_cache:
            return self._icon_cache[cache_key].copy()
        
        try:
            # Get icon file path
            icon_file = self.icon_files.get(icon_name, f"{icon_name}.svg")
            icon_path = os.path.join(self.icons_dir, icon_file)
            
            # Try to load SVG
            if os.path.exists(icon_path) and CAIROSVG_AVAILABLE:
                icon_image = self._load_svg_icon(icon_path, size)
            else:
                # Use fallback
                logger.info(f"Using fallback icon for: {icon_name}")
                icon_image = self._create_fallback_icon(icon_name, size)
            
            if icon_image and color:
                icon_image = self._tint_icon(icon_image, color)
            
            if icon_image:
                self._icon_cache[cache_key] = icon_image.copy()
            
            return icon_image
            
        except Exception as e:
            logger.error(f"Error loading icon {icon_name}: {e}")
            return self._create_fallback_icon(icon_name, size)
    
    def _load_svg_icon(self, svg_path: str, size: int) -> Optional[Image.Image]:
        """
        Load SVG and convert to PNG using cairosvg.
        
        Args:
            svg_path: Path to SVG file
            size: Output size
        
        Returns:
            PIL Image with transparency
        """
        try:
            # Convert SVG to PNG bytes
            png_bytes = cairosvg.svg2png(
                url=svg_path,
                output_width=size,
                output_height=size
            )
            
            # Load as PIL Image
            icon_image = Image.open(io.BytesIO(png_bytes))
            
            # Ensure RGBA mode
            if icon_image.mode != 'RGBA':
                icon_image = icon_image.convert('RGBA')
            
            return icon_image
            
        except Exception as e:
            logger.error(f"Error converting SVG {svg_path}: {e}")
            return None
    
    def _create_fallback_icon(self, icon_name: str, size: int) -> Image.Image:
        """
        Create a simple fallback icon (colored circle with initial).
        
        Args:
            icon_name: Icon name
            size: Icon size
        
        Returns:
            Simple circular icon
        """
        from PIL import ImageDraw, ImageFont
        
        # Create transparent image
        icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(icon)
        
        # Get color
        color = self.fallback_colors.get(icon_name, (158, 158, 158))
        
        # Draw circle
        margin = size // 10
        draw.ellipse(
            [margin, margin, size - margin, size - margin],
            fill=color + (220,),
            outline=color + (255,),
            width=2
        )
        
        # Draw initial letter
        initial = icon_name[0].upper()
        try:
            font_size = size // 2
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', font_size)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), initial, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = (size - text_width) // 2
        text_y = (size - text_height) // 2 - bbox[1]
        
        draw.text((text_x, text_y), initial, fill=(255, 255, 255, 255), font=font)
        
        return icon
    
    def _tint_icon(
        self,
        icon: Image.Image,
        color: Tuple[int, int, int]
    ) -> Image.Image:
        """
        Tint icon to specified color while preserving alpha.
        
        Args:
            icon: PIL Image with alpha channel
            color: RGB color tuple
        
        Returns:
            Tinted icon
        """
        icon = icon.convert('RGBA')
        
        # Create color layer
        color_layer = Image.new('RGBA', icon.size, color + (255,))
        
        # Extract alpha channel
        alpha = icon.split()[3]
        
        # Apply color with original alpha
        result = Image.new('RGBA', icon.size)
        result.paste(color_layer, mask=alpha)
        
        return result
    
    def render_icon_with_badge(
        self,
        image: Image.Image,
        icon_name: str,
        position: Tuple[int, int],
        icon_size: int = 48,
        badge_size: int = 72,
        badge_color: Tuple[int, int, int, int] = (255, 255, 255, 200),
        icon_color: Optional[Tuple[int, int, int]] = None
    ) -> Image.Image:
        """
        Render icon with circular badge background.
        
        Args:
            image: PIL Image to draw on
            icon_name: Icon identifier
            position: (x, y) center position
            icon_size: Icon size in pixels
            badge_size: Badge circle size
            badge_color: RGBA badge color
            icon_color: Optional RGB icon tint
        
        Returns:
            Modified image
        """
        from PIL import ImageDraw
        
        x, y = position
        
        # Convert to RGBA for transparency
        image = image.convert('RGBA')
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Draw badge circle
        badge_rect = [
            x - badge_size // 2,
            y - badge_size // 2,
            x + badge_size // 2,
            y + badge_size // 2
        ]
        draw.ellipse(badge_rect, fill=badge_color)
        
        # Load and paste icon
        icon = self.get_icon(icon_name, icon_size, icon_color)
        if icon:
            icon_x = x - icon_size // 2
            icon_y = y - icon_size // 2
            overlay.paste(icon, (icon_x, icon_y), icon)
        
        # Composite
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def list_available_icons(self) -> list:
        """
        List all available icon names.
        
        Returns:
            List of icon names
        """
        return list(set(self.icon_files.keys()))


def get_icon(icon_name: str, size: int = 64) -> Optional[Image.Image]:
    """
    Convenience function to get an icon.
    
    Args:
        icon_name: Icon identifier
        size: Icon size
    
    Returns:
        PIL Image or None
    """
    manager = IconManager()
    return manager.get_icon(icon_name, size)
