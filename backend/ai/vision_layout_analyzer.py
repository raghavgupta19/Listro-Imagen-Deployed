import logging
from typing import Optional, Dict
from ai.model_client import get_vision_client
import json

logger = logging.getLogger(__name__)

def get_ai_layout_hint(image_bytes: bytes) -> Optional[str]:
    """
    Analyzes the product image using Gemini Vision to determine the safest
    quadrant for placing text without covering the product, faces, or key elements.
    
    Returns:
        One of: 'left', 'right', 'top', 'bottom', or None on failure.
    """
    try:
        logger.info("👁️  Calling Gemini Vision for layout hinting...")
        vision_model = get_vision_client()
        
        prompt = (
            "Analyze this professional product image. I need to place a large block of text overlay "
            "without covering the main product, faces, or critical action elements. "
            "Which quadrant contains the most clean, empty negative space for this text? "
            "Reply with ONLY ONE WORD: LEFT, RIGHT, TOP, or BOTTOM."
        )
        
        # Format image for Gemini 1.5 Flash (Vision)
        img_part = {
            "mime_type": "image/jpeg",
            "data": image_bytes
        }
        
        response = vision_model.generate_content([prompt, img_part], generation_config={"temperature": 0.1})
        text_resp = response.text.strip().lower() if response and response.text else ""
        
        if not text_resp:
            logger.warning(f"⚠️  Vision Layout Analyzer returned empty response, falling back.")
            return None
        
        # Clean up response to ensure it's just one of the 4 cardinal directions
        for valid_pos in ['left', 'right', 'top', 'bottom']:
            if valid_pos in text_resp:
                logger.info(f"🎯 Vision Layout Analyzer suggests: {valid_pos.upper()}")
                return valid_pos
                
        logger.warning(f"⚠️  Vision Layout Analyzer returned unexpected format: '{text_resp}', falling back.")
        return None
        
    except Exception as e:
        logger.error(f"❌ Failed to get AI layout hint from Vision model: {e}")
        return None


def get_comprehensive_layout_suggestion(image_bytes: bytes) -> Dict:
    """
    STEP 2 of 3-Step Pipeline: Comprehensive layout analysis
    
    Analyzes the BACKGROUND IMAGE (no text, clean product) and returns:
    - Suggested position for text (left/right/top/bottom)
    - Recommended text color (white for dark, black for light backgrounds)
    - Confidence score
    - Reasoning
    
    Used in the 3-step generation pipeline ONLY (not for backward compat).
    
    Returns:
        Dict with keys:
        {
            'position': 'left' | 'right' | 'top' | 'bottom',
            'text_color': '#ffffff' | '#1a1a1a',
            'confidence': 0.0-1.0,
            'reasoning': str,
            'background_brightness': float (0-255),
            'text_zone_areas': {'left': brightness, 'right': brightness, 'top': brightness, 'bottom': brightness}
        }
    """
    try:
        logger.info("🔍 STEP 2: Analyzing background image for comprehensive layout suggestions...")
        vision_model = get_vision_client()
        
        prompt = (
            "You are an expert UI/UX designer analyzing a professional product image for text overlay placement.\n"
            "\n"
            "Analyze this image and provide a JSON response with the following structure:\n"
            "{\n"
            '  "position": "left" | "right" | "top" | "bottom",  // Where the most clean space is\n'
            '  "text_color": "#ffffff" | "#1a1a1a",  // White for dark areas, dark for light areas\n'
            '  "confidence": 0.0 to 1.0,  // How confident you are (1.0 = very confident)\n'
            '  "reasoning": "Brief explanation of why this position and color",\n'
            '  "background_brightness": 0.0 to 255.0,  // Average brightness of the TEXT ZONE (0=very dark, 255=very light)\n'
            '  "background_description": "Dark, medium, or light"  // Descriptive term\n'
            "}\n"
            "\n"
            "CRITICAL RULES:\n"
            "1. POSITION: Choose the area with MOST clean negative space, avoiding the product completely.\n"
            "2. TEXT_COLOR: If text area brightness < 130, use WHITE (#ffffff). Otherwise, use DARK (#1a1a1a).\n"
            "3. CONFIDENCE: Be precise. Only use 1.0 if you're 100% sure.\n"
            "4. Return ONLY valid JSON, no other text.\n"
        )
        
        img_part = {
            "mime_type": "image/jpeg",
            "data": image_bytes
        }
        
        response = vision_model.generate_content([prompt, img_part], generation_config={"temperature": 0.1})
        
        # Extract JSON from response
        response_text = response.text.strip() if response and response.text else None
        if not response_text:
            logger.warning(f"⚠️  Vision response was empty or None")
            return {
                'position': 'right',
                'text_color': '#ffffff',
                'confidence': 0.3,
                'reasoning': 'Vision API returned empty response',
                'background_brightness': 100.0,
                'background_description': 'unknown'
            }
        
        # CLEANUP: Remove markdown code blocks if present
        if "```" in response_text:
            logger.info("🧹 Stripping markdown code blocks from Vision response")
            # Find the first { and the last }
            start = response_text.find('{')
            end = response_text.rfind('}')
            if start != -1 and end != -1:
                response_text = response_text[start:end+1]
        
        logger.info(f"📋 Cleaned Vision response: {response_text[:200]}...")
        
        # Try to parse JSON
        try:
            suggestion = json.loads(response_text)
            logger.info(f"✅ Layout suggestion: position={suggestion.get('position')}, "
                       f"text_color={suggestion.get('text_color')}, "
                       f"confidence={suggestion.get('confidence')}")
            return suggestion
        except json.JSONDecodeError:
            logger.warning(f"⚠️  Failed to parse JSON response, returning defaults")
            return {
                'position': 'right',
                'text_color': '#ffffff',
                'confidence': 0.5,
                'reasoning': 'JSON parse failed, using safe defaults',
                'background_brightness': 100.0,
                'background_description': 'unknown'
            }
            
    except Exception as e:
        logger.error(f"❌ Failed to get comprehensive layout suggestion: {e}")
        return {
            'position': 'right',
            'text_color': '#ffffff',
            'confidence': 0.3,
            'reasoning': f'Vision error: {str(e)}',
            'background_brightness': 100.0,
            'background_description': 'error'
        }
