import os
import logging
import google.generativeai as genai

logger = logging.getLogger(__name__)

SERVICE_ACCOUNT_FILE = os.path.join(os.path.dirname(__file__), "../service-account.json")
MODEL_NAME = "gemini-2.5-flash-image"

class GeminiImageClient:
    """
    Loads Gemini using Application Default Credentials (ADC).
    Returns a ready-to-use image generation model.
    """

    def __init__(self):
        self.model = None
        self._initialize()

    def _initialize(self):
        try:
            logger.info("🔐 Setting up ADC for Gemini...")
            
            # Set GOOGLE_APPLICATION_CREDENTIALS for ADC
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = SERVICE_ACCOUNT_FILE
            
            # Configure genai to use ADC (no credentials parameter needed)
            genai.configure()
            logger.info("✅ Gemini model initialized using service account")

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
