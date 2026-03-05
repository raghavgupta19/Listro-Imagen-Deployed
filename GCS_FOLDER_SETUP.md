# GCS Folder Setup - Quick Start

## 📋 Before You Start

Make sure you have:
1. ✅ Service account JSON file from Google Cloud Console
2. ✅ google-cloud-storage installed (already done)
3. ✅ Access to your GCS bucket: `listro-image-store`

---

## 🚀 Setup Steps

### Step 1: Place Service Account JSON

```bash
# Copy your service-account.json to the backend folder:
cp /path/to/your/service-account.json \
   /home/ashutoshsingh/listro-imagen/backend/service-account.json

# Verify it's there:
ls -la /home/ashutoshsingh/listro-imagen/backend/service-account.json
```

### Step 2: Run the Setup Script

```bash
cd /home/ashutoshsingh/listro-imagen/backend
source ../.venv/bin/activate
python setup_gcs_folders.py
```

### Step 3: Expected Output

You should see something like:

```
============================================================
🚀 GCS FOLDER STRUCTURE SETUP
============================================================

✅ Found service account file: /home/ashutoshsingh/listro-imagen/backend/service-account.json
✅ GCS client initialized successfully
✅ Bucket exists: listro-image-store

============================================================
📁 Creating folder structure...
============================================================

✅ Created folder: Imagen_Images/
✅ Created folder: Imagen_Images/main-images/
✅ Created folder: Imagen_Images/infographics/use_cases/
✅ Created folder: Imagen_Images/infographics/ingredients/
✅ Created folder: Imagen_Images/infographics/statistics/
✅ Created folder: Imagen_Images/infographics/quote/
✅ Created folder: Imagen_Images/infographics/comparison/

============================================================
🔍 Verifying folder structure...
============================================================

✅ Found 7 folders/objects:
   • main-images/
   • infographics/use_cases/
   • infographics/ingredients/
   • infographics/statistics/
   • infographics/quote/
   • infographics/comparison/

============================================================
📊 SETUP SUMMARY
============================================================

Bucket: listro-image-store
Main Folder: Imagen_Images/

Subfolders created:
├── main-images/
└── infographics/
    ├── use_cases/
    ├── ingredients/
    ├── statistics/
    ├── quote/
    └── comparison/

============================================================
🎉 NEXT STEPS
============================================================

1. Start the backend server:
   python main.py

2. Generate an image via the frontend

3. Verify the image appears in:
   Cloud Storage → listro-image-store → Imagen_Images/

============================================================

✅ SETUP COMPLETE!
   Your folder structure is ready for image uploads.
```

---

## ✅ Verification

After running the script, verify in Google Cloud Console:

1. Go to: https://console.cloud.google.com/storage/edit-bucket/listro-image-store?project=ops-excellence
2. Click on **Files** or browse the bucket
3. You should see the `Imagen_Images/` folder
4. Expand it to verify all subfolders exist

---

## 🐛 Troubleshooting

### "Service account file not found"
```bash
# Make sure the file is in the right location:
ls -la /home/ashutoshsingh/listro-imagen/backend/service-account.json

# If not there, copy it:
cp /your/path/service-account.json \
   /home/ashutoshsingh/listro-imagen/backend/
```

### "Bucket does not exist"
- Verify bucket name is exactly: `listro-image-store`
- Check you have access to the bucket
- Verify service account has Storage roles

### "Permission denied"
- Check IAM roles for service account:
  - `storage.objectCreator` (minimum)
  - `storage.objectViewer`
  - Or: `storage.admin`

### Script runs but no folders appear
- Check Cloud Storage console
- Refresh the page (F5)
- Folders may be created but not visible immediately

---

## 📚 What This Script Does

✅ Checks service account JSON exists
✅ Initializes GCS client with credentials
✅ Verifies bucket exists and is accessible
✅ Creates main folder: `Imagen_Images/`
✅ Creates 6 subfolders for organized image storage
✅ Verifies all folders were created successfully
✅ Provides clear feedback and next steps

---

## 🎯 What Gets Created

```
listro-image-store/ (your bucket)
└── Imagen_Images/ (newly created)
    ├── main-images/
    │   └── (main product images will be stored here)
    └── infographics/
        ├── use_cases/          (Use Cases infographics)
        ├── ingredients/        (Key Ingredients infographics)
        ├── statistics/         (Statistics infographics)
        ├── quote/              (Marketing Quote infographics)
        └── comparison/         (Comparison infographics)
```

---

## ✨ After Setup

Once folders are created:

1. **Start backend:**
   ```bash
   cd /home/ashutoshsingh/listro-imagen
   source .venv/bin/activate
   python backend/main.py
   ```

2. **Generate images:**
   - Use the frontend to create images
   - Images auto-upload to GCS

3. **Verify uploads:**
   - Check Cloud Storage console
   - Images organized by type automatically

---

## 📞 Need Help?

- **Setup issues:** Check `GCS_SETUP_GUIDE.md`
- **API questions:** Check `FRONTEND_GCS_INTEGRATION.md`
- **Technical details:** Check `GCS_INTEGRATION_SUMMARY.md`

---

**Status:** Ready to use
**Time to complete:** 2-3 minutes
