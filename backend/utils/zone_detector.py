"""
Zone Detection Engine for Infographic Overlay System

Automatically detects the best region for placing text overlays
by analyzing image content, edge density, and detail distribution.
"""

import cv2
import numpy as np
from typing import Tuple, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ZoneDetector:
    """
    Analyzes images to find optimal text placement zones.
    """
    
    def __init__(self):
        self.zones = {
            'left': lambda w, h: (0, 0, w // 2, h),
            'right': lambda w, h: (w // 2, 0, w, h),
            'top': lambda w, h: (0, 0, w, h // 2),
            'bottom': lambda w, h: (0, h // 2, w, h),
            'top_left': lambda w, h: (0, 0, w // 2, h // 2),
            'top_right': lambda w, h: (w // 2, 0, w, h // 2),
            'bottom_left': lambda w, h: (0, h // 2, w // 2, h),
            'bottom_right': lambda w, h: (w // 2, h // 2, w, h),
        }
    
    def detect_best_text_zone(
        self,
        image: np.ndarray,
        preferred_zone: Optional[str] = None,
        min_area_ratio: float = 0.25
    ) -> Tuple[int, int, int, int]:
        """
        Detect the best zone for text overlay.
        
        Args:
            image: Input image as numpy array (BGR or RGB)
            preferred_zone: Optional hint ('left', 'right', 'top', 'bottom')
            min_area_ratio: Minimum area ratio for text zone (default 0.25 = 25%)
        
        Returns:
            Tuple of (x1, y1, x2, y2) representing the best zone bounding box
        """
        try:
            h, w = image.shape[:2]
            
            # ALWAYS analyze all zones for intelligent placement
            zone_scores = self._analyze_zones(image)
            best_zone = min(zone_scores.items(), key=lambda x: x[1])[0]
            
            # Only use preferred_zone as a fallback if auto-detection fails
            if not best_zone and preferred_zone and preferred_zone in self.zones:
                logger.info(f"⚠️ Auto-detection failed, using fallback zone: {preferred_zone}")
                return self.zones[preferred_zone](w, h)
            
            logger.info(f"🎯 Intelligent zone detection: '{best_zone}' selected (complexity scores: {zone_scores})")
            return self.zones[best_zone](w, h)
            
        except Exception as e:
            logger.error(f"Error in zone detection: {e}")
            # Fallback to right zone
            h, w = image.shape[:2]
            return (w // 2, 0, w, h)
    
    def _analyze_zones(self, image: np.ndarray) -> Dict[str, float]:
        """
        Analyze all zones and compute complexity scores.
        Lower score = better for text placement (less detail).
        
        Enhanced with multiple metrics:
        - Edge density (detect product/object boundaries)
        - Variance (detect texture and detail)
        - Brightness consistency (avoid extreme darks/lights)
        - Empty space detection (prefer clean areas)
        
        Args:
            image: Input image as numpy array
        
        Returns:
            Dictionary mapping zone names to complexity scores
        """
        h, w = image.shape[:2]
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Compute edge map using Canny (detects product boundaries)
        edges = cv2.Canny(gray, 50, 150)
        
        # Compute variance map (detects texture and detail)
        blurred = cv2.GaussianBlur(gray, (21, 21), 0)
        variance = cv2.absdiff(gray, blurred)
        
        # Compute gradient magnitude (detects major objects)
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient = np.sqrt(sobelx**2 + sobely**2)
        
        scores = {}
        
        for zone_name, zone_func in self.zones.items():
            x1, y1, x2, y2 = zone_func(w, h)
            
            # Extract zone regions
            zone_edges = edges[y1:y2, x1:x2]
            zone_variance = variance[y1:y2, x1:x2]
            zone_gradient = gradient[y1:y2, x1:x2]
            zone_gray = gray[y1:y2, x1:x2]
            
            # Metric 1: Edge density (lower = cleaner)
            edge_density = np.sum(zone_edges) / (zone_edges.size + 1e-6)
            
            # Metric 2: Variance score (lower = more uniform)
            variance_score = np.mean(zone_variance)
            
            # Metric 3: Gradient magnitude (lower = less object presence)
            gradient_score = np.mean(zone_gradient)
            
            # Metric 4: Brightness consistency (penalize extreme values)
            mean_brightness = np.mean(zone_gray)
            brightness_penalty = abs(mean_brightness - 127) / 127  # 0 is best, 1 is worst
            
            # Metric 5: Standard deviation (lower = more uniform)
            std_dev = np.std(zone_gray)
            uniformity_score = std_dev / 128  # Normalize to 0-1 range
            
            # Combined score (lower is better for text placement)
            # Weights: edges=35%, variance=20%, gradient=25%, brightness=10%, uniformity=10%
            combined_score = (
                edge_density * 0.35 +
                variance_score * 0.20 +
                gradient_score * 0.001 +  # Scale down gradient
                brightness_penalty * 0.15 +
                uniformity_score * 0.30
            )
            
            scores[zone_name] = combined_score
        
        return scores
    
    def detect_safe_region(
        self,
        image: np.ndarray,
        zone_bounds: Tuple[int, int, int, int],
        padding: int = 40
    ) -> Tuple[int, int, int, int]:
        """
        Find a safe region within a zone that avoids product/important content.
        
        Args:
            image: Input image
            zone_bounds: (x1, y1, x2, y2) of the zone
            padding: Padding from zone edges
        
        Returns:
            Refined (x1, y1, x2, y2) safe region
        """
        x1, y1, x2, y2 = zone_bounds
        h, w = image.shape[:2]
        
        # Apply padding
        safe_x1 = max(x1 + padding, 0)
        safe_y1 = max(y1 + padding, 0)
        safe_x2 = min(x2 - padding, w)
        safe_y2 = min(y2 - padding, h)
        
        # Ensure minimum dimensions
        min_width = 300
        min_height = 200
        
        if safe_x2 - safe_x1 < min_width:
            center_x = (safe_x1 + safe_x2) // 2
            safe_x1 = max(center_x - min_width // 2, 0)
            safe_x2 = min(safe_x1 + min_width, w)
        
        if safe_y2 - safe_y1 < min_height:
            center_y = (safe_y1 + safe_y2) // 2
            safe_y1 = max(center_y - min_height // 2, 0)
            safe_y2 = min(safe_y1 + min_height, h)
        
        return (safe_x1, safe_y1, safe_x2, safe_y2)
    
    def suggest_layout_orientation(
        self,
        zone_bounds: Tuple[int, int, int, int]
    ) -> str:
        """
        Suggest layout orientation based on zone aspect ratio.
        
        Args:
            zone_bounds: (x1, y1, x2, y2)
        
        Returns:
            'vertical' or 'horizontal'
        """
        x1, y1, x2, y2 = zone_bounds
        width = x2 - x1
        height = y2 - y1
        
        aspect_ratio = width / (height + 1e-6)
        
        # Wide zones favor horizontal, tall zones favor vertical
        return 'horizontal' if aspect_ratio > 1.2 else 'vertical'


def detect_best_text_zone(
    image: np.ndarray,
    preferred_zone: Optional[str] = None
) -> Tuple[int, int, int, int]:
    """
    Convenience function for zone detection.
    
    Args:
        image: Input image as numpy array
        preferred_zone: Optional zone hint from Gemini
    
    Returns:
        (x1, y1, x2, y2) bounding box for text placement
    """
    detector = ZoneDetector()
    return detector.detect_best_text_zone(image, preferred_zone)
