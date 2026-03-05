# Google Cloud Storage (GCS) Integration Guide

## Overview

All generated images (both infographics and main images) are now automatically saved to Google Cloud Storage bucket `listro-image-store` under the folder `Imagen_Images`.

## Setup Instructions

### 1. **Prerequisites**

Ensure you have:
- A Google Cloud Project with billing enabled
- A GCS bucket named `listro-image-store`
- A service account with appropriate permissions

### 2. **Service Account Configuration**

#### Create Service Account (if not already done)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Navigate to **APIs & Services** → **Service Accounts**
3. Click **+ CREATE SERVICE ACCOUNT**
4. Fill in the details:
   - Service account name: `listro-imagen-service`
   - Description: "Service account for Listro Imagen image generation"
5. Click **Create and Continue**

#### Grant Permissions

1. Click on the created service account
2. Go to the **Keys** tab
3. Click **+ ADD KEY** → **Create new key**
4. Choose **JSON** format
5. This downloads a JSON key file

#### Update Permissions

Ensure the service account has these IAM roles:
- **Storage Object Creator** (roles/storage.objectCreator)
- **Storage Object Viewer** (roles/storage.objectViewer)

You can also grant broader permissions:
- **Storage Admin** (roles/storage.admin) - for full bucket access

### 3. **Service Account JSON File**

1. Download the JSON key from Google Cloud Console
2. Place it at: `/home/ashutoshsingh/listro-imagen/backend/service-account.json`

The file should look like:
```json
{
  "type": "service_account",
  "project_id": "YOUR_PROJECT_ID",
  "private_key_id": "YOUR_PRIVATE_KEY_ID",
  "private_key": "-----BEGIN PRIVATE KEY-----\nYOUR_PRIVATE_KEY\n-----END PRIVATE KEY-----\n",
  "client_email": "SERVICE_ACCOUNT@YOUR_PROJECT_ID.iam.gserviceaccount.com",
  "client_id": "YOUR_CLIENT_ID",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/SERVICE_ACCOUNT%40YOUR_PROJECT_ID.iam.gserviceaccount.com",
  "universe_domain": "googleapis.com"
}
```

### 4. **GCS Bucket Configuration**

The bucket `listro-image-store` should have:

**Folder Structure:**
```
listro-image-store/
└── Imagen_Images/
    ├── main-images/
    │   └── [Main product images]
    └── infographics/
        ├── use_cases/
        ├── ingredients/
        ├── statistics/
        ├── quote/
        └── comparison/
```

These folders are created automatically when images are first uploaded.

### 5. **Installation**

The required package is already added to `requirements.txt`:

```bash
google-cloud-storage==2.14.0
```

