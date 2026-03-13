"""
Infographic Type Renderers

Implements 5 distinct infographic rendering styles with intelligent positioning:
1. Use Cases / Benefits
2. Key Ingredients / USP
3. Relevance / Statistics / Product in Action
4. Marketing Quotes
5. Comparison

Key Features:
- Intelligent zone detection (avoids product/background objects)
- Dynamic color selection based on background
- Auto-scaling text based on length and available space
"""

from typing import Dict, List, Optional, Tuple
from PIL import Image
import logging
import numpy as np

from .layout_engine import LayoutEngine
from .zone_detector import ZoneDetector
from .color_analyzer import ColorAnalyzer

logger = logging.getLogger(__name__)


class InfographicRenderer:
    """
    Base class for infographic renderers with intelligent positioning and colors.
    """
    
    def __init__(self):
        self.layout_engine = LayoutEngine()
        self.zone_detector = ZoneDetector()
        self.color_analyzer = ColorAnalyzer()
    
    def _get_safe_zone_with_colors(
        self,
        image: Image.Image,
        preferred_zone: Optional[str] = None
    ) -> Tuple[Tuple[int, int, int, int], Dict]:
        """
        Get safe zone for overlay placement AND analyze colors intelligently.
        
        Args:
            image: PIL Image
            preferred_zone: Optional zone hint from Gemini
        
        Returns:
            Tuple of ((x1, y1, x2, y2), color_analysis_dict)
        """
        import numpy as np
        
        img_array = np.array(image)
        
        # Detect best zone (avoids cluttered areas)
        zone_bounds = self.zone_detector.detect_best_text_zone(
            img_array,
            preferred_zone
        )
        
        safe_bounds = self.zone_detector.detect_safe_region(
            img_array,
            zone_bounds,
            padding=40
        )
        
        # Analyze colors in this zone for intelligent text color selection
        color_analysis = self.color_analyzer.analyze_zone_colors(
            img_array,
            safe_bounds
        )
        
        logger.info(f"🎨 Zone analysis: brightness={color_analysis['background_brightness']:.1f}, "
                   f"dark_bg={color_analysis['is_dark_background']}, "
                   f"contrast={color_analysis['contrast_ratio']:.2f}")
        
        return safe_bounds, color_analysis


class UseCasesRenderer(InfographicRenderer):
    """
    Renderer for Use Cases / Benefits infographics.
    
    Layout:
    - Heading: "Use Cases" or "Benefits"
    - Bullet list of use cases
    - Optional icons for each use case
    """
    
    def render(
        self,
        image: Image.Image,
        overlay_data: Dict,
        theme: Dict,
        image_specs: Dict
    ) -> Image.Image:
        """
        Render use cases infographic.
        
        Args:
            image: Base PIL Image (clean from Gemini)
            overlay_data: Dict with 'heading' and 'use_cases' keys
            theme: Theme dictionary with colors
            image_specs: Image specifications
        
        Returns:
            Final rendered image
        """
        logger.info("Rendering Use Cases infographic")
        
        # INTELLIGENT MODE: Always auto-detect best zone (ignore any hints)
        # The zone detector will analyze the image and find the least cluttered area
        preferred_zone = None  # Force intelligent detection
        
        # Get safe zone AND analyze colors intelligently
        zone_bounds, color_analysis = self._get_safe_zone_with_colors(image, preferred_zone)
        
        # Override theme colors with intelligent color selection
        intelligent_theme = theme.copy()
        intelligent_theme['text_color'] = color_analysis['text_color']
        intelligent_theme['accent_color'] = color_analysis['accent_color']
        
        logger.info(f"🎨 Using intelligent colors: text={color_analysis['text_color']}, accent={color_analysis['accent_color']}")
        
        # Extract data
        heading = overlay_data.get('heading', 'Use Cases')
        use_cases = overlay_data.get('use_cases', [])
        
        if not use_cases:
            logger.warning("No use cases provided")
            return image
        
        # Check if icons are provided
        icons = overlay_data.get('icons')
        add_icons = icons is not None and len(icons) > 0
        
        # Render layout with intelligent theme
        image = self.layout_engine.arrange_heading_and_bullets(
            image,
            heading,
            use_cases,
            zone_bounds,
            intelligent_theme,
            add_icons=add_icons,
            icon_names=icons if add_icons else None
        )
        
        return image


