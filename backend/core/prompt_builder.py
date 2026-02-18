"""
Prompt Builder - Constructs optimized prompts for AI image generation
"""

class PromptBuilder:
    """
    Builds structured prompts for different infographic types and categories
    """
    
    def __init__(self):
        self.base_style = "Professional e-commerce product photography, high quality, detailed"
        
    def build_prompt(self, infographic_type, attributes, theme, category=None):
        """
        Build complete prompt for image generation
        
        Args:
            infographic_type (str): Type of infographic (use_cases, key_ingredients, etc.)
            attributes (dict): Product attributes (subcategory, product, quote, etc.)
            theme (dict): Theme settings (gender, environment, background, etc.)
            category (str): Product category for specialized prompts
            
        Returns:
            str: Complete optimized prompt
        """
        prompt_parts = []
        
        # Add base style
        prompt_parts.append(self.base_style)
        
        # Add infographic type specific elements
        prompt_parts.append(self._get_infographic_prompt(infographic_type, attributes))
        
        # Add theme elements
        prompt_parts.append(self._get_theme_prompt(theme))
        
        # Add category specific elements
        if category:
            prompt_parts.append(self._get_category_prompt(category, attributes))
        
        return ", ".join(filter(None, prompt_parts))
    
    def _get_infographic_prompt(self, infographic_type, attributes):
        """Get infographic type specific prompt elements"""
        return ""
    
    def _get_theme_prompt(self, theme):
        """Get theme specific prompt elements"""
        prompt_parts = []
        
        if theme.get('environment'):
            prompt_parts.append(f"in {theme['environment']}")
        
        if theme.get('background_effect'):
            prompt_parts.append(f"with {theme['background_effect']}")
        
        if theme.get('action'):
            prompt_parts.append(f"{theme['action']}")
        
        if theme.get('gender'):
            prompt_parts.append(f"featuring {theme['gender']}")
        
        return ", ".join(filter(None, prompt_parts))
    
    def _get_category_prompt(self, category, attributes):
        """Get category specific prompt elements"""
        return ""
