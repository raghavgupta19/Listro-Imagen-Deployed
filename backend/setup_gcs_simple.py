#!/usr/bin/env python3
"""
Simple GCS Folder Setup - No permission checks
Creates the Imagen_Images folder structure by directly uploading placeholder objects.
"""

import os
import logging
from io import BytesIO
from google.cloud import storage
from google.oauth2 import service_account

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

BUCKET_NAME = "listro-image-store"
MAIN_FOLDER = "Imagen_Images"
SERVICE_ACCOUNT_PATH = os.path.join(
    os.path.dirname(__file__), 
    "service-account.json"
)

# Subfolders to create
SUBFOLDERS = [
    "main-images",
    "infographics/use_cases",
    "infographics/ingredients",
    "infographics/statistics",
    "infographics/quote",
    "infographics/comparison",
]

def create_folder_by_uploading_placeholder(bucket, folder_path):
    """
    Create a folder by uploading an empty placeholder file with trailing slash.
    This method doesn't require bucket.exists() permission.
    """
    placeholder_path = f"{folder_path}.placeholder"
    
    try:
        blob = bucket.blob(placeholder_path)
        blob.upload_from_string(b"")
        logger.info(f"✅ Created: {folder_path}")
        return True
    except Exception as e:
        logger.error(f"❌ Error creating {folder_path}: {e}")
        return False

def main():
    logger.info("=" * 60)
    logger.info("🚀 GCS FOLDER STRUCTURE SETUP (Simplified)")
    logger.info("=" * 60)
    
    # Check service account file
    if not os.path.exists(SERVICE_ACCOUNT_PATH):
        logger.error(f"❌ Service account file not found: {SERVICE_ACCOUNT_PATH}")
        return False
    
    logger.info(f"✅ Found service account file")
    
    # Initialize GCS client
    try:
        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_PATH
        )
        client = storage.Client(credentials=credentials)
        logger.info("✅ GCS client initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize GCS client: {e}")
        return False
    
    # Get bucket reference
    bucket = client.bucket(BUCKET_NAME)
    logger.info(f"✅ Bucket reference created: {BUCKET_NAME}")
    
    # Create main folder
    logger.info(f"\n📁 Creating folder structure...")
    
    if not create_folder_by_uploading_placeholder(bucket, f"{MAIN_FOLDER}/"):
        return False
    
    # Create subfolders
    created_count = 1
    for subfolder in SUBFOLDERS:
        folder_path = f"{MAIN_FOLDER}/{subfolder}/"
        if create_folder_by_uploading_placeholder(bucket, folder_path):
            created_count += 1
    
    # Summary
    logger.info(f"\n" + "=" * 60)
    logger.info(f"✅ SETUP COMPLETE!")
    logger.info(f"=" * 60)
    logger.info(f"📊 Folders created: {created_count}")
    logger.info(f"\n📍 Folder structure in '{BUCKET_NAME}':")
    logger.info(f"   {MAIN_FOLDER}/")
    for subfolder in SUBFOLDERS:
        logger.info(f"   ├── {subfolder}/")
    logger.info(f"\n🎯 Generated images will be stored here:")
    logger.info(f"   Main images → {MAIN_FOLDER}/main-images/")
    logger.info(f"   Infographics → {MAIN_FOLDER}/infographics/[type]/")
    logger.info(f"\n🔗 View in Cloud Storage Console:")
    logger.info(f"   https://console.cloud.google.com/storage/browser/{BUCKET_NAME}?project=ops-excellence")
    logger.info("=" * 60)
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
