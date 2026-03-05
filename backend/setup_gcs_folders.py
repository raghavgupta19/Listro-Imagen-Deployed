#!/usr/bin/env python3
"""
GCS Folder Structure Setup Script
==================================

Creates the Imagen_Images folder and all required subfolders in GCS bucket.

Usage:
    python setup_gcs_folders.py

Requirements:
    - service-account.json must be placed in the backend folder
    - google-cloud-storage must be installed
"""

import os
import sys
import logging
from google.cloud import storage
from google.oauth2 import service_account

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
BUCKET_NAME = "listro-image-store"
MAIN_FOLDER = "Imagen_Images"
SERVICE_ACCOUNT_PATH = os.path.join(
    os.path.dirname(__file__), 
    "service-account.json"
)

# Subfolder structure
SUBFOLDERS = [
    "main-images",
    "infographics/use_cases",
    "infographics/ingredients",
    "infographics/statistics",
    "infographics/quote",
    "infographics/comparison",
]


def check_service_account_exists():
    """Verify service account JSON file exists."""
    if not os.path.exists(SERVICE_ACCOUNT_PATH):
        logger.error(f"❌ Service account file not found: {SERVICE_ACCOUNT_PATH}")
        logger.error("\nPlease:")
        logger.error("1. Go to Google Cloud Console")
        logger.error("2. Create/download service account JSON key")
        logger.error(f"3. Place it at: {SERVICE_ACCOUNT_PATH}")
        return False
    
    logger.info(f"✅ Found service account file: {SERVICE_ACCOUNT_PATH}")
    return True


def get_gcs_client():
    """Initialize and return GCS client."""
    try:
        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_PATH
        )
        client = storage.Client(credentials=credentials)
        logger.info("✅ GCS client initialized successfully")
        return client
    except Exception as e:
        logger.error(f"❌ Failed to initialize GCS client: {e}")
        return None


def verify_bucket_exists(client):
    """Verify bucket exists and is accessible."""
    try:
        bucket = client.bucket(BUCKET_NAME)
        if bucket.exists():
            logger.info(f"✅ Bucket exists: {BUCKET_NAME}")
            return bucket
        else:
            logger.error(f"❌ Bucket does not exist: {BUCKET_NAME}")
            return None
    except Exception as e:
        logger.error(f"❌ Error accessing bucket: {e}")
        return None


def create_folder(bucket, folder_path):
    """
    Create a folder in GCS by uploading an empty blob with a trailing slash.
    
    Args:
        bucket: GCS bucket object
        folder_path: Path to folder (e.g., "Imagen_Images/main-images/")
    
    Returns:
        bool: True if created or already exists, False on error
    """
    try:
        # Ensure folder path ends with /
        if not folder_path.endswith("/"):
            folder_path += "/"
        
        # Check if folder already exists
        blobs = list(bucket.list_blobs(prefix=folder_path, max_results=1))
        if blobs:
            logger.info(f"ℹ️  Folder already exists: {folder_path}")
            return True
        
        # Create folder by uploading empty blob
        blob = bucket.blob(folder_path)
        blob.upload_from_string("")
        logger.info(f"✅ Created folder: {folder_path}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to create folder {folder_path}: {e}")
        return False


def setup_folder_structure(bucket):
    """Create the complete folder structure."""
    logger.info("\n" + "="*60)
    logger.info("📁 Creating folder structure...")
    logger.info("="*60)
    
    # Create main folder
    main_folder_path = f"{MAIN_FOLDER}/"
    if not create_folder(bucket, main_folder_path):
        return False
    
    # Create all subfolders
    all_created = True
    for subfolder in SUBFOLDERS:
        folder_path = f"{MAIN_FOLDER}/{subfolder}/"
        if not create_folder(bucket, folder_path):
            all_created = False
    
    return all_created


def verify_folder_structure(bucket):
    """Verify all folders were created successfully."""
    logger.info("\n" + "="*60)
    logger.info("🔍 Verifying folder structure...")
    logger.info("="*60)
    
    try:
        # List all blobs in Imagen_Images folder
        all_blobs = list(bucket.list_blobs(prefix=f"{MAIN_FOLDER}/"))
        
        if not all_blobs:
            logger.warning(f"⚠️  No folders found under {MAIN_FOLDER}/")
            return False
        
        logger.info(f"\n✅ Found {len(all_blobs)} folders/objects:")
        for blob in all_blobs:
            blob_name = blob.name.replace(f"{MAIN_FOLDER}/", "")
            logger.info(f"   • {blob_name}")
        
        return True
    
    except Exception as e:
        logger.error(f"❌ Error verifying folders: {e}")
        return False


def display_summary():
    """Display setup summary and next steps."""
    logger.info("\n" + "="*60)
    logger.info("📊 SETUP SUMMARY")
    logger.info("="*60)
    
    logger.info(f"\nBucket: {BUCKET_NAME}")
    logger.info(f"Main Folder: {MAIN_FOLDER}/")
    logger.info(f"\nSubfolders created:")
    logger.info(f"├── main-images/")
    logger.info(f"└── infographics/")
    logger.info(f"    ├── use_cases/")
    logger.info(f"    ├── ingredients/")
    logger.info(f"    ├── statistics/")
    logger.info(f"    ├── quote/")
    logger.info(f"    └── comparison/")
    
    logger.info("\n" + "="*60)
    logger.info("🎉 NEXT STEPS")
    logger.info("="*60)
    logger.info("\n1. Start the backend server:")
    logger.info("   python main.py")
    logger.info("\n2. Generate an image via the frontend")
    logger.info("\n3. Verify the image appears in:")
    logger.info(f"   Cloud Storage → {BUCKET_NAME} → {MAIN_FOLDER}/")
    logger.info("\n" + "="*60 + "\n")


def main():
    """Main setup function."""
    logger.info("\n" + "="*60)
    logger.info("🚀 GCS FOLDER STRUCTURE SETUP")
    logger.info("="*60 + "\n")
    
    # Step 1: Check service account
    if not check_service_account_exists():
        return False
    
    # Step 2: Initialize GCS client
    client = get_gcs_client()
    if not client:
        return False
    
    # Step 3: Verify bucket
    bucket = verify_bucket_exists(client)
    if not bucket:
        return False
    
    # Step 4: Create folder structure
    if not setup_folder_structure(bucket):
        logger.error("❌ Failed to create complete folder structure")
        return False
    
    # Step 5: Verify creation
    if not verify_folder_structure(bucket):
        logger.warning("⚠️  Could not verify all folders (they may still exist)")
    
    # Step 6: Display summary
    display_summary()
    
    logger.info("✅ SETUP COMPLETE!")
    logger.info("   Your folder structure is ready for image uploads.\n")
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Unexpected error: {e}", exc_info=True)
        sys.exit(1)
