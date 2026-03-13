import logging
from typing import Optional
from ai.model_client import get_vision_client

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
        text_resp = response.text.strip().lower()
        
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
