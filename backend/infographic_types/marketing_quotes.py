"""
Marketing Quotes Infographic Generator
Creates promotional images with marketing messages and quotes
"""

from typing import Dict, List
from PIL import Image
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.prompt_builder import PromptBuilder
from core.overlay_engine import OverlayEngine
from core.ai_engine import AIEngine


class MarketingQuotesGenerator:
    """
    Generates marketing quotes infographics
    """
    
    def __init__(self, ai_engine: AIEngine, prompt_builder: PromptBuilder, overlay_engine: OverlayEngine):
        self.ai_engine = ai_engine
        self.prompt_builder = prompt_builder
        self.overlay_engine = overlay_engine
        
    async def generate(
        self,
        attributes: Dict,
        theme: Dict,
        input_images: List[str] = None,
        inspirational_images: List[str] = None,
        inspirational_tags: str = "",
        image_specs: Dict = None
    ) -> Dict:
        """
        Generate marketing quotes infographic
        
        Args:
            attributes: Product attributes
            theme: Theme configuration
            input_images: Base product images
            inspirational_images: Inspirational reference images
            inspirational_tags: Additional tags from user
            image_specs: Image specifications
            
        Returns:
            Dictionary with generated image and metadata
        """
        # Build prompt
        prompt_data = self.prompt_builder.build_prompt(
            infographic_type="marketing_quotes",
            attributes=attributes,
            theme=theme,
            category=self._get_category(attributes)
        )
        
        # Add inspirational tags
        if inspirational_tags:
            prompt_data['prompt'] += f", {inspirational_tags}"
        
        # Enhance for marketing/advertising
        prompt_data['prompt'] += ", advertising photography, promotional style, eye-catching, professional marketing"
        
        # Get specs
        width = image_specs.get('width', 1000) if image_specs else 1000
        height = image_specs.get('height', 1000) if image_specs else 1000
        
        # Generate base image
        ai_result = await self.ai_engine.generate_image(
            prompt=prompt_data['prompt'],
            negative_prompt=prompt_data['negative_prompt'],
            input_images=input_images,
            inspirational_images=inspirational_images,
            width=width,
            height=height
        )
        
        # Placeholder
        base_image = Image.new('RGB', (width, height), color=(240, 240, 240))
        
        # Add marketing quote overlay
        if attributes.get('quote'):
            quote = attributes['quote']
            
            # Add quote in quotation marks
            quote_text = f'"{quote}"'
            
            # Center the quote
            base_image = self.overlay_engine.add_text_overlay(
                base_image,
                text=quote_text,
                position=None,  # Center
                font_size=42,
                font_color=theme.get('font_color', '#000000'),
                background=True
            )
        
        # Add product name as badge
        if attributes.get('product'):
            base_image = self.overlay_engine.add_badge(
                base_image,
                badge_text=attributes['product'].upper(),
                position="bottom-right",
                badge_color=theme.get('font_color', '#00d9ff')
            )
        
        # Convert to base64
        result_image = self.overlay_engine.image_to_base64(base_image)
        
        return {
            "success": True,
            "image": result_image,
            "type": "marketing_quotes",
            "prompt_used": prompt_data['prompt'],
            "metadata": {
                "width": width,
                "height": height,
                "attributes": attributes,
                "theme": theme
            }
        }
    
    def _get_category(self, attributes: Dict) -> str:
        """Extract category from attributes"""
        subcategory = attributes.get('subcategory', '').lower()
        
        if 'beauty' in subcategory or 'cosmetic' in subcategory:
            return 'beauty'
        elif 'electronic' in subcategory or 'gadget' in subcategory:
            return 'electronics'
        elif 'fashion' in subcategory or 'clothing' in subcategory:
            return 'fashion'
        elif 'kitchen' in subcategory or 'home' in subcategory:
            return 'home_kitchen'
        elif 'sport' in subcategory or 'fitness' in subcategory:
            return 'sports'
        
        return 'default'
