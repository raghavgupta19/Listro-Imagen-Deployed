"""
Gemini API authentication via service account credentials.
Mirrors the pattern from secret_manager.py used in other tools.
"""

import os
import json
import logging
from google.cloud import secretmanager
from google.oauth2.service_account import Credentials
import google.generativeai as genai

logger = logging.getLogger(__name__)

# Scopes for Gemini API (same as secret_manager.py)
SCOPES = [
    "https://www.googleapis.com/auth/generative-language",
    "https://www.googleapis.com/auth/cloud-platform"
]

PROJECT_NUMBER = "648176215467"
SECRET_NAME = "listro-secret-key"


def get_secret_from_manager(project_id: str, secret_id: str, version_id: str = "latest") -> dict:
    """
    Retrieve service account JSON from Google Cloud Secret Manager.
    
    Args:
        project_id: GCP project number
        secret_id: Secret name in Secret Manager
        version_id: Secret version (default: latest)
    
    Returns:
        Dictionary containing service account credentials
    """
    try:
        logger.info(f"🔐 Retrieving secret '{secret_id}' from Secret Manager...")
        
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"
        response = client.access_secret_version(request={"name": name})
        
        secret_data = response.payload.data.decode("UTF-8")
        credentials_dict = json.loads(secret_data)
        
        logger.info(f"✅ Secret retrieved successfully from Secret Manager")
        return credentials_dict
    
    except Exception as e:
        logger.warning(f"⚠️  Failed to retrieve secret from Secret Manager: {e}")
        return None


def load_service_account_from_file(sa_path: str) -> dict:
    """Load service account JSON from local file (for local development)."""
    try:
        if os.path.exists(sa_path):
            with open(sa_path, 'r') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"❌ Failed to load service account from file: {e}")
    return None


def configure_gemini_api() -> tuple:
    """
    Configure Gemini API using service account credentials.
    
    On Cloud Run: Uses Secret Manager
    Locally: Uses service-account.json file
    
    Returns:
        Tuple of (credentials, success)
    """
    try:
        sa_creds_dict = None
        source = None
        
        # Try Secret Manager first (Cloud Run)
        sa_creds_dict = get_secret_from_manager(PROJECT_NUMBER, SECRET_NAME)
        if sa_creds_dict:
            source = "Secret Manager"
        else:
            # Fall back to local file (local development)
            sa_path = os.path.join(os.path.dirname(__file__), "../service-account.json")
            sa_creds_dict = load_service_account_from_file(sa_path)
            if sa_creds_dict:
                source = "local service-account.json"
        
        if not sa_creds_dict:
            logger.error("❌ Could not retrieve service account credentials from any source")
            return None, False
        
        # Create credentials with proper scopes
        logger.info("🔑 Creating Gemini credentials with proper scopes...")
        credentials = Credentials.from_service_account_info(
            sa_creds_dict,
            scopes=SCOPES
        )
        logger.info(f"✅ Credentials created successfully from {source}")
        
        # Configure Gemini with credentials
        logger.info("🤖 Configuring Gemini API...")
        genai.configure(credentials=credentials)
        logger.info("✅ Gemini API configured successfully")
        
        return credentials, True
    
    except Exception as e:
        logger.error(f"❌ Gemini configuration failed: {e}", exc_info=True)
        return None, False


# Singleton pattern
_gemini_configured = False
_credentials = None


def ensure_gemini_configured():
    """Ensure Gemini is configured (call this before using genai)."""
    global _gemini_configured, _credentials
    
    if not _gemini_configured:
        _credentials, _gemini_configured = configure_gemini_api()
    
    return _gemini_configured


def get_credentials():
    """Get configured service account credentials."""
    ensure_gemini_configured()
    return _credentials
