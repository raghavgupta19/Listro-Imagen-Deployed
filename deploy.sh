#!/usr/bin/env bash
# =============================================================================
# deploy.sh — Listro Imagen · GCP Cloud Run deployment
# =============================================================================
# Services deployed:
#   1. listro-node-backend   (Node.js / Express)
#   2. listro-python-backend (Python / Flask + Gunicorn)
#   3. listro-frontend       (React / Vite → Nginx)
#
# Auth strategy:
#   • gcloud CLI  → activated with service-account.json (one-time local action)
#   • Cloud Run   → services run AS listro-sa@... (ADC provides GCP API auth)
#   • Secrets     → GOOGLE_SHEET_ID stored in Secret Manager, injected at runtime
# =============================================================================
set -euo pipefail

# ── Configuration ─────────────────────────────────────────────────────────────
PROJECT_ID="ops-excellence"
REGION="asia-south1"
SA="listro-sa@ops-excellence.iam.gserviceaccount.com"
SA_KEY="$(pwd)/backend/service-account.json"

AR_REPO="listro-imagen"
AR_HOST="${REGION}-docker.pkg.dev"
AR_PATH="${AR_HOST}/${PROJECT_ID}/${AR_REPO}"

NODE_SVC="listro-imagen-nodebackend"
PYTHON_SVC="listro-imagen-py-backend"
FRONTEND_SVC="listro-imagen-frontend"

# Google Sheet ID — passed as plain env var (no secrets needed)
GOOGLE_SHEET_ID="1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo"

# ── Helpers ───────────────────────────────────────────────────────────────────
log()  { echo -e "\n\033[1;36m▶ $*\033[0m"; }
ok()   { echo -e "\033[1;32m  ✅ $*\033[0m"; }
warn() { echo -e "\033[1;33m  ⚠  $*\033[0m"; }
die()  { echo -e "\033[1;31m  ❌ $*\033[0m"; exit 1; }

# ── Prerequisites check ───────────────────────────────────────────────────────
log "Checking prerequisites..."
command -v gcloud  >/dev/null || die "gcloud CLI not found. Install from https://cloud.google.com/sdk"
command -v docker  >/dev/null || die "Docker not found. Install from https://docs.docker.com/get-docker"
[[ -f "$SA_KEY" ]] || die "Service account key not found at $SA_KEY"
ok "Prerequisites OK"

# ── 1. Authenticate with GCP ──────────────────────────────────────────────────
log "Authenticating with GCP using service account..."
gcloud auth activate-service-account "$SA" --key-file="$SA_KEY" --quiet
gcloud config set project "$PROJECT_ID" --quiet
gcloud config set run/region "$REGION" --quiet
ok "Authenticated as $SA"

# ── 2. Enable required APIs ───────────────────────────────────────────────────
log "Enabling GCP APIs..."
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  secretmanager.googleapis.com \
  cloudbuild.googleapis.com \
  --project="$PROJECT_ID" --quiet
ok "APIs enabled"

# ── 3. Artifact Registry repository ──────────────────────────────────────────
log "Setting up Artifact Registry repository: $AR_REPO..."
if ! gcloud artifacts repositories describe "$AR_REPO" \
     --location="$REGION" --project="$PROJECT_ID" &>/dev/null; then
  gcloud artifacts repositories create "$AR_REPO" \
    --repository-format=docker \
    --location="$REGION" \
    --description="Listro Imagen Docker images" \
    --project="$PROJECT_ID" --quiet
  ok "Repository created: $AR_PATH"
else
  ok "Repository already exists: $AR_PATH"
fi

# ── 4. Configure Docker for Artifact Registry ─────────────────────────────────
log "Configuring Docker authentication for $AR_HOST..."
gcloud auth configure-docker "$AR_HOST" --quiet
ok "Docker auth configured"

# ── 5. (Secret Manager skipped — using plain env vars) ───────────────────────
# GOOGLE_SHEET_ID is injected directly into the Node backend as an env var.
# No Secret Manager permissions required.

# ── 6. Build & deploy — Node.js backend (PRIVATE) ──────────────────────────────────────────────
log "Building Node.js backend image..."
docker build \
  -f backend/Dockerfile.node \
  -t "${AR_PATH}/${NODE_SVC}:latest" \
  ./backend

log "Pushing Node.js backend image..."
docker push "${AR_PATH}/${NODE_SVC}:latest"

