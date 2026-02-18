"""
Electronics Category Handler
"""

class ElectronicsCategory:
    """
    Handles electronics, gadgets, and tech products
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger electronics category"""
        return [
            'phone', 'laptop', 'tablet', 'headphone', 'earbuds',
            'speaker', 'camera', 'charger', 'cable', 'adapter',
            'smartwatch', 'fitness tracker', 'gaming', 'console',
            'keyboard', 'mouse', 'monitor', 'tv', 'electronics'
        ]
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add electronics-specific enhancements
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        enhancements.append("modern tech product photography")
        enhancements.append("sleek minimalist design")
        enhancements.append("sharp focus on details")
        enhancements.append("premium tech aesthetic")
        enhancements.append("studio lighting with subtle reflections")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get electronics category styling hints"""
        return {
            'lighting': 'crisp studio lighting with controlled reflections',
            'composition': 'minimal, modern, tech-focused',
            'background': 'dark gradient or pure white',
            'mood': 'cutting-edge, innovative, premium',
            'colors': 'blacks, silvers, deep blues, accent colors'
        }
