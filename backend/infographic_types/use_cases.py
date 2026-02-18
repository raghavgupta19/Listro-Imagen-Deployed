"""
Use Cases Infographic Generator
Creates lifestyle and use case focused product images
"""

from typing import Dict, List
from PIL import Image
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.prompt_builder import PromptBuilder
from core.overlay_engine import OverlayEngine
from core.ai_engine import AIEngine


class UseCasesGenerator:
    """
    Generates use case/lifestyle infographics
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
        Generate use case infographic
        
        Args:
            attributes: Product attributes
            theme: Theme configuration
            input_images: Base product images
            inspirational_images: Inspirational reference images
            inspirational_tags: Additional tags from user
            image_specs: Image specifications (dimensions, size, dpi)
            
        Returns:
            Dictionary with generated image and metadata
        """
        # Build prompt
        prompt_data = self.prompt_builder.build_prompt(
            infographic_type="use_cases",
            attributes=attributes,
            theme=theme,
            category=self._get_category(attributes)
        )
        
        # Add inspirational tags if provided
        if inspirational_tags:
            prompt_data['prompt'] += f", {inspirational_tags}"
        
        # Enhance prompt for lifestyle/use case
        prompt_data['prompt'] += ", lifestyle photography, real-world application, practical use"
        
        # Get image specs
        width = image_specs.get('width', 1000) if image_specs else 1000
        height = image_specs.get('height', 1000) if image_specs else 1000
        
        # Generate base image with AI
        ai_result = await self.ai_engine.generate_image(
            prompt=prompt_data['prompt'],
            negative_prompt=prompt_data['negative_prompt'],
            input_images=input_images,
            inspirational_images=inspirational_images,
            width=width,
            height=height
        )
        
        # TODO: Decode base64 image from ai_result
        # base_image = decode_base64_to_image(ai_result['image'])
        
        # For now, create placeholder
        base_image = Image.new('RGB', (width, height), color=(240, 240, 240))
        
        # Add text overlays
        if attributes.get('use_case'):
            base_image = self.overlay_engine.add_text_overlay(
                base_image,
                text=f"Perfect for: {attributes['use_case']}",
                position=(50, height - 150),
                font_size=36,
                font_color=theme.get('font_color', '#000000'),
                background=True
            )
        
        # Add product name
        if attributes.get('product'):
            base_image = self.overlay_engine.add_badge(
                base_image,
                badge_text=attributes['product'],
                position="top-right",
                badge_color=theme.get('font_color', '#00d9ff')
            )
        
        # Convert to base64
        result_image = self.overlay_engine.image_to_base64(base_image)
        
        return {
            "success": True,
            "image": result_image,
            "type": "use_cases",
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
        # Simple logic - can be enhanced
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