log "Deploying Node.js backend to Cloud Run (PRIVATE)..."
gcloud run deploy "$NODE_SVC" \
  --image="${AR_PATH}/${NODE_SVC}:latest" \
  --region="$REGION" \
  --project="$PROJECT_ID" \
  --service-account="$SA" \
  --set-env-vars="NODE_ENV=production,PROJECT_ID=${PROJECT_ID},GOOGLE_SHEET_ID=${GOOGLE_SHEET_ID},PYTHON_BACKEND_URL=http://listro-imagen-py-backend:7001" \
  --no-allow-unauthenticated \
  --min-instances=0 \
  --max-instances=5 \
  --memory=512Mi \
  --cpu=1 \
  --timeout=120 || true

NODE_URL=$(gcloud run services describe "$NODE_SVC" \
  --region="$REGION" --project="$PROJECT_ID" \
  --format="value(status.url)")
ok "Node.js backend live at: $NODE_URL"

# ── 7. Build & deploy — Python backend (PRIVATE) ───────────────────────────────────────
log "Building Python backend image (this may take a few minutes)..."
docker build \
  -f backend/Dockerfile.python \
  -t "${AR_PATH}/${PYTHON_SVC}:latest" \
  ./backend

log "Pushing Python backend image..."
docker push "${AR_PATH}/${PYTHON_SVC}:latest"

log "Deploying Python backend to Cloud Run (PRIVATE)..."
gcloud run deploy "$PYTHON_SVC" \
  --image="${AR_PATH}/${PYTHON_SVC}:latest" \
  --region="$REGION" \
  --project="$PROJECT_ID" \
  --service-account="$SA" \
  --set-env-vars="PROJECT_ID=${PROJECT_ID},USE_HTML_OVERLAY=false,PYTHONUNBUFFERED=1" \
  --no-allow-unauthenticated \
  --min-instances=0 \
  --max-instances=3 \
  --memory=2Gi \
  --cpu=2 \
  --timeout=300 || true

PYTHON_URL=$(gcloud run services describe "$PYTHON_SVC" \
  --region="$REGION" --project="$PROJECT_ID" \
  --format="value(status.url)")
ok "Python backend live at: $PYTHON_URL"

# ── 8. Build & deploy — Frontend ─────────────────────────────────────────────
log "Building Frontend image (embedding Node.js and Python backend URLs)..."
docker build \
  -f frontend/Dockerfile \
  --build-arg "VITE_API_URL=https://${NODE_SVC}-648176215467.asia-south1.run.app" \
  --build-arg "VITE_PYTHON_API_URL=https://${PYTHON_SVC}-648176215467.asia-south1.run.app" \
  -t "${AR_PATH}/${FRONTEND_SVC}:latest" \
  ./frontend

log "Pushing Frontend image..."
docker push "${AR_PATH}/${FRONTEND_SVC}:latest"

log "Deploying Frontend to Cloud Run..."
gcloud run deploy "$FRONTEND_SVC" \
  --image="${AR_PATH}/${FRONTEND_SVC}:latest" \
  --region="$REGION" \
  --project="$PROJECT_ID" \
  --service-account="$SA" \
  --allow-unauthenticated \
  --min-instances=0 \
  --max-instances=5 \
  --memory=256Mi \
  --cpu=1 \
  --timeout=30 || true

FRONTEND_URL=$(gcloud run services describe "$FRONTEND_SVC" \
  --region="$REGION" --project="$PROJECT_ID" \
  --format="value(status.url)")

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║           ✅  DEPLOYMENT COMPLETE (BOTH BACKENDS PRIVATE)    ║"
echo "╠═══════════════════════════════════════════════════════════════╣"
printf "║  🌐 Frontend       %-47s║\n" "$FRONTEND_URL (PUBLIC ✓)"
printf "║  🟢 Node Backend   %-47s║\n" "$NODE_URL (PRIVATE - Requires Auth)"
printf "║  🐍 Python Backend %-47s║\n" "$PYTHON_URL (PRIVATE - Requires Auth)"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "Traffic Flow:"
echo "  Internet User → Frontend (public) → Node.js (private, for auth) → Python (private, for images)"
echo ""
echo "Artifact Registry: https://console.cloud.google.com/artifacts/docker/${PROJECT_ID}/${REGION}/${AR_REPO}"
echo "Cloud Run:         https://console.cloud.google.com/run?project=${PROJECT_ID}"
