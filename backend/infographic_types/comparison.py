"""
Comparison Infographic Generator
Creates before/after or side-by-side comparison images
"""

from typing import Dict, List
from PIL import Image
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.prompt_builder import PromptBuilder
from core.overlay_engine import OverlayEngine
from core.ai_engine import AIEngine
# from core.utils import merge_images_horizontal  # TODO: implement this function


class ComparisonGenerator:
    """
    Generates comparison infographics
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
        Generate comparison infographic
        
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
            infographic_type="comparison",
            attributes=attributes,
            theme=theme,
            category=self._get_category(attributes)
        )
        
        # Add inspirational tags
        if inspirational_tags:
            prompt_data['prompt'] += f", {inspirational_tags}"
        
        # Enhance for comparison
        prompt_data['prompt'] += ", before and after comparison, side-by-side view, split screen effect"
        
        # Get specs
        width = image_specs.get('width', 1000) if image_specs else 1000
        height = image_specs.get('height', 1000) if image_specs else 1000
        
        # For comparison, we might want to generate two images and merge them
        # or generate a single comparison image
        
        # Generate base image with comparison style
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
        
        # Add "BEFORE" and "AFTER" or "VS" badges
        base_image = self.overlay_engine.add_badge(
            base_image,
            badge_text="BEFORE",
            position="top-left",
            badge_color="#f59e0b",
            text_color="#ffffff"
        )
        
        base_image = self.overlay_engine.add_badge(
            base_image,
            badge_text="AFTER",
            position="top-right",
            badge_color="#10b981",
            text_color="#ffffff"
        )
        
        # Add benefits as comparison points
        if attributes.get('benefits'):
            base_image = self.overlay_engine.add_text_overlay(
                base_image,
                text=f"✓ {attributes['benefits']}",
                position=(50, height - 150),
                font_size=32,
                font_color=theme.get('font_color', '#000000'),
                background=True
            )
        
        # Convert to base64
        result_image = self.overlay_engine.image_to_base64(base_image)
        
        return {
            "success": True,
            "image": result_image,
            "type": "comparison",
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
