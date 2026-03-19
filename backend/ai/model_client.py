import os
import logging
import google.generativeai as genai
from utils.gemini_auth import ensure_gemini_configured

logger = logging.getLogger(__name__)

SERVICE_ACCOUNT_FILE = os.path.join(os.path.dirname(__file__), "../service-account.json")
MODEL_NAME = "gemini-2.5-flash-image"

class GeminiImageClient:
    """
    Loads Gemini using service account credentials (same pattern as secret_manager.py).
    Returns a ready-to-use image generation model.
    """

    def __init__(self):
        self.model = None
        self._initialize()

    def _initialize(self):
        try:
            logger.info("🔐 Setting up Gemini with service account...")
            
            # Ensure Gemini is configured with proper credentials
            if not ensure_gemini_configured():
                raise RuntimeError("Failed to configure Gemini API")
            
            logger.info("✅ Gemini model initialized with service account credentials")

            # Initialize model without system_instruction (not supported in 0.3.2)
            # Instead, rely on strong prompt instructions in prompt_builder.py
            self.model = genai.GenerativeModel(MODEL_NAME)

        except Exception as e:
            logger.error(f"❌ Could not initialize Gemini model: {e}")
            raise RuntimeError("Gemini initialization failed")

    def get(self):
        return self.model


# Singleton pattern → ensures only one Gemini client is loaded
_gemini_client = None

def get_gemini_client():
    global _gemini_client

    if _gemini_client is None:
        _gemini_client = GeminiImageClient()

    return _gemini_client.get()


class GeminiVisionClient:
    """
    Loads Gemini for Vision tasks (gemini-1.5-flash) using service account credentials.
    """
    
    def __init__(self):
        self.model = None
        self._initialize()

    def _initialize(self):
        try:
            logger.info("🔐 Setting up Gemini Vision with service account...")
            if not ensure_gemini_configured():
                raise RuntimeError("Failed to configure Gemini API")
            
            logger.info("✅ Gemini Vision model initialized with service account credentials")
            self.model = genai.GenerativeModel("models/gemini-flash-latest")

        except Exception as e:
            logger.error(f"❌ Could not initialize Gemini Vision model: {e}")
            raise RuntimeError("Gemini Vision initialization failed")

    def get(self):
        return self.model

_vision_client = None

def get_vision_client():
    global _vision_client
    if _vision_client is None:
        _vision_client = GeminiVisionClient()
    return _vision_client.get()
