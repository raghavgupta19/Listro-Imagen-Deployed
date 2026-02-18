"""
Overlay Renderer - Main API Entry Point

Production-grade infographic overlay system with OpenCV enhancements.
This is the main entry point that orchestrates all components.

Key Features:
- Gemini generates clean scene (NO TEXT)
- Backend renders ALL text with Pillow (zero spelling errors)
- Dynamic zone detection for optimal placement
- 5 infographic types supported
- OpenCV effects: gradient, blur, vignette
"""

import cv2
import numpy as np
from PIL import Image
from typing import Dict, Optional, Union, Tuple
import logging

from .infographic_types import render_infographic
from .zone_detector import ZoneDetector

logger = logging.getLogger(__name__)


class OverlayRenderer:
    """
    Main overlay rendering engine with OpenCV enhancements.
    """
    
    def __init__(self):
        self.zone_detector = ZoneDetector()
    
    def apply_infographic_overlay(
        self,
        base_image: Union[Image.Image, np.ndarray, str],
        overlay_type: str,
        overlay_data: Dict,
        theme: Optional[Dict] = None,
        image_specs: Optional[Dict] = None,
        effects: Optional[Dict] = None
    ) -> Image.Image:
        """
        Apply infographic overlay to base image.
        
        CRITICAL: Base image must be clean (no text from Gemini).
        All text rendering is done here with Pillow.
        
        Args:
            base_image: PIL Image, numpy array, or path to image file
            overlay_type: Type of infographic ('use_cases', 'key_ingredients', 
                         'statistics', 'marketing_quote', 'comparison')
            overlay_data: Data for the overlay (structure depends on type)
            theme: Optional theme dict with colors:
                   {'accent_color': (R, G, B), 'text_color': (R, G, B)}
            image_specs: Optional specs dict with layout hints:
                        {'preferred_zone': 'left'|'right'|'top'|'bottom'}
            effects: Optional effects dict:
                    {'gradient': True, 'blur': True, 'vignette': True, 
                     'particles': False}
        
        Returns:
            Final PIL Image with overlay applied
        
        Example:
            >>> renderer = OverlayRenderer()
            >>> overlay_data = {
            ...     'heading': 'Key Benefits',
            ...     'use_cases': [
            ...         'Moisturizes dry skin',
            ...         'Natural ingredients',
            ...         'Fast absorption'
            ...     ],
            ...     'icons': ['drop', 'leaf', 'sparkle']
            ... }
            >>> theme = {
            ...     'accent_color': (255, 107, 107),
            ...     'text_color': (255, 255, 255)
            ... }
            >>> result = renderer.apply_infographic_overlay(
            ...     base_image,
            ...     'use_cases',
            ...     overlay_data,
            ...     theme
            ... )
        """
        try:
            # Load and convert image
            image = self._load_image(base_image)
            
            # Set default theme if not provided
            if theme is None:
                theme = self._get_default_theme()
            
            # Set default image specs if not provided
            if image_specs is None:
                image_specs = {}
            
            # Set default effects if not provided
            if effects is None:
                effects = {
                    'gradient': True,
                    'blur': True,
                    'vignette': True,
                    'particles': False
                }
            
            # Apply OpenCV pre-effects (before text)
            if any(effects.values()):
                image = self._apply_pre_effects(image, overlay_data, image_specs, effects)
            
            # Render infographic overlay (text, icons, etc.)
            image = render_infographic(
                image,
                overlay_type,
                overlay_data,
                theme,
                image_specs
            )
            
            # Apply OpenCV post-effects (if any)
            # Currently all effects are pre-effects
            
            logger.info(f"Successfully rendered {overlay_type} infographic")
            return image
            
        except Exception as e:
            logger.error(f"Error applying overlay: {e}", exc_info=True)
            # Return original image on error
            if isinstance(base_image, Image.Image):
                return base_image
            elif isinstance(base_image, np.ndarray):
                return Image.fromarray(cv2.cvtColor(base_image, cv2.COLOR_BGR2RGB))
            else:
                return Image.open(base_image)
    
    def _load_image(self, image_input: Union[Image.Image, np.ndarray, str]) -> Image.Image:
        """
        Load image from various input formats.
        
        Args:
            image_input: PIL Image, numpy array, or file path
        
        Returns:
            PIL Image
        """
        if isinstance(image_input, Image.Image):
            return image_input
        elif isinstance(image_input, np.ndarray):
            # Convert BGR to RGB if needed
            if len(image_input.shape) == 3 and image_input.shape[2] == 3:
                image_input = cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB)
            return Image.fromarray(image_input)
        elif isinstance(image_input, str):
            return Image.open(image_input)
        else:
            raise ValueError(f"Unsupported image input type: {type(image_input)}")
    
    def _get_default_theme(self) -> Dict:
        """
        Get default theme colors.
        
        Returns:
            Theme dictionary
        """
        return {
            'accent_color': (255, 107, 107),  # Coral red
            'text_color': (255, 255, 255),     # White
            'background_color': (0, 0, 0),     # Black
        }
    
    def _apply_pre_effects(
        self,
        image: Image.Image,
        overlay_data: Dict,
        image_specs: Dict,
        effects: Dict
    ) -> Image.Image:
        """
        Apply OpenCV effects before text rendering.
        
        Effects:
        - Gradient background behind text zone
        - Gaussian blur under text region (glassmorphism)
        - Subtle vignette effect
        - Light particles (optional)
        
        Args:
            image: PIL Image
            overlay_data: Overlay data (not used for effects)
            image_specs: Image specs with preferred_zone
            effects: Effects configuration dict
        
        Returns:
            PIL Image with effects applied
        """
        # Convert to numpy array for OpenCV
        img_array = np.array(image)
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        # Get text zone for targeted effects
        preferred_zone = image_specs.get('preferred_zone')
        zone_bounds = self.zone_detector.detect_best_text_zone(
            img_bgr,
            preferred_zone
        )
        
        # GRADIENT DISABLED - Keep original image quality
        # if effects.get('gradient', False):
        #     img_bgr = self._apply_gradient_background(img_bgr, zone_bounds)
        
        # BLUR DISABLED - Keep image sharp and clear
        # User wants NO blur for high quality images
        # if effects.get('blur', False):
        #     img_bgr = self._apply_zone_blur(img_bgr, zone_bounds)
        
        # VIGNETTE DISABLED - Keep image clean and sharp
        # if effects.get('vignette', False):
        #     img_bgr = self._apply_vignette(img_bgr)
        
        # Apply particles if enabled
        if effects.get('particles', False):
            img_bgr = self._apply_particles(img_bgr)
        
        # Convert back to PIL
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        return Image.fromarray(img_rgb)
    
    def _apply_gradient_background(
        self,
        image: np.ndarray,
        zone_bounds: Tuple[int, int, int, int],
        intensity: float = 0.4
    ) -> np.ndarray:
        """
        Apply subtle gradient overlay in text zone.
        
        Args:
            image: Image as numpy array (BGR)
            zone_bounds: (x1, y1, x2, y2) zone for gradient
            intensity: Gradient opacity (0-1)
        
        Returns:
            Image with gradient applied
        """
        h, w = image.shape[:2]
        x1, y1, x2, y2 = zone_bounds
        
        # Create gradient mask
        gradient = np.zeros((h, w), dtype=np.float32)
        
        # Vertical gradient in zone
        zone_height = y2 - y1
        for i in range(y1, y2):
            alpha = ((i - y1) / zone_height) * intensity
            gradient[i, x1:x2] = alpha
        
        # Apply gradient (darken)
        overlay = image.copy().astype(np.float32)
        for c in range(3):
            overlay[:, :, c] = overlay[:, :, c] * (1 - gradient)
        
        result = overlay.astype(np.uint8)
        
        # Smooth transition
        result = cv2.GaussianBlur(result, (0, 0), sigmaX=20, sigmaY=20)
        
        # Blend with original
        alpha = 0.6
        result = cv2.addWeighted(image, 1 - alpha, result, alpha, 0)
        
        return result
    
    def _apply_zone_blur(
        self,
        image: np.ndarray,
        zone_bounds: Tuple[int, int, int, int],
        blur_strength: int = 15
    ) -> np.ndarray:
        """
        Apply Gaussian blur to text zone for glassmorphism effect.
        
        Args:
            image: Image as numpy array (BGR)
            zone_bounds: (x1, y1, x2, y2) zone to blur
            blur_strength: Blur kernel size (odd number)
        
        Returns:
            Image with zone blur applied
        """
        x1, y1, x2, y2 = zone_bounds
        
        # Ensure odd kernel size
        if blur_strength % 2 == 0:
            blur_strength += 1
        
        # Extract zone
        zone = image[y1:y2, x1:x2].copy()
        
        # Apply blur
        blurred_zone = cv2.GaussianBlur(zone, (blur_strength, blur_strength), 0)
        
        # Create smooth mask for blending
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.float32)
        
        # Feathered mask
        mask[y1:y2, x1:x2] = 1.0
        mask = cv2.GaussianBlur(mask, (51, 51), 0)
        
        # Blend
        result = image.copy().astype(np.float32)
        blurred = cv2.GaussianBlur(image, (blur_strength, blur_strength), 0).astype(np.float32)
        
        for c in range(3):
            result[:, :, c] = result[:, :, c] * (1 - mask * 0.5) + blurred[:, :, c] * (mask * 0.5)
        
        return result.astype(np.uint8)
    
    def _apply_vignette(
        self,
        image: np.ndarray,
        intensity: float = 0.3
    ) -> np.ndarray:
        """
        Apply subtle vignette effect.
        
        Args:
            image: Image as numpy array (BGR)
            intensity: Vignette strength (0-1)
        
        Returns:
            Image with vignette applied
        """
        h, w = image.shape[:2]
        
        # Create radial gradient
        X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
        radius = np.sqrt(X**2 + Y**2)
        
        # Vignette mask
        vignette = 1 - np.clip(radius * intensity, 0, 1)
        vignette = vignette[:, :, np.newaxis]
        
        # Apply
        result = (image.astype(np.float32) * vignette).astype(np.uint8)
        
        return result
    
    def _apply_particles(
        self,
        image: np.ndarray,
        num_particles: int = 30
    ) -> np.ndarray:
        """
        Add subtle light particles effect (optional).
        
        Args:
            image: Image as numpy array (BGR)
            num_particles: Number of particles to add
        
        Returns:
            Image with particles
        """
        h, w = image.shape[:2]
        overlay = image.copy()
        
        import random
        
        for _ in range(num_particles):
            x = random.randint(0, w - 1)
            y = random.randint(0, h - 1)
            size = random.randint(2, 6)
            opacity = random.uniform(0.3, 0.7)
            
            # Draw soft circle
            cv2.circle(
                overlay,
                (x, y),
                size,
                (255, 255, 255),
                -1,
                lineType=cv2.LINE_AA
            )
        
        # Blend
        result = cv2.addWeighted(image, 1, overlay, 0.2, 0)
        
        return result