class KeyIngredientsRenderer(InfographicRenderer):
    """
    Renderer for Key Ingredients / USP infographics.
    
    Layout:
    - Ingredient name as heading
    - Benefits as bullet points
    - Circular icon badge for each ingredient
    """
    
    def render(
        self,
        image: Image.Image,
        overlay_data: Dict,
        theme: Dict,
        image_specs: Dict
    ) -> Image.Image:
        """
        Render key ingredients infographic.
        
        Args:
            image: Base PIL Image
            overlay_data: Dict with 'heading' and 'ingredients' keys
            theme: Theme dictionary
            image_specs: Image specifications
        
        Returns:
            Final rendered image
        """
        logger.info("Rendering Key Ingredients infographic")
        
        # INTELLIGENT MODE: Always auto-detect best zone
        zone_bounds, color_analysis = self._get_safe_zone_with_colors(image, None)
        
        # Override theme colors with intelligent color selection
        intelligent_theme = theme.copy()
        intelligent_theme['text_color'] = color_analysis['text_color']
        intelligent_theme['accent_color'] = color_analysis['accent_color']
        
        # Extract data
        heading = overlay_data.get('heading', 'Key Ingredients')
        ingredients = overlay_data.get('ingredients', [])
        
        if not ingredients:
            logger.warning("No ingredients provided")
            return image
        
        # Determine rendering mode based on structure
        # Mode 1: Simple list (all ingredients have empty benefits)
        # Mode 2: Grouped ingredients with benefits
        
        has_benefits = False
        if ingredients and isinstance(ingredients[0], dict):
            has_benefits = any(
                isinstance(ing.get('benefits', []), list) and len(ing.get('benefits', [])) > 0 
                for ing in ingredients
            )
        
        if not has_benefits:
            # SIMPLE LIST MODE - Render all ingredient names as bullets
            logger.info(f"📋 Simple list mode: {len(ingredients)} ingredients")
            
            if isinstance(ingredients[0], str):
                ingredient_list = ingredients
                icons = overlay_data.get('icons', ['leaf'] * len(ingredients))
            else:
                # Extract names from dict structure
                ingredient_list = [ing.get('name', str(ing)) for ing in ingredients]
                icons = [ing.get('icon', 'leaf') if isinstance(ing, dict) else 'leaf' 
                         for ing in ingredients]
            
            # Render all ingredients as a bullet list with icons
            image = self.layout_engine.arrange_heading_and_bullets(
                image,
                heading,
                ingredient_list,
                zone_bounds,
                intelligent_theme,
                add_icons=True,
                icon_names=icons
            )
        else:
            # GROUPED MODE - Render ingredients with their benefits
            logger.info(f"📋 Grouped mode: {len(ingredients)} ingredient groups with benefits")
            
            # For now, flatten to a simple list (can be enhanced later)
            # Format: "INGREDIENT_NAME: benefit1, benefit2"
            ingredient_list = []
            icons = []
            
            for ing in ingredients:
                if isinstance(ing, dict):
                    name = ing.get('name', '')
                    benefits = ing.get('benefits', [])
                    icon = ing.get('icon', 'leaf')
                    
                    if name:
                        if benefits:
                            # Add name with benefits as sub-text
                            ingredient_list.append(name)
                            icons.append(icon)
                            # Add benefits as additional bullets (indented visually by layout)
                            for benefit in benefits:
                                ingredient_list.append(f"  {benefit}")
                                icons.append('sparkle')  # Different icon for benefits
                        else:
                            ingredient_list.append(name)
                            icons.append(icon)
            
            # Render with icons
            image = self.layout_engine.arrange_heading_and_bullets(
                image,
                heading,
                ingredient_list,
                zone_bounds,
                intelligent_theme,
                add_icons=True,
                icon_names=icons
            )
        
        return image


class StatisticsRenderer(InfographicRenderer):
    """
    Renderer for Relevance / Statistics / Product in Action.
    
    Layout:
    - Multiple stat cards with large numbers
    - Descriptive labels
    - Optional heading
    """
    
    def render(
        self,
        image: Image.Image,
        overlay_data: Dict,
        theme: Dict,
        image_specs: Dict
    ) -> Image.Image:
        """
        Render statistics infographic.
        
        Args:
            image: Base PIL Image
            overlay_data: Dict with 'stats' key (list of value/label dicts)
            theme: Theme dictionary
            image_specs: Image specifications
        
        Returns:
            Final rendered image
        """
        logger.info("Rendering Statistics infographic")
        
        # INTELLIGENT MODE: Always auto-detect best zone
        zone_bounds, color_analysis = self._get_safe_zone_with_colors(image, None)
        
        # Override theme colors with intelligent color selection
        intelligent_theme = theme.copy()
        intelligent_theme['text_color'] = color_analysis['text_color']
        intelligent_theme['accent_color'] = color_analysis['accent_color']
        
        # Extract stats
        stats = overlay_data.get('stats', [])
        heading = overlay_data.get('heading')
        
        if not stats:
            logger.warning("No statistics provided")
            return image
        
        # If heading is provided, render it first and adjust zone
        if heading:
            x1, y1, x2, y2 = zone_bounds
            zone_width = x2 - x1
            
            image = self.layout_engine.typography.render_heading(
                image,
                heading,
                (x1 + 40, y1 + 40),
                zone_width - 80,
                color=theme.get('accent_color', (255, 107, 107)),
                font_size=42,
                shadow=True
            )
            
            # Adjust zone for stats
            zone_bounds = (x1, y1 + 120, x2, y2)
        
        # Determine layout orientation
        layout_style = overlay_data.get('layout', 'vertical')
        
        # Render stat cards with intelligent theme
        image = self.layout_engine.arrange_stat_cards(
            image,
            stats,
            zone_bounds,
            intelligent_theme,
            layout=layout_style
        )
        
        return image


