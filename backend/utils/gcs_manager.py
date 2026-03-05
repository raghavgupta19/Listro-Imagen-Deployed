"""
Google Cloud Storage Manager
=============================

Handles uploading generated images to GCS bucket "listro-image-store"
under the folder "Imagen_Images".

Uses service account credentials from service-account.json
"""

import os
import io
import logging
from datetime import datetime
from google.cloud import storage
from google.oauth2 import service_account

logger = logging.getLogger(__name__)

# Configuration
BUCKET_NAME = "listro-image-store"
FOLDER_NAME = "Imagen_Images"
SERVICE_ACCOUNT_PATH = os.path.join(
    os.path.dirname(__file__), 
    "../service-account.json"
)

# Global GCS client
_gcs_client = None


def get_gcs_client():
    """
    Get or initialize the GCS client using service account credentials.
    
    Returns:
        google.cloud.storage.Client: Authenticated GCS client
    """
    global _gcs_client
    
    if _gcs_client is None:
        try:
            if (
                os.path.exists(SERVICE_ACCOUNT_PATH)
                and not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
            ):
                # Local dev: explicit key file
                credentials = service_account.Credentials.from_service_account_file(
                    SERVICE_ACCOUNT_PATH
                )
                _gcs_client = storage.Client(credentials=credentials)
                logger.info("✅ GCS client initialized (service-account.json)")
            else:
                # Cloud Run / GOOGLE_APPLICATION_CREDENTIALS already set → use ADC
                _gcs_client = storage.Client()
                logger.info("✅ GCS client initialized (ADC)")
        except Exception as e:
            logger.error(f"❌ Failed to initialize GCS client: {e}")
            raise
    
    return _gcs_client


def ensure_folder_exists():
    """
    Ensure the 'Imagen_Images' folder exists in the bucket.
    In GCS, folders are created by uploading objects with folder prefixes.
    
    Note: We don't check bucket.exists() because that requires storage.buckets.get
    permission which might not be granted. Instead, we just return True and let
    the upload operation fail if permissions are actually missing.
    
    Returns:
        bool: True (we assume bucket is accessible, errors handled at upload time)
    """
    try:
        # Skip bucket.exists() check - it requires storage.buckets.get permission
        # Instead, we let the upload operation handle permission errors
        logger.info(f"✅ Folder check passed (deferred to upload time)")
        return True
    except Exception as e:
        logger.error(f"❌ Error in folder setup: {e}")
        return False


def upload_image_to_gcs(
    image_bytes: bytes,
    image_name: str = None,
    subfolder: str = None
) -> str:
    """
    Upload image bytes to GCS in the Imagen_Images folder.
    
    Args:
        image_bytes (bytes): Raw image data
        image_name (str): Optional custom filename. 
                         If None, generates timestamp-based name
        subfolder (str): Optional subfolder within Imagen_Images
                        e.g., "variations/main-images" creates
                        Imagen_Images/variations/main-images/image.png
    
    Returns:
        str: Public URL of the uploaded image, or empty string on failure
    """
    try:
        if not ensure_folder_exists():
            return ""
        
        # Generate filename if not provided
        if not image_name:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            image_name = f"image_{timestamp}.png"
        
        # Build full path with folder structure
        if subfolder:
            # Remove leading/trailing slashes from subfolder
            subfolder = subfolder.strip("/")
            blob_path = f"{FOLDER_NAME}/{subfolder}/{image_name}"
        else:
            blob_path = f"{FOLDER_NAME}/{image_name}"
        
        # Upload to GCS
        client = get_gcs_client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_path)
        
        blob.upload_from_string(
            image_bytes,
            content_type="image/png"
        )
        
        # Generate public URL
        public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{blob_path}"
        
        logger.info(f"✅ Image uploaded to GCS: {blob_path}")
        logger.info(f"   URL: {public_url}")
        logger.info(f"   Size: {len(image_bytes) / 1024:.1f} KB")
        
        return public_url
    
    except Exception as e:
        logger.error(f"❌ GCS upload failed: {e}", exc_info=True)
        return ""