# Convenience function
def apply_infographic_overlay(
    base_image: Union[Image.Image, np.ndarray, str],
    overlay_type: str,
    overlay_data: Dict,
    theme: Optional[Dict] = None,
    image_specs: Optional[Dict] = None,
    effects: Optional[Dict] = None
) -> Image.Image:
    """
    Main API function to apply infographic overlay.
    
    Args:
        base_image: PIL Image, numpy array, or path to image
        overlay_type: 'use_cases', 'key_ingredients', 'statistics', 
                     'marketing_quote', or 'comparison'
        overlay_data: Data for the specific infographic type
        theme: Optional theme colors
        image_specs: Optional layout specifications
        effects: Optional visual effects configuration
    
    Returns:
        PIL Image with overlay applied
    
    Example Usage:
        
        # Use Cases Example
        overlay_data = {
            'heading': 'Top Benefits',
            'use_cases': [
                'Reduces wrinkles by 40%',
                'Natural organic formula',
                'Dermatologist tested'
            ],
            'icons': ['sparkle', 'leaf', 'shield']
        }
        
        result = apply_infographic_overlay(
            base_image,
            'use_cases',
            overlay_data,
            theme={'accent_color': (255, 107, 107), 'text_color': (255, 255, 255)}
        )
        
        # Statistics Example
        overlay_data = {
            'heading': 'Proven Results',
            'stats': [
                {'value': '92%', 'label': 'Customer Satisfaction'},
                {'value': '10M+', 'label': 'Units Sold'},
                {'value': '4.8★', 'label': 'Average Rating'}
            ],
            'layout': 'vertical'
        }
        
        result = apply_infographic_overlay(
            base_image,
            'statistics',
            overlay_data
        )
        
        # Quote Example
        overlay_data = {
            'quote': 'Transform your skin with nature's power',
            'author': 'Dr. Sarah Johnson'
        }
        
        result = apply_infographic_overlay(
            base_image,
            'marketing_quote',
            overlay_data
        )
    """
    renderer = OverlayRenderer()
    return renderer.apply_infographic_overlay(
        base_image,
        overlay_type,
        overlay_data,
        theme,
        image_specs,
        effects
    )
