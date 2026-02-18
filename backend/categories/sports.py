"""
Sports & Fitness Category Handler
"""

class SportsCategory:
    """
    Handles sports equipment, fitness gear, and outdoor products
    """
    
    @staticmethod
    def get_category_keywords():
        """Keywords that trigger sports category"""
        return [
            'sports', 'fitness', 'gym', 'workout', 'exercise',
            'yoga', 'running', 'cycling', 'swimming', 'athletic',
            'dumbbell', 'weights', 'mat', 'ball', 'equipment',
            'shoes', 'sneakers', 'activewear', 'sportswear',
            'outdoor', 'camping', 'hiking', 'backpack', 'tent'
        ]
    
    @staticmethod
    def enhance_prompt(base_prompt, attributes):
        """
        Add sports-specific enhancements
        
        Args:
            base_prompt (str): Base prompt
            attributes (dict): Product attributes
            
        Returns:
            str: Enhanced prompt
        """
        enhancements = []
        
        enhancements.append("dynamic sports photography")
        enhancements.append("energetic active lifestyle")
        enhancements.append("motivational aesthetic")
        enhancements.append("athletic performance context")
        
        return base_prompt + ", " + ", ".join(enhancements)
    
    @staticmethod
    def get_styling_hints():
        """Get sports category styling hints"""
        return {
            'lighting': 'bright, energetic, dramatic',
            'composition': 'action-oriented or athletic setting',
            'background': 'gym, outdoor sports venue, or action background',
            'mood': 'energetic, motivational, powerful',
            'colors': 'bold, vibrant, high-contrast'
        }
