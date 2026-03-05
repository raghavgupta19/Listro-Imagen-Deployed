# How to Use Private Backends with Public Frontend

## Problem Solved ✅

You have:
- ✅ **Frontend**: Public on Cloud Run (accessible from internet)
- ✅ **Node.js Backend**: Public on Cloud Run (gateway for frontend)
- ✅ **Python Backend**: **PRIVATE** on Cloud Run (not accessible from internet)

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Internet (Public)                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│    ┌──────────────────────────────────┐                        │
│    │  Frontend (React)                │                        │
│    │  https://listro-frontend-...     │                        │
│    └──────────────────────────────────┘                        │
│              ↓ All API calls              │                    │
│    ┌──────────────────────────────────┐                        │
│    │  Node.js Backend (PUBLIC)        │                        │
│    │  https://listro-node-backend-... │                        │
│    └──────────────────────────────────┘                        │
│           ↓ Internal DNS resolution                            │
└───────────────────────────────────────────────────────────────────┘
                           ↓ (Cloud Run network)
┌─────────────────────────────────────────────────────────────────┐
│              Google Cloud Run Private Network                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│    ┌──────────────────────────────────┐                        │
│    │  Python Backend (PRIVATE)        │                        │
│    │  http://listro-python-backend    │                        │
│    │  (Only accessible via internal   │                        │
│    │   DNS from other Cloud Run svcs) │                        │
│    └──────────────────────────────────┘                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## How It Works

1. **Frontend** makes ALL API calls to the **Node.js backend** (public)
2. **Node.js backend** acts as a gateway:
   - Handles auth, listings, claims directly
   - **Proxies** image generation requests to Python backend
3. **Python backend** stays completely private:
   - Accessible only via internal Cloud Run DNS: `http://listro-python-backend:7001`
   - Cannot be reached from the internet
   - No security exposure

## Key Changes Made

### 1. Node.js Backend (`backend/index.js`)
Added 4 new proxy endpoints:
```javascript
POST /api/generate                 → Proxies to Python /generate
POST /api/generate-image-only      → Proxies to Python /api/generate-image-only
POST /api/approve-image            → Proxies to Python /api/approve-image
GET  /api/python-health            → Checks Python backend status
```

Environment variable used:
```javascript
PYTHON_BACKEND_URL = process.env.PYTHON_BACKEND_URL || 'http://listro-python-backend:7001'
```

### 2. Frontend API Configuration
Updated both API files to use Node.js backend:
- `frontend/src/api/imageGenerationApi.js` - Changed from Python to Node.js URL
- `frontend/src/api/imageOnlyApi.js` - Changed from Python to Node.js URL

**Before:**
```javascript
const API_BASE_URL = 'https://listro-imagen-py-backend-...';
```

**After:**
```javascript
const API_BASE_URL = 'https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app';
```

### 3. Deployment Script (`deploy.sh`)
Updated to:
- ✅ Keep **Node.js public**: `--allow-unauthenticated`
- ✅ Make **Python private**: `--no-allow-unauthenticated`
- ✅ Pass **internal URL** to Node.js: `PYTHON_BACKEND_URL=http://listro-python-backend:7001`

## Deployment Steps

### Option A: Full Redeploy (Recommended)
```bash
cd /home/ashutoshsingh/listro-imagen
bash deploy.sh
```

This will:
1. Build and push Node.js backend Docker image
2. Deploy Node.js backend as **PUBLIC**
3. Build and push Python backend Docker image
4. Deploy Python backend as **PRIVATE**
5. Build frontend with correct backend URLs
6. Deploy frontend as public

### Option B: Manual GCP CLI Commands

**Make Python backend private:**
```bash
gcloud run services update listro-python-backend \
  --no-allow-unauthenticated \
  --region=asia-south1 \
  --project=ops-excellence
```

**Update Node.js backend with Python backend URL:**
```bash
gcloud run services update listro-node-backend \
  --set-env-vars="PYTHON_BACKEND_URL=http://listro-python-backend:7001" \
  --region=asia-south1 \
  --project=ops-excellence
```

## Verification

### 1. Check Service Accessibility
```bash
# Node.js (should return data)
curl https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app/api/sellers

# Python (should fail - private)
curl https://listro-imagen-py-backend-648176215467.asia-south1.run.app/health
# Expected: 403 Forbidden or 401 Unauthorized
```

### 2. Check Python Health from Node.js
```bash
curl https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app/api/python-health
# Expected: { "success": true, "status": "..." }
```

### 3. Check Frontend
- Open `https://listro-frontend-...` (the public frontend URL)
- Try generating an image
- Frontend → Node.js (public) → Python (private, via internal DNS)

## Security Benefits

| Component | Before | After |
|-----------|--------|-------|
| **Frontend** | Public ✅ | Public ✅ |
| **Node.js** | Public ✅ | Public ✅ |
| **Python** | Public ❌ (exposed) | Private ✅ (protected) |
| **Network** | Open to internet | Cloud Run internal network |

### Attack Surface Reduced
- ❌ Before: Attacker could directly call Python API
- ✅ After: Python only accessible from Node.js (internal)
- ✅ All requests go through Node.js gateway (can add authentication, logging, rate limiting)

## Troubleshooting

### Issue: "Python backend is not responding"
**Possible causes:**
1. Python backend crashed or not running
2. Network connectivity issue between services

**Solutions:**
```bash
# Check Python backend logs
gcloud run logs read listro-python-backend --limit 100 --region=asia-south1

# Check Node.js logs for proxy errors
gcloud run logs read listro-node-backend --limit 100 --region=asia-south1

# Manually test Python health
# From Node.js pod (internal):
# curl http://listro-python-backend:7001/health
```

### Issue: Image generation returns 500 error
1. Check Python backend logs
2. Verify Python backend is deployed
3. Check PYTHON_BACKEND_URL environment variable on Node.js:
```bash
gcloud run services describe listro-node-backend \
  --region=asia-south1 --format="value(spec.template.spec.containers[0].env)"
```

### Issue: Frontend can't reach Node.js backend
1. Ensure Node.js is deployed as public: `--allow-unauthenticated`
2. Check frontend environment variables:
```bash
# Check build args used
gcloud run services describe listro-frontend --region=asia-south1
```

## Environment Variables Cheatsheet

### Node.js Backend
```env
NODE_ENV=production
PROJECT_ID=ops-excellence
GOOGLE_SHEET_ID=1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo
PYTHON_BACKEND_URL=http://listro-python-backend:7001
```

### Python Backend
```env
PROJECT_ID=ops-excellence
USE_HTML_OVERLAY=false
PYTHONUNBUFFERED=1
```

### Frontend Build Args
```env
VITE_API_URL=https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app
VITE_NODE_API_URL=https://listro-imagen-nodebackend-mzhpbbuvma-el.a.run.app
```

## Summary

| Step | Status | What Happens |
|------|--------|--------------|
| 1 | ✅ Frontend calls Node.js (public) | User requests reach public endpoint |
| 2 | ✅ Node.js receives auth/listing requests | Gateway handles directly or proxies |
| 3 | ✅ Node.js proxies image requests to Python | Uses internal Cloud Run DNS |
| 4 | ✅ Python generates images (private, safe) | No internet exposure, protected |
| 5 | ✅ Python returns image to Node.js | Via internal network |
| 6 | ✅ Node.js returns image to frontend | Response sent to client |

**Your system is now secure and scalable!** 🎉