class MarketingQuoteRenderer(InfographicRenderer):
    """
    Renderer for Marketing Quotes.
    
    Layout:
    - Large centered quote
    - Optional author attribution
    - Elegant typography
    """
    
    def render(
        self,
        image: Image.Image,
        overlay_data: Dict,
        theme: Dict,
        image_specs: Dict
    ) -> Image.Image:
        """
        Render marketing quote infographic with clean, minimal styling.
        
        Args:
            image: Base PIL Image
            overlay_data: Dict with 'quote' and optional 'author' keys
            theme: Theme dictionary
            image_specs: Image specifications
        
        Returns:
            Final rendered image
        """
        logger.info("Rendering Marketing Quote infographic")
        
        # INTELLIGENT MODE: Always auto-detect best zone
        zone_bounds, color_analysis = self._get_safe_zone_with_colors(image, None)
        
        # Override theme colors with intelligent color selection
        intelligent_theme = theme.copy()
        intelligent_theme['text_color'] = color_analysis['text_color']
        intelligent_theme['accent_color'] = color_analysis['accent_color']
        
        # Extract quote data
        quote_text = overlay_data.get('quote', '')
        author = overlay_data.get('author', '').strip()
        
        if not quote_text:
            logger.warning("No quote text provided")
            return image
        
        # Don't show author if it's empty or a placeholder
        if author and author.lower() in ['verified customer', 'customer', 'user', 'n/a', 'none', '']:
            author = None  # Treat as no author
        
        # Render quote with clean style (no heavy dark overlay) using intelligent theme
        image = self.layout_engine.arrange_quote_centered(
            image,
            quote_text,
            author,
            zone_bounds,
            intelligent_theme
        )
        
        return image


class ComparisonRenderer(InfographicRenderer):
    """
    Renderer for Comparison infographics.
    
    Layout:
    - Split screen (Before/After, With/Without, etc.)
    - Two columns with headings and bullet points
    - Vertical separator line
    """
    
    def render(
        self,
        image: Image.Image,
        overlay_data: Dict,
        theme: Dict,
        image_specs: Dict
    ) -> Image.Image:
        """
        Render comparison infographic.
        
        Args:
            image: Base PIL Image
            overlay_data: Dict with 'left' and 'right' comparison data
            theme: Theme dictionary
            image_specs: Image specifications
        
        Returns:
            Final rendered image
        """
        logger.info("Rendering Comparison infographic")
        
        # INTELLIGENT MODE: Always auto-detect best zone
        zone_bounds, color_analysis = self._get_safe_zone_with_colors(image, None)
        
        # Override theme colors with intelligent color selection
        intelligent_theme = theme.copy()
        intelligent_theme['text_color'] = color_analysis['text_color']
        intelligent_theme['accent_color'] = color_analysis['accent_color']
        
        # Extract comparison data
        left_data = overlay_data.get('left', {})
        right_data = overlay_data.get('right', {})
        
        if not left_data or not right_data:
            logger.warning("Incomplete comparison data")
            return image
        
        # Render split comparison with intelligent theme
        image = self.layout_engine.arrange_comparison_split(
            image,
            left_data,
            right_data,
            zone_bounds,
            intelligent_theme
        )
        
        return image


# Renderer registry
INFOGRAPHIC_RENDERERS = {
    'use_cases': UseCasesRenderer(),
    'benefits': UseCasesRenderer(),
    'key_ingredients': KeyIngredientsRenderer(),
    'ingredients': KeyIngredientsRenderer(),
    'usp': KeyIngredientsRenderer(),
    'statistics': StatisticsRenderer(),
    'stats': StatisticsRenderer(),
    'relevance': StatisticsRenderer(),
    'product_in_action': StatisticsRenderer(),
    # Accept both singular/plural for backward/forward compatibility
    'marketing_quote': MarketingQuoteRenderer(),
    'marketing_quotes': MarketingQuoteRenderer(),
    'quote': MarketingQuoteRenderer(),
    'comparison': ComparisonRenderer(),
    'compare': ComparisonRenderer(),
    'before_after': ComparisonRenderer(),
}


def render_infographic(
    image: Image.Image,
    infographic_type: str,
    overlay_data: Dict,
    theme: Dict,
    image_specs: Dict
) -> Image.Image:
    """
    Main entry point for rendering infographics.
    
    Args:
        image: Base PIL Image (clean from Gemini)
        infographic_type: Type of infographic to render
        overlay_data: Data for the infographic
        theme: Theme dictionary with colors
        image_specs: Image specifications
    
    Returns:
        Final rendered image with overlay
    """
    infographic_type = infographic_type.lower()
    
    if infographic_type not in INFOGRAPHIC_RENDERERS:
        logger.error(f"Unknown infographic type: {infographic_type}")
        logger.info(f"Available types: {list(INFOGRAPHIC_RENDERERS.keys())}")
        return image
    
    renderer = INFOGRAPHIC_RENDERERS[infographic_type]
    
    try:
        return renderer.render(image, overlay_data, theme, image_specs)
    except Exception as e:
        logger.error(f"Error rendering infographic: {e}", exc_info=True)
        return image
