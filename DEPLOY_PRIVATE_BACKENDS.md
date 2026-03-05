# Quick Start: Deploy with Private Backends

## TL;DR - What Changed

You can now have a **public frontend + public Node.js gateway + PRIVATE Python backend** setup.

### Changes Made:
1. ✅ **Node.js backend** now proxies image generation to Python
2. ✅ **Frontend** now calls Node.js for all requests (including image generation)
3. ✅ **Python backend** will be marked as private in deployment
4. ✅ **Internal DNS** allows Node.js → Python communication without exposing Python to internet

## Deploy Right Now

```bash
cd /home/ashutoshsingh/listro-imagen
bash deploy.sh
```

**That's it!** The script will:
- Make Node.js public ✅
- Make Python private ✅
- Configure internal communication ✅

## How to Test

### 1. Frontend Works
Visit: `https://listro-frontend-...` (the URL shown after deployment)
- Login should work
- Image generation should work

### 2. Python is Private (Unreachable)
```bash
# This should FAIL (Forbidden)
curl https://listro-imagen-py-backend-648176215467.asia-south1.run.app/health
```

### 3. Python via Node.js Works (Internal)
```bash
# This should SUCCEED
curl https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app/api/python-health
```

## Architecture

```
Internet User
    ↓
Frontend (PUBLIC)
    ↓
Node.js Backend (PUBLIC) ← Gateway
    ↓
Python Backend (PRIVATE) ← Protected
```

## Files Modified

| File | Change |
|------|--------|
| `backend/index.js` | Added 4 proxy endpoints for image generation |
| `frontend/src/api/imageGenerationApi.js` | Changed to call Node.js backend |
| `frontend/src/api/imageOnlyApi.js` | Changed to call Node.js backend |
| `deploy.sh` | Python: `--no-allow-unauthenticated`, Node.js: `PYTHON_BACKEND_URL=...` |

## More Details

See [PRIVATE_BACKENDS_GUIDE.md](./PRIVATE_BACKENDS_GUIDE.md) for:
- Complete architecture diagram
- Troubleshooting guide
- Security benefits explained
- Environment variables reference