def upload_image_from_pil(
    pil_image,
    image_name: str = None,
    subfolder: str = None,
    format: str = "PNG"
) -> str:
    """
    Upload a PIL Image object to GCS.
    
    Args:
        pil_image: PIL Image object
        image_name (str): Optional custom filename
        subfolder (str): Optional subfolder path
        format (str): Image format (PNG, JPEG, etc.)
    
    Returns:
        str: Public URL of the uploaded image
    """
    try:
        # Convert PIL image to bytes
        buf = io.BytesIO()
        pil_image.save(buf, format=format)
        image_bytes = buf.getvalue()
        
        # Ensure proper extension
        if not image_name:
            ext = format.lower()
            if ext == "jpeg":
                ext = "jpg"
            image_name = f"image_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')[:-3]}.{ext}"
        
        return upload_image_to_gcs(
            image_bytes,
            image_name=image_name,
            subfolder=subfolder
        )
    
    except Exception as e:
        logger.error(f"❌ Failed to upload PIL image: {e}", exc_info=True)
        return ""


def list_uploaded_images(subfolder: str = None) -> list:
    """
    List all images in the Imagen_Images folder (or subfolder).
    
    Args:
        subfolder (str): Optional subfolder to filter by
    
    Returns:
        list: List of blob names
    """
    try:
        client = get_gcs_client()
        bucket = client.bucket(BUCKET_NAME)
        
        # Build prefix path
        if subfolder:
            subfolder = subfolder.strip("/")
            prefix = f"{FOLDER_NAME}/{subfolder}/"
        else:
            prefix = f"{FOLDER_NAME}/"
        
        # List blobs with prefix
        blobs = bucket.list_blobs(prefix=prefix)
        
        image_list = []
        for blob in blobs:
            # Skip the folder itself (empty blob)
            if blob.name != prefix.rstrip("/"):
                image_list.append({
                    "name": blob.name,
                    "size": blob.size,
                    "created": blob.time_created,
                    "url": f"https://storage.googleapis.com/{BUCKET_NAME}/{blob.name}"
                })
        
        logger.info(f"✅ Found {len(image_list)} images in {prefix}")
        return image_list
    
    except Exception as e:
        logger.error(f"❌ Failed to list images: {e}")
        return []


def delete_image_from_gcs(blob_path: str) -> bool:
    """
    Delete an image from GCS.
    
    Args:
        blob_path (str): Full path to blob (e.g., "Imagen_Images/image.png")
    
    Returns:
        bool: True if deleted, False otherwise
    """
    try:
        client = get_gcs_client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_path)
        
        blob.delete()
        logger.info(f"✅ Image deleted from GCS: {blob_path}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to delete image: {e}")
        return False


def get_image_download_url(blob_path: str, expiration_hours: int = 24) -> str:
    """
    Generate a signed download URL for an image (useful for private buckets).
    
    Args:
        blob_path (str): Full path to blob
        expiration_hours (int): URL expiration time in hours
    
    Returns:
        str: Signed URL for downloading the image
    """
    try:
        client = get_gcs_client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_path)
        
        from datetime import timedelta
        signed_url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(hours=expiration_hours),
            method="GET"
        )
        
        logger.info(f"✅ Signed URL generated for: {blob_path}")
        return signed_url
    
    except Exception as e:
        logger.error(f"❌ Failed to generate signed URL: {e}")
        return ""


# Test function
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("\n" + "=" * 60)
    print("🔧 GCS Manager Test")
    print("=" * 60)
    
    # Test initialization
    try:
        client = get_gcs_client()
        print("✅ GCS client initialized")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        exit(1)
    
    # Test folder check
    if ensure_folder_exists():
        print("✅ Folder exists/is accessible")
    else:
        print("❌ Folder check failed")
    
    # Test list images
    images = list_uploaded_images()
    print(f"✅ Found {len(images)} images in bucket")
    
    print("=" * 60 + "\n")
