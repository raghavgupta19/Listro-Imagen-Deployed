"""
Fashion & Apparel Category Handler
"""

class FashionCategory:
    """
    Handles clothing, accessories, and fashion items
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger fashion category"""
        return [
            'shirt', 't-shirt', 'tshirt', 'jeans', 'pants', 'dress',
            'jacket', 'coat', 'shoes', 'sneakers', 'boots', 'sandals',
            'bag', 'handbag', 'backpack', 'wallet', 'belt', 'watch',
            'jewelry', 'necklace', 'bracelet', 'ring', 'sunglasses',
            'clothing', 'apparel', 'fashion', 'wear'
        ]
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add fashion-specific enhancements
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        enhancements.append("fashion photography style")
        enhancements.append("trendy lifestyle aesthetic")
        enhancements.append("natural lighting")
        enhancements.append("stylish composition")
        
        # Check for model/lifestyle context
        product_lower = attributes.get('product', '').lower()
        if any(word in product_lower for word in ['wear', 'clothing', 'apparel']):
            enhancements.append("lifestyle context")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get fashion category styling hints"""
        return {
            'lighting': 'natural, soft, flattering',
            'composition': 'lifestyle or flat lay depending on item',
            'background': 'neutral tones or lifestyle setting',
            'mood': 'trendy, aspirational, stylish',
            'colors': 'fashion-forward color palette'
        }
