"""
Home & Kitchen Category Handler
"""

class HomeKitchenCategory:
    """
    Handles home goods, kitchen items, and household products
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger home & kitchen category"""
        return [
            'kitchen', 'cookware', 'pot', 'pan', 'knife', 'utensil',
            'plate', 'bowl', 'cup', 'mug', 'glass', 'cutlery',
            'appliance', 'mixer', 'blender', 'toaster', 'kettle',
            'storage', 'container', 'jar', 'bottle', 'organizer',
            'towel', 'bedding', 'pillow', 'curtain', 'decor',
            'furniture', 'chair', 'table', 'lamp', 'home'
        ]
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add home & kitchen specific enhancements
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        enhancements.append("home lifestyle photography")
        enhancements.append("warm inviting atmosphere")
        enhancements.append("practical use context")
        
        # Kitchen-specific
        product_lower = attributes.get('product', '').lower()
        subcategory_lower = attributes.get('subcategory', '').lower()
        
        if any(word in product_lower + subcategory_lower for word in ['kitchen', 'cook', 'food']):
            enhancements.append("culinary setting")
            enhancements.append("fresh ingredients visible")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get home & kitchen category styling hints"""
        return {
            'lighting': 'warm, natural, homey',
            'composition': 'lifestyle in-use or styled setting',
            'background': 'kitchen counter, dining table, or home setting',
            'mood': 'cozy, practical, family-friendly',
            'colors': 'warm neutrals, natural wood tones'
        }
