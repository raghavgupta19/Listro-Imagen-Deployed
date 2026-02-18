"""
Default Category Handler
Used when no specific category is matched
"""

class DefaultCategory:
    """
    Default category with generic product handling
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger this category"""
        return []
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add default category-specific enhancements to prompt
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        if attributes.get('subcategory'):
            enhancements.append(f"{attributes['subcategory']} product")
        
        enhancements.append("professional product photography")
        enhancements.append("high quality commercial image")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get category-specific styling hints"""
        return {
            'lighting': 'professional studio lighting',
            'composition': 'centered product focus',
            'background': 'clean background'
        }
