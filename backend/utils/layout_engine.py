"""
Layout Engine for Infographic Overlay System

Dynamically arranges text, icons, and visual elements based on
content, zone detection, and infographic type.
"""

from typing import Tuple, List, Dict, Optional
from PIL import Image
import logging

from .typography import TypographyEngine
from .icon_manager import IconManager

logger = logging.getLogger(__name__)


class LayoutEngine:
    """
    Handles dynamic layout arrangement for infographic elements.
    """
    
    def __init__(self):
        self.typography = TypographyEngine()
        self.icon_manager = IconManager()
        
        # Layout constants
        self.DEFAULT_PADDING = 40
        self.HEADING_MARGIN = 20
        self.BULLET_SPACING = 15
        self.ICON_SPACING = 15
    
    def arrange_heading_and_bullets(
        self,
        image: Image.Image,
        heading: str,
        bullets: List[str],
        zone_bounds: Tuple[int, int, int, int],
        theme: Dict,
        add_icons: bool = False,
        icon_names: Optional[List[str]] = None
    ) -> Image.Image:
        """
        Arrange heading with bullet list in vertical layout.
        
        Args:
            image: PIL Image to draw on
            heading: Main heading text
            bullets: List of bullet point texts
            zone_bounds: (x1, y1, x2, y2) available zone
            theme: Theme dictionary with colors
            add_icons: Whether to add icons next to bullets
            icon_names: Optional list of icon names for each bullet
        
        Returns:
            Modified image
        """
        x1, y1, x2, y2 = zone_bounds
        zone_width = x2 - x1
        zone_height = y2 - y1
        
        # Apply padding
        content_x = x1 + self.DEFAULT_PADDING
        content_y = y1 + self.DEFAULT_PADDING
        content_width = zone_width - 2 * self.DEFAULT_PADDING
        
        # Get theme colors
        accent_color = theme.get('accent_color', (255, 107, 107))
        text_color = theme.get('text_color', (255, 255, 255))
        
        # Render heading
        heading_size = self._calculate_heading_size(heading, content_width)
        image = self.typography.render_heading(
            image,
            heading,
            (content_x, content_y),
            content_width,
            color=accent_color,
            font_size=heading_size,
            shadow=True,
            background_pill=False
        )
        
        # Calculate heading height
        _, heading_height = self.typography.measure_text(
            heading,
            'montserrat_bold',
            heading_size
        )
        
        # Position for bullets
        bullets_y = content_y + heading_height + self.HEADING_MARGIN + 50

        # Compute remaining space for bullets and choose a font size that actually fills it.
        # Previously this path hard-coded font_size=22, which produced tiny text and lots of unused space.
        remaining_height = max(0, (y2 - self.DEFAULT_PADDING) - bullets_y)
        bullet_font_size = self._fit_bullets_font_size(
            bullets=bullets,
            max_width=content_width,
            max_height=remaining_height,
            font_name='montserrat_regular',
            min_size=18,
            max_size=max(24, int(zone_height * 0.05))  # scale with image; typical 40-70px on 2000px canvas
        )
        bullet_line_spacing = max(10, int(bullet_font_size * 0.55))
        
        # Render bullets with optional icons
        if add_icons and icon_names:
            image = self._render_bullets_with_icons(
                image,
                bullets,
                icon_names,
                (content_x, bullets_y),
                content_width,
                text_color
            )
        else:
            image = self.typography.render_bullets(
                image,
                bullets,
                (content_x, bullets_y),
                content_width,
                color=text_color,
                font_size=bullet_font_size,
                bullet_style='•',
                line_spacing=bullet_line_spacing,
                shadow=True
            )
        
        return image

    def _fit_bullets_font_size(
        self,
        bullets: List[str],
        max_width: int,
        max_height: int,
        font_name: str,
        min_size: int = 18,
        max_size: int = 64
    ) -> int:
        """
        Pick the largest font size that allows the full bullet list to fit inside (max_width, max_height).
        Uses the same wrapping + font metrics as the renderer to avoid mismatch.
        """
        if not bullets or max_width <= 0 or max_height <= 0:
            return max(min_size, min(max_size, 22))

        # Clamp search space
        lo = max(8, min_size)
        hi = max(lo, max_size)

        def fits(size: int) -> bool:
            font = self.typography._get_font(font_name, size)
            # Account for bullet prefix width.
            bullet_prefix = '• '
            prefix_bbox = font.getbbox(bullet_prefix)
            prefix_width = (prefix_bbox[2] - prefix_bbox[0]) + 10
            text_max_width = max(20, max_width - prefix_width)

            # Line height from font metrics (use bbox height; add a small baseline buffer).
            sample_bbox = font.getbbox("Ag")
            line_h = max(1, (sample_bbox[3] - sample_bbox[1])) + 5

            per_bullet_gap = max(6, int(size * 0.35))
            total_h = 0

            for bullet_text in bullets:
                lines = self.typography._wrap_text(str(bullet_text), font, text_max_width)
                total_h += len(lines) * line_h
                total_h += per_bullet_gap
                if total_h > max_height:
                    return False

            return total_h <= max_height

        # Binary search for maximum fitting size.
        best = lo
        while lo <= hi:
            mid = (lo + hi) // 2
            if fits(mid):
                best = mid
                lo = mid + 1
            else:
                hi = mid - 1

        return best
    
    def arrange_stat_cards(
        self,
        image: Image.Image,
        stats: List[Dict[str, str]],
        zone_bounds: Tuple[int, int, int, int],
        theme: Dict,
        layout: str = 'vertical'
    ) -> Image.Image:
        """
        Arrange multiple stat cards.
        
        Args:
            image: PIL Image to draw on
            stats: List of dicts with 'value' and 'label' keys
            zone_bounds: (x1, y1, x2, y2) available zone
            theme: Theme dictionary
            layout: 'vertical' or 'horizontal'
        
        Returns:
            Modified image
        """
        x1, y1, x2, y2 = zone_bounds
        zone_width = x2 - x1
        zone_height = y2 - y1
        
        accent_color = theme.get('accent_color', (255, 107, 107))
        
        if layout == 'vertical':
            card_width = min(300, zone_width - 2 * self.DEFAULT_PADDING)
            card_height = 140
            spacing = 20
            
            current_y = y1 + self.DEFAULT_PADDING
            card_x = x1 + (zone_width - card_width) // 2
            
            for stat in stats:
                if current_y + card_height > y2 - self.DEFAULT_PADDING:
                    break
                
                image = self.typography.render_stat_card(
                    image,
                    stat['value'],
                    stat['label'],
                    (card_x, current_y),
                    card_width,
                    card_height,
                    accent_color=accent_color
                )
                
                current_y += card_height + spacing
        else:
            # Horizontal layout
            num_cards = len(stats)
            card_width = (zone_width - (num_cards + 1) * self.DEFAULT_PADDING) // num_cards
            card_height = 140
            
            current_x = x1 + self.DEFAULT_PADDING
            card_y = y1 + (zone_height - card_height) // 2
            
            for stat in stats:
                if current_x + card_width > x2 - self.DEFAULT_PADDING:
                    break
                
                image = self.typography.render_stat_card(
                    image,
                    stat['value'],
                    stat['label'],
                    (current_x, card_y),
                    card_width,
                    card_height,
                    accent_color=accent_color
                )
                
                current_x += card_width + self.DEFAULT_PADDING
        
        return image
    
    def arrange_quote_centered(
        self,
        image: Image.Image,
        quote_text: str,
        author: Optional[str],
        zone_bounds: Tuple[int, int, int, int],
        theme: Dict
    ) -> Image.Image:
        """
        Arrange quote as plain text without any box - minimal clean style.
        
        Args:
            image: PIL Image to draw on
            quote_text: Quote text
            author: Optional author name (won't render if None)
            zone_bounds: (x1, y1, x2, y2) available zone
            theme: Theme dictionary
        
        Returns:
            Modified image
        """
        from PIL import ImageDraw
        
        x1, y1, x2, y2 = zone_bounds
        zone_width = x2 - x1
        zone_height = y2 - y1
        
        text_color = theme.get('text_color', (255, 255, 255))
        accent_color = theme.get('accent_color', (255, 107, 107))
        
        # NO BOX - just render text directly on image
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Content area - use most of the zone width
        padding = 60
        content_x = x1 + padding
        content_width = zone_width - (2 * padding)
        content_y = y1 + int(zone_height * 0.4)  # Center vertically
        
        # Render quote text WITHOUT quotation marks
        img_height = image.size[1]
        font_size = max(42, int(img_height * 0.045))  # Larger for visibility
        
        font = self.typography._get_font('montserrat_medium', font_size)
        
        # Word wrap the quote to 1-2 lines
        words = quote_text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            if bbox[2] - bbox[0] <= content_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw each line centered - NO BOX
        line_y = content_y
        line_height = font.size + 12
        
        for line in lines:
            bbox = font.getbbox(line)
            text_width = bbox[2] - bbox[0]
            text_x = x1 + (zone_width - text_width) // 2
            
            # Strong shadow for readability (no box means we need good contrast)
            draw.text(
                (text_x + 3, line_y + 3),
                line,
                font=font,
                fill=(0, 0, 0, 200)
            )
            
            # Main text
            draw.text(
                (text_x, line_y),
                line,
                font=font,
                fill=text_color + (255,)
            )
            
            line_y += line_height
        
        # Only render author if provided and not None
        if author:
            author_y = line_y + 25
            author_text = f"— {author}"
            
            font_size_author = max(22, int(img_height * 0.022))
            font_author = self.typography._get_font('poppins_regular', font_size_author)
            bbox = font_author.getbbox(author_text)
            author_width = bbox[2] - bbox[0]
            
            # Center author
            author_x = x1 + (zone_width - author_width) // 2
            
            # Shadow
            draw.text(
                (author_x + 2, author_y + 2),
                author_text,
                font=font_author,
                fill=(0, 0, 0, 180)
            )
            
            # Author in accent color
            draw.text(
                (author_x, author_y),
                author_text,
                font=font_author,
                fill=accent_color + (255,)
            )
        
        # Composite overlay onto image
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        return image.convert('RGB')
    
    def arrange_comparison_split(
        self,
        image: Image.Image,
        left_data: Dict,
        right_data: Dict,
        zone_bounds: Tuple[int, int, int, int],
        theme: Dict
    ) -> Image.Image:
        """
        Arrange two-column comparison layout.
        
        Args:
            image: PIL Image to draw on
            left_data: Dict with 'title' and 'points' keys
            right_data: Dict with 'title' and 'points' keys
            zone_bounds: (x1, y1, x2, y2) available zone
            theme: Theme dictionary
        
        Returns:
            Modified image
        """
        x1, y1, x2, y2 = zone_bounds
        zone_width = x2 - x1
        zone_height = y2 - y1
        
        # Split zone in half
        mid_x = x1 + zone_width // 2
        
        left_zone = (x1, y1, mid_x - 10, y2)
        right_zone = (mid_x + 10, y1, x2, y2)
        
        text_color = theme.get('text_color', (255, 255, 255))
        accent_color = theme.get('accent_color', (255, 107, 107))
        
        # Render left side
        image = self.arrange_heading_and_bullets(
            image,
            left_data.get('title', 'Before'),
            left_data.get('points', []),
            left_zone,
            theme,
            add_icons=False
        )
        
        # Render right side
        image = self.arrange_heading_and_bullets(
            image,
            right_data.get('title', 'After'),
            right_data.get('points', []),
            right_zone,
            theme,
            add_icons=False
        )
        
        # Draw vertical separator line
        from PIL import ImageDraw
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        draw.line(
            [(mid_x, y1 + 40), (mid_x, y2 - 40)],
            fill=accent_color + (150,),
            width=3
        )
        
        image = image.convert('RGBA')
        image = Image.alpha_composite(image, overlay)
        image = image.convert('RGB')
        
        return image
    
    def _render_bullets_with_icons(
        self,
        image: Image.Image,
        bullets: List[str],
        icon_names: List[str],
        position: Tuple[int, int],
        max_width: int,
        color: Tuple[int, int, int]
    ) -> Image.Image:
        """
        Render bullets with icons on the left.
        
        Args:
            image: PIL Image to draw on
            bullets: List of bullet texts
            icon_names: List of icon names
            position: (x, y) starting position
            max_width: Maximum width
            color: Text color RGB
        
        Returns:
            Modified image
        """
        x, y = position
        current_y = y
        
        icon_size = 32
        badge_size = 48
        text_offset = badge_size + self.ICON_SPACING
        text_width = max_width - text_offset
        
        for i, bullet_text in enumerate(bullets):
            # Get icon name
            icon_name = icon_names[i] if i < len(icon_names) else 'checkmark'
            
            # Render icon badge
            icon_x = x + badge_size // 2
            icon_y = current_y + badge_size // 2
            
            image = self.icon_manager.render_icon_with_badge(
                image,
                icon_name,
                (icon_x, icon_y),
                icon_size=icon_size,
                badge_size=badge_size,
                badge_color=(255, 255, 255, 180),
                icon_color=None
            )
            
            # Render text
            text_y = current_y + 8
            
            font = self.typography._get_font('montserrat_regular', 20)
            lines = self.typography._wrap_text(bullet_text, font, text_width)
            
            from PIL import ImageDraw
            overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            line_y = text_y
            for line in lines:
                # Shadow
                draw.text(
                    (x + text_offset + 2, line_y + 2),
                    line,
                    font=font,
                    fill=(0, 0, 0, 80)
                )
                
                # Main text
                draw.text(
                    (x + text_offset, line_y),
                    line,
                    font=font,
                    fill=color + (255,)
                )
                
                bbox = font.getbbox(line)
                line_y += (bbox[3] - bbox[1]) + 5
            
            image = image.convert('RGBA')
            image = Image.alpha_composite(image, overlay)
            image = image.convert('RGB')
            
            current_y += max(badge_size, line_y - text_y) + self.BULLET_SPACING
        
        return image
    
    def _calculate_heading_size(self, heading: str, max_width: int) -> int:
        """
        Calculate appropriate heading font size based on text length.
        
        Args:
            heading: Heading text
            max_width: Maximum width
        
        Returns:
            Font size in pixels
        """
        text_length = len(heading)
        
        if text_length < 20:
            return 48
        elif text_length < 40:
            return 42
        elif text_length < 60:
            return 36
        else:
            return 32
