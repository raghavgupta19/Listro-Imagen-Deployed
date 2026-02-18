"""
Color Analyzer - Intelligent Color Selection for Text Overlays

Analyzes background colors and automatically selects optimal text colors
for maximum readability and contrast.
"""

import cv2
import numpy as np
from typing import Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class ColorAnalyzer:
    """
    Analyzes image regions to determine optimal text colors.
    """
    
    def __init__(self):
        pass
    
    def analyze_zone_colors(
        self,
        image: np.ndarray,
        zone_bounds: Tuple[int, int, int, int]
    ) -> Dict:
        """
        Analyze colors in a zone to determine optimal text styling.
        
        Args:
            image: Input image as numpy array (BGR or RGB)
            zone_bounds: (x1, y1, x2, y2) zone to analyze
        
        Returns:
            Dictionary with color recommendations:
            {
                'background_brightness': float (0-255),
                'dominant_color': (R, G, B),
                'text_color': (R, G, B),
                'accent_color': (R, G, B),
                'is_dark_background': bool,
                'contrast_ratio': float
            }
        """
        try:
            x1, y1, x2, y2 = zone_bounds
            h, w = image.shape[:2]
            
            # Clamp bounds
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            
            # Extract zone
            zone = image[y1:y2, x1:x2]
            
            if zone.size == 0:
                logger.warning("Empty zone, using default colors")
                return self._default_colors()
            
            # Convert to RGB if needed
            if len(zone.shape) == 3 and zone.shape[2] == 3:
                zone_rgb = cv2.cvtColor(zone, cv2.COLOR_BGR2RGB)
            else:
                zone_rgb = zone
            
            # Calculate average brightness
            brightness = np.mean(cv2.cvtColor(zone_rgb, cv2.COLOR_RGB2GRAY))
            
            # Determine if background is dark or light
            is_dark = brightness < 127
            
            # Get dominant color using k-means clustering
            dominant_color = self._get_dominant_color(zone_rgb)
            
            # Select optimal text color based on background
            if is_dark:
                # Dark background → light text
                text_color = (255, 255, 255)  # White
                accent_color = self._get_complementary_light_color(dominant_color)
            else:
                # Light background → dark text
                text_color = (0, 0, 0)  # Black or very dark
                accent_color = self._get_complementary_dark_color(dominant_color)
            
            # Calculate contrast ratio
            contrast_ratio = self._calculate_contrast_ratio(
                text_color,
                dominant_color
            )
            
            # If contrast is too low, adjust
            if contrast_ratio < 4.5:  # WCAG AA standard
                text_color = self._adjust_for_contrast(
                    text_color,
                    dominant_color,
                    is_dark
                )
            
            return {
                'background_brightness': float(brightness),
                'dominant_color': dominant_color,
                'text_color': text_color,
                'accent_color': accent_color,
                'is_dark_background': is_dark,
                'contrast_ratio': contrast_ratio
            }
            
        except Exception as e:
            logger.error(f"Error analyzing zone colors: {e}")
            return self._default_colors()
    
    def _get_dominant_color(
        self,
        image: np.ndarray,
        k: int = 3
    ) -> Tuple[int, int, int]:
        """
        Extract dominant color using k-means clustering.
        
        Args:
            image: RGB image region
            k: Number of clusters
        
        Returns:
            (R, G, B) tuple of dominant color
        """
        try:
            # Reshape image to list of pixels
            pixels = image.reshape(-1, 3).astype(np.float32)
            
            # Sample for performance (use max 10000 pixels)
            if len(pixels) > 10000:
                indices = np.random.choice(len(pixels), 10000, replace=False)
                pixels = pixels[indices]
            
            # K-means clustering
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
            _, labels, centers = cv2.kmeans(
                pixels,
                k,
                None,
                criteria,
                10,
                cv2.KMEANS_PP_CENTERS
            )
            
            # Find most common cluster
            unique, counts = np.unique(labels, return_counts=True)
            dominant_idx = unique[np.argmax(counts)]
            dominant_color = centers[dominant_idx].astype(int)
            
            return tuple(dominant_color)
            
        except Exception as e:
            logger.warning(f"K-means failed, using mean color: {e}")
            mean_color = np.mean(image, axis=(0, 1)).astype(int)
            return tuple(mean_color)
    
    def _get_complementary_light_color(
        self,
        base_color: Tuple[int, int, int]
    ) -> Tuple[int, int, int]:
        """
        Get a complementary light/bright accent color.
        """
        r, g, b = base_color
        
        # Convert to HSV to manipulate
        hsv = cv2.cvtColor(
            np.uint8([[base_color]]),
            cv2.COLOR_RGB2HSV
        )[0][0]
        
        h, s, v = hsv
        
        # Shift hue by 30-60 degrees for complementary
        h = (h + 40) % 180
        
        # Increase saturation and value for vibrancy
        s = min(255, int(s * 1.2))
        v = min(255, int(v * 1.3))
        
        # Convert back to RGB
        accent_hsv = np.uint8([[[h, s, v]]])
        accent_rgb = cv2.cvtColor(accent_hsv, cv2.COLOR_HSV2RGB)[0][0]
        
        return tuple(accent_rgb)
    
    def _get_complementary_dark_color(
        self,
        base_color: Tuple[int, int, int]
    ) -> Tuple[int, int, int]:
        """
        Get a complementary dark accent color.
        """
        r, g, b = base_color
        
        # Convert to HSV
        hsv = cv2.cvtColor(
            np.uint8([[base_color]]),
            cv2.COLOR_RGB2HSV
        )[0][0]
        
        h, s, v = hsv
        
        # Shift hue
        h = (h + 40) % 180
        
        # Increase saturation, decrease value for darker
        s = min(255, int(s * 1.3))
        v = max(50, int(v * 0.6))
        
        # Convert back to RGB
        accent_hsv = np.uint8([[[h, s, v]]])
        accent_rgb = cv2.cvtColor(accent_hsv, cv2.COLOR_HSV2RGB)[0][0]
        
        return tuple(accent_rgb)
    
    def _calculate_contrast_ratio(
        self,
        color1: Tuple[int, int, int],
        color2: Tuple[int, int, int]
    ) -> float:
        """
        Calculate WCAG contrast ratio between two colors.
        
        Args:
            color1: (R, G, B)
            color2: (R, G, B)
        
        Returns:
            Contrast ratio (1.0 to 21.0)
        """
        def relative_luminance(rgb):
            r, g, b = [x / 255.0 for x in rgb]
            r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
            g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
            b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4
            return 0.2126 * r + 0.7152 * g + 0.0722 * b
        
        l1 = relative_luminance(color1)
        l2 = relative_luminance(color2)
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    def _adjust_for_contrast(
        self,
        text_color: Tuple[int, int, int],
        background_color: Tuple[int, int, int],
        is_dark_background: bool
    ) -> Tuple[int, int, int]:
        """
        Adjust text color to ensure sufficient contrast.
        """
        if is_dark_background:
            # Make text lighter
            return (255, 255, 255)
        else:
            # Make text darker
            return (0, 0, 0)
    
    def _default_colors(self) -> Dict:
        """
        Return default color scheme as fallback.
        """
        return {
            'background_brightness': 127.0,
            'dominant_color': (128, 128, 128),
            'text_color': (255, 255, 255),
            'accent_color': (255, 107, 107),
            'is_dark_background': True,
            'contrast_ratio': 7.0
        }


def analyze_zone_colors(
    image: np.ndarray,
    zone_bounds: Tuple[int, int, int, int]
) -> Dict:
    """
    Convenience function for color analysis.
    
    Args:
        image: Input image
        zone_bounds: (x1, y1, x2, y2)
    
    Returns:
        Color analysis dict
    """
    analyzer = ColorAnalyzer()
    return analyzer.analyze_zone_colors(image, zone_bounds)
