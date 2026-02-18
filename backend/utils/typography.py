"""
Typography Engine for Infographic Overlay System

Handles all text rendering with Pillow, supporting multiple styles,
auto-wrapping, auto-scaling, shadows, and professional formatting.
"""

import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from typing import Tuple, List, Optional, Dict
import logging
import textwrap

logger = logging.getLogger(__name__)


class TypographyEngine:
    """
    Professional text rendering engine with auto-wrap and auto-scale.
    """
    
    def __init__(self, fonts_dir: str = None):
        """
        Initialize typography engine.
        
        Args:
            fonts_dir: Path to fonts directory (default: backend/assets/fonts)
        """
        if fonts_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            fonts_dir = os.path.join(base_dir, 'assets', 'fonts')
        
        self.fonts_dir = fonts_dir
        self._font_cache = {}
        
        # Default font paths
        self.font_paths = {
            'montserrat_bold': 'Montserrat-Bold.ttf',
            'montserrat_semibold': 'Montserrat-SemiBold.ttf',
            'montserrat_regular': 'Montserrat-Regular.ttf',
            'montserrat_medium': 'Montserrat-Medium.ttf',
            'poppins_bold': 'Poppins-Bold.ttf',
            'poppins_semibold': 'Poppins-SemiBold.ttf',
            'poppins_regular': 'Poppins-Regular.ttf',
            'poppins_medium': 'Poppins-Medium.ttf',
        }
    
    def _get_font(self, font_name: str, size: int) -> ImageFont.FreeTypeFont:
        """
        Load font with caching and fallback support.
        
        Args:
            font_name: Font identifier (e.g., 'montserrat_bold')
            size: Font size in pixels
        
        Returns:
            ImageFont object
        """
        cache_key = f"{font_name}_{size}"
        
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]
        
        try:
            font_file = self.font_paths.get(font_name, 'Montserrat-Regular.ttf')
            font_path = os.path.join(self.fonts_dir, font_file)
            
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, size)
                self._font_cache[cache_key] = font
                return font
            else:
                logger.warning(f"Custom font not found: {font_path}")
                
                # Try system fonts as fallback
                system_fonts = [
                    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                    'Arial.ttf', 'arial.ttf',
                    'Helvetica.ttf', 'helvetica.ttf'
                ]
                
                for sys_font in system_fonts:
                    try:
                        font = ImageFont.truetype(sys_font, size)
                        logger.info(f"Using system font fallback: {sys_font}")
                        self._font_cache[cache_key] = font
                        return font
                    except:
                        continue
                
                # Last resort: PIL default font (bitmap, doesn't support size)
                logger.warning(f"All fonts failed, using PIL default (size ignored)")
                font = ImageFont.load_default()
                self._font_cache[cache_key] = font
                return font
            
        except Exception as e:
            logger.error(f"Error loading font {font_name}: {e}")
            try:
                # Try DejaVu Sans as last resort
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', size)
                logger.info("Using DejaVu Sans as emergency fallback")
                self._font_cache[cache_key] = font
                return font
            except:
                return ImageFont.load_default()
    
    def _wrap_text(
        self,
        text: str,
        font: ImageFont.FreeTypeFont,
        max_width: int
    ) -> List[str]:
        """
        Wrap text to fit within max_width.
        
        Args:
            text: Text to wrap
            font: Font to use for measurement
            max_width: Maximum width in pixels
        
        Returns:
            List of wrapped lines
        """
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            width = bbox[2] - bbox[0]
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Single word too long, force it
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [text]
    
    def _auto_scale_font(
        self,
        text: str,
        font_name: str,
        initial_size: int,
        max_width: int,
        max_height: int,
        min_size: int = 12
    ) -> Tuple[ImageFont.FreeTypeFont, List[str]]:
        """
        Auto-scale font to fit text within constraints.
        
        Args:
            text: Text to fit
            font_name: Font identifier
            initial_size: Starting font size
            max_width: Maximum width
            max_height: Maximum height
            min_size: Minimum font size
        
        Returns:
            Tuple of (font, wrapped_lines)
        """
        size = initial_size
        
        while size >= min_size:
            font = self._get_font(font_name, size)
            lines = self._wrap_text(text, font, max_width)
            
            # Calculate total height
            total_height = 0
            for line in lines:
                bbox = font.getbbox(line)
                total_height += (bbox[3] - bbox[1]) + 5  # Line spacing
            
            if total_height <= max_height:
                return font, lines
            
            size -= 2
        
        # Return minimum size if nothing fits
        font = self._get_font(font_name, min_size)
        lines = self._wrap_text(text, font, max_width)
        return font, lines
    
    def render_heading(
        self,
        image: Image.Image,
        text: str,
        position: Tuple[int, int],
        max_width: int,
        color: Tuple[int, int, int] = (255, 255, 255),
        font_size: int = 48,
        shadow: bool = True,
        background_pill: bool = False,
        pill_color: Tuple[int, int, int, int] = (0, 0, 0, 120)
    ) -> Image.Image:
        """
        Render heading text with professional styling.
        
        Args:
            image: PIL Image to draw on
            text: Heading text (must render exactly as provided)
            position: (x, y) top-left position
            max_width: Maximum width for text
            color: RGB color tuple
            font_size: Initial font size (auto-scales if needed)
            shadow: Add drop shadow
            background_pill: Add semi-transparent background
            pill_color: RGBA color for background pill
        
        Returns:
            Modified image
        """
        x, y = position
        
        # Auto-scale font to fit
        font, lines = self._auto_scale_font(
            text,
            'montserrat_bold',
            font_size,
            max_width,
            200  # Max height for heading
        )
        
        # Create overlay for transparency effects
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        current_y = y
        
        for line in lines:
            bbox = font.getbbox(line)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Draw background pill if enabled
            if background_pill:
                pill_padding = 20
                pill_rect = [
                    x - pill_padding,
                    current_y - pill_padding // 2,
                    x + text_width + pill_padding,
                    current_y + text_height + pill_padding // 2
                ]
                draw.rounded_rectangle(pill_rect, radius=15, fill=pill_color)
            
            # Draw shadow
            if shadow:
                shadow_offset = 3
                draw.text(
                    (x + shadow_offset, current_y + shadow_offset),
                    line,
                    font=font,
                    fill=(0, 0, 0, 100)
                )
            
            # Draw main text
            draw.text((x, current_y), line, font=font, fill=color + (255,))
            
            current_y += text_height + 10
        
        # Composite overlay onto image
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def render_bullets(
        self,
        image: Image.Image,
        bullet_points: List[str],
        position: Tuple[int, int],
        max_width: int,
        color: Tuple[int, int, int] = (255, 255, 255),
        font_size: int = 24,
        bullet_style: str = '•',
        line_spacing: int = 15,
        shadow: bool = True
    ) -> Image.Image:
        """
        Render bullet point list.
        
        Args:
            image: PIL Image to draw on
            bullet_points: List of bullet text items
            position: (x, y) starting position
            max_width: Maximum width for text
            color: RGB color
            font_size: Font size
            bullet_style: Bullet character ('•', '✓', etc.)
            line_spacing: Space between bullets
            shadow: Add drop shadow
        
        Returns:
            Modified image
        """
        x, y = position
        font = self._get_font('montserrat_regular', font_size)
        
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        current_y = y
        bullet_width = font.getbbox(bullet_style + ' ')[2]
        text_max_width = max_width - bullet_width - 10
        
        for bullet_text in bullet_points:
            # Wrap bullet text
            lines = self._wrap_text(bullet_text, font, text_max_width)
            
            for i, line in enumerate(lines):
                # Draw bullet only on first line
                if i == 0:
                    full_line = f"{bullet_style} {line}"
                    line_x = x
                else:
                    full_line = line
                    line_x = x + bullet_width
                
                # Shadow
                if shadow:
                    draw.text(
                        (line_x + 2, current_y + 2),
                        full_line,
                        font=font,
                        fill=(0, 0, 0, 80)
                    )
                
                # Main text
                draw.text(
                    (line_x, current_y),
                    full_line,
                    font=font,
                    fill=color + (255,)
                )
                
                bbox = font.getbbox(full_line)
                current_y += (bbox[3] - bbox[1]) + 5
            
            current_y += line_spacing
        
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def render_quote(
        self,
        image: Image.Image,
        quote_text: str,
        position: Tuple[int, int],
        max_width: int,
        color: Tuple[int, int, int] = (255, 255, 255),
        font_size: int = 36,
        italic: bool = True,
        quote_marks: bool = True
    ) -> Image.Image:
        """
        Render marketing quote with styling.
        
        Args:
            image: PIL Image to draw on
            quote_text: Quote text
            position: (x, y) position
            max_width: Maximum width
            color: RGB color
            font_size: Font size
            italic: Use italic style (simulated)
            quote_marks: Add quotation marks
        
        Returns:
            Modified image
        """
        if quote_marks:
            quote_text = f'"{quote_text}"'
        
        font, lines = self._auto_scale_font(
            quote_text,
            'poppins_medium',
            font_size,
            max_width,
            300
        )
        
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        x, y = position
        current_y = y
        
        for line in lines:
            # Center align quote
            bbox = font.getbbox(line)
            text_width = bbox[2] - bbox[0]
            centered_x = x + (max_width - text_width) // 2
            
            # Shadow
            draw.text(
                (centered_x + 2, current_y + 2),
                line,
                font=font,
                fill=(0, 0, 0, 100)
            )
            
            # Main text
            draw.text(
                (centered_x, current_y),
                line,
                font=font,
                fill=color + (255,)
            )
            
            current_y += (bbox[3] - bbox[1]) + 8
        
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def render_stat_card(
        self,
        image: Image.Image,
        stat_value: str,
        stat_label: str,
        position: Tuple[int, int],
        width: int,
        height: int,
        accent_color: Tuple[int, int, int] = (255, 107, 107),
        bg_color: Tuple[int, int, int, int] = (0, 0, 0, 140)
    ) -> Image.Image:
        """
        Render statistics card with large number and label.
        
        Args:
            image: PIL Image to draw on
            stat_value: Large stat value (e.g., "92%", "10M+")
            stat_label: Descriptive label
            position: (x, y) position
            width: Card width
            height: Card height
            accent_color: RGB color for stat value
            bg_color: RGBA background color
        
        Returns:
            Modified image
        """
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        x, y = position
        
        # Draw card background
        draw.rounded_rectangle(
            [x, y, x + width, y + height],
            radius=20,
            fill=bg_color
        )
        
        # Render stat value (large)
        value_font = self._get_font('montserrat_bold', 64)
        value_bbox = value_font.getbbox(stat_value)
        value_width = value_bbox[2] - value_bbox[0]
        value_height = value_bbox[3] - value_bbox[1]
        
        value_x = x + (width - value_width) // 2
        value_y = y + height // 3 - value_height // 2
        
        draw.text(
            (value_x, value_y),
            stat_value,
            font=value_font,
            fill=accent_color + (255,)
        )
        
        # Render label (small)
        label_font = self._get_font('montserrat_regular', 18)
        label_lines = self._wrap_text(stat_label, label_font, width - 40)
        
        label_y = y + height * 2 // 3
        
        for line in label_lines:
            bbox = label_font.getbbox(line)
            label_width = bbox[2] - bbox[0]
            label_x = x + (width - label_width) // 2
            
            draw.text(
                (label_x, label_y),
                line,
                font=label_font,
                fill=(255, 255, 255, 255)
            )
            
            label_y += (bbox[3] - bbox[1]) + 5
        
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def measure_text(
        self,
        text: str,
        font_name: str = 'montserrat_regular',
        font_size: int = 24
    ) -> Tuple[int, int]:
        """
        Measure text dimensions.
        
        Args:
            text: Text to measure
            font_name: Font identifier
            font_size: Font size
        
        Returns:
            (width, height) tuple
        """
        font = self._get_font(font_name, font_size)
        bbox = font.getbbox(text)
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])
