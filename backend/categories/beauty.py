"""
Beauty & Personal Care Category Handler
"""

class BeautyCategory:
    """
    Handles beauty, cosmetics, skincare, and personal care products
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger beauty category"""
        return [
            'face wash', 'cream', 'lotion', 'serum', 'moisturizer',
            'shampoo', 'conditioner', 'soap', 'cosmetic', 'makeup',
            'lipstick', 'foundation', 'perfume', 'skincare', 'beauty',
            'facial', 'cleanser', 'toner', 'mask', 'scrub'
        ]
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add beauty-specific enhancements
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        enhancements.append("luxurious beauty product photography")
        enhancements.append("soft diffused lighting")
        enhancements.append("premium aesthetic")
        enhancements.append("elegant composition")
        
        # Add natural ingredients emphasis if mentioned
        if attributes.get('key_ingredients'):
            ingredients_lower = attributes['key_ingredients'].lower()
            if any(word in ingredients_lower for word in ['natural', 'organic', 'herbal']):
                enhancements.append("natural botanical elements")
                enhancements.append("organic aesthetic")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get beauty category styling hints"""
        return {
            'lighting': 'soft, diffused, flattering light',
            'composition': 'elegant product placement with botanical accents',
            'background': 'clean white or pastel tones',
            'mood': 'luxurious, spa-like, premium',
            'colors': 'soft pastels, whites, golds'
        }
