import sys
import os
import google.generativeai as genai
from utils.gemini_auth import ensure_gemini_configured

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def list_available_models():
    print("\n" + "="*70)
    print("🔍 LISTING AVAILABLE GEMINI MODELS")
    print("="*70 + "\n")
    
    if not ensure_gemini_configured():
        print("❌ Failed to configure Gemini API")
        return
        
    try:
        # List all models
        models = genai.list_models()
        print(f"{'Model Name':<40} {'Supported Methods'}")
        print("-" * 70)
        for m in models:
            if 'generateContent' in m.supported_generation_methods:
                print(f"{m.name:<40} {m.supported_generation_methods}")
    except Exception as e:
        print(f"❌ Error listing models: {e}")

if __name__ == "__main__":
    list_available_models()