Install it with:
```bash
cd /home/ashutoshsingh/listro-imagen
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Or install just the GCS package:
```bash
pip install google-cloud-storage==2.14.0
```

## Code Changes

### 1. **New GCS Manager Module**
- **File:** `backend/utils/gcs_manager.py`
- **Functions:**
  - `get_gcs_client()` - Initialize GCS client
  - `ensure_folder_exists()` - Verify bucket accessibility
  - `upload_image_to_gcs()` - Upload raw image bytes
  - `upload_image_from_pil()` - Upload PIL Image objects
  - `list_uploaded_images()` - List all images in folder
  - `delete_image_from_gcs()` - Remove images
  - `get_image_download_url()` - Generate signed URLs

### 2. **Updated Image Generation Routes**

#### Main Infographics (`backend/routes/generate.py`)
- Images are uploaded to: `Imagen_Images/infographics/{type}/{filename}`
- Types: `use_cases`, `ingredients`, `statistics`, `quote`, `comparison`
- Response includes `gcs_url` field with the uploaded image URL

#### Image-Only Generation (`backend/routes/generate_image_only.py`)
- Images are uploaded to: `Imagen_Images/main-images/{filename}`
- Response includes `gcs_url` field with the uploaded image URL

### 3. **Updated AI Engine** (`backend/ai/image_generator.py`)
- Auto-uploads final JPEG to GCS
- Includes product name and timestamp in filename
- Returns GCS URL in response

## Filename Format

Generated filenames follow this pattern:

**Main Images:**
```
main_image_{product}_{number}_{YYYYMMDD_HHMMSS}.png
```

**Infographic Images:**
```
infographic_{type}_{product}_{YYYYMMDD_HHMMSS}.jpg
```

Example:
- `main_image_coffee_maker_1_20260226_143025.png`
- `infographic_use_cases_coffee_maker_20260226_143025.jpg`

## Testing the Integration

### Test GCS Manager Directly

```bash
cd /home/ashutoshsingh/listro-imagen/backend
source ../.venv/bin/activate
python -m utils.gcs_manager
```

Expected output:
```
============================================================
🔧 GCS Manager Test
============================================================
✅ GCS client initialized
✅ Folder exists/is accessible
✅ Found N images in bucket
============================================================
```

### Test Image Generation

1. Start the backend server:
```bash
cd /home/ashutoshsingh/listro-imagen/backend
source ../.venv/bin/activate
python main.py
```

2. Generate an image via the frontend or API

3. Check the response:
   - It should include a `gcs_url` field
   - The URL should point to `listro-image-store` bucket

4. Verify in Google Cloud Console:
   - Navigate to Cloud Storage → Buckets → listro-image-store
   - Check the `Imagen_Images` folder structure

## API Response Examples

### Infographic Generation Response
```json
{
  "success": true,
  "image": "base64_encoded_image_data...",
  "gcs_url": "https://storage.googleapis.com/listro-image-store/Imagen_Images/infographics/use_cases/infographic_use_cases_product_20260226_143025.jpg",
  "message": "Image generated successfully"
}
```

### Image-Only Generation Response
```json
{
  "success": true,
  "image": "base64_encoded_image_data...",
  "gcs_url": "https://storage.googleapis.com/listro-image-store/Imagen_Images/main-images/main_image_product_1_20260226_143025.png",
  "message": "Image 1 generated successfully (no overlay)"
}
```

## Error Handling

If GCS upload fails:
- The image is **still returned to the client** (base64 encoded)
- A warning is logged: `"⚠️  Failed to upload to GCS, but returning image to client"`
- The `gcs_url` field will be empty string `""`
- The client can still use the base64 image

This ensures **graceful degradation** - no user-facing issues if GCS is temporarily unavailable.

## Troubleshooting

### "Service account file not found"
- Verify service-account.json exists at: `/home/ashutoshsingh/listro-imagen/backend/`
- Check file permissions: `ls -la service-account.json`

### "Bucket does not exist"
- Verify bucket name is correct: `listro-image-store`
- Check bucket exists in Google Cloud Console
- Verify service account has access to the bucket

### "Permission denied"
- Check service account has proper IAM roles
- Verify bucket permissions allow the service account to write objects
- Check bucket policy settings

### No GCS uploads, no errors
- Check backend logs for warnings about GCS
- Verify service-account.json is valid JSON
- Test with: `python -m utils.gcs_manager`

## Monitoring & Maintenance

### View Uploaded Images

In Google Cloud Console:
1. Go to Cloud Storage → Buckets → listro-image-store
2. Browse the `Imagen_Images` folder
3. Click on any image to view its URL and properties

### Delete Old Images

Use the GCS Manager function:
```python
from utils.gcs_manager import delete_image_from_gcs

# Delete specific image
delete_image_from_gcs("Imagen_Images/main-images/image_name.png")
```

Or through Google Cloud Console UI.

### Monitor Storage Usage

```bash
# Count images by type
gsutil ls -r gs://listro-image-store/Imagen_Images/ | wc -l

# Get folder size
gsutil du -sh gs://listro-image-store/Imagen_Images/
```

## Security Considerations

1. **Service Account Key:** Keep `service-account.json` secure
   - Never commit to version control
   - Use `.gitignore` to exclude it
   - Rotate keys periodically

2. **Bucket Permissions:** Follow principle of least privilege
   - Only grant necessary roles
   - Consider using bucket IAM instead of bucket policy

3. **Public URLs:** All images are publicly accessible by default
   - Customize bucket permissions if privacy needed
   - Use signed URLs for time-limited access

## Next Steps

1. ✅ Add service-account.json
2. ✅ Test GCS Manager
3. ✅ Generate test images
4. ✅ Verify uploads in Cloud Storage console
5. Consider: Implement image cleanup policies
6. Consider: Add CDN for faster image delivery

## Support

For issues:
- Check backend logs: `backend/flask.log` or `backend/flask_server.log`
- Review GCS Manager test output
- Check Google Cloud Console for bucket/permission issues
- Verify service account credentials are valid

---

**Last Updated:** February 26, 2026
**Integration Status:** ✅ Complete
