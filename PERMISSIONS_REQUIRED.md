# ⚠️ Action Required: Grant IAM Permissions

## Service Account Identified

✅ **Email:** listro-sa@ops-excellence.iam.gserviceaccount.com  
✅ **Project:** ops-excellence  
✅ **Status:** Ready, but needs permissions

---

## 🔐 Required Permissions

The service account needs access to create folders in the GCS bucket. You need to grant these IAM roles:

### Required Roles:
1. **Storage Object Creator** (`roles/storage.objectCreator`)
2. **Storage Object Viewer** (`roles/storage.objectViewer`)

**OR** grant the broader role:
- **Storage Admin** (`roles/storage.admin`)

---

## 🚀 How to Grant Permissions (2 Minutes)

### Step 1: Open IAM Console
Go to: https://console.cloud.google.com/iam-admin/iam?project=ops-excellence

### Step 2: Find the Service Account
- Look for: `listro-sa@ops-excellence.iam.gserviceaccount.com`
- Click the pencil icon to "Edit Principal"

### Step 3: Add Roles
1. Click "Add Another Role"
2. Search for: `Storage Object Creator`
3. Select it
4. Click "Add Another Role" again
5. Search for: `Storage Object Viewer`
6. Select it
7. Click "Save"

### Step 4: Wait for Propagation
- IAM changes take 30-60 seconds to propagate
- Wait at least 30 seconds

### Step 5: Run Setup Script Again
Once permissions are granted, run:

```bash
cd /home/ashutoshsingh/listro-imagen/backend
source ../.venv/bin/activate
python setup_gcs_folders.py
```

---

## 🎯 What Will Happen

Once you grant the permissions and run the script, it will automatically create:

```
listro-image-store/
└── Imagen_Images/
    ├── main-images/
    └── infographics/
        ├── use_cases/
        ├── ingredients/
        ├── statistics/
        ├── quote/
        └── comparison/
```

---

## ⏱️ Estimated Time

- Granting permissions: 2 minutes
- Script execution: 30 seconds
- **Total: ~3 minutes**

---

## 📚 Alternative: Quick Verification

If you want to verify the permissions are correct before running the script, use this command:

```bash
cd /home/ashutoshsingh/listro-imagen/backend
source ../.venv/bin/activate
python << 'EOF'
from google.cloud import storage
from google.oauth2 import service_account
import os

print("🔍 Testing permissions...")

# Load credentials
creds = service_account.Credentials.from_service_account_file('service-account.json')
client = storage.Client(credentials=creds)

# Try to access bucket
try:
    bucket = client.bucket('listro-image-store')
    if bucket.exists():
        print("✅ Bucket access: SUCCESS")
        print("✅ Permissions are correctly configured!")
    else:
        print("❌ Bucket does not exist")
except Exception as e:
    print(f"❌ Bucket access failed: {e}")
    print("⚠️  Please grant Storage Object Creator and Viewer roles")

EOF
```

---

## 🎉 Ready?

1. Grant permissions to the service account
2. Wait 30 seconds
3. Run the setup script
4. Done! Folder structure created automatically

The service account is ready, just needs the IAM roles! 🚀
