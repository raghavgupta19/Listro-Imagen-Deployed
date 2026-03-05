# Listro Imagen - Full Stack Application

An AI-powered image infographic generation platform with JWT authentication via Google Sheets.

**Three servers run together:**
| Server | Stack | Port | Purpose |
|--------|-------|------|---------|
| Python backend | Flask + Gemini AI | **7001** | Image generation, HTML overlay, AI infographics |
| Node.js backend | Express + JWT | **7000** | Authentication, Google Sheets, Seller/Claims API |
| Frontend | React + Vite | **8000** | User interface |

---

## 📋 Project Structure

```
listro-imagen/
├── backend/                         # Shared backend folder
│   ├── app.py                      # 🐍 Python Flask server (PORT 7001)
│   ├── index.js                    # 🟨 Node.js Express server (PORT 7000)
│   ├── requirements.txt            # Python dependencies
│   ├── package.json                # Node.js dependencies
│   ├── routes/                     # Flask API routes
│   ├── utils/                      # Overlay engine, icon engine, etc.
│   ├── templates/                  # Jinja2 HTML templates for infographics
│   ├── ai/                         # Gemini AI image generation
│   ├── auth.js                     # JWT generation & verification
│   ├── sheets.js                   # Google Sheets integration
│   └── service-account.json        # ⚠️ Google service account key
│
├── frontend/                        # React + Vite frontend (PORT 8000)
│   ├── src/
│   │   ├── api/
│   │   │   ├── imageGenerationApi.js  # Calls Python backend (7001)
│   │   │   └── listingsApi.js         # Calls Node.js backend (7000)
│   │   ├── pages/                     # React page components
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── vite.config.js              # Port 8000
│   └── package.json
│
├── .venv/                           # Python virtual environment
└── start_servers.sh                 # Quick-start script
```

---

## � Backend 1 — Python Flask (Image Generation, PORT 7001)

### Prerequisites
- Python 3.10+ installed
- Google Gemini API key

### Step 1: Create & Activate Virtual Environment

```bash
cd listro-imagen
python3 -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows
```

### Step 2: Install Python Dependencies

```bash
pip install -r backend/requirements.txt
python -m playwright install chromium
```

### Step 3: Configure Python Backend

Create `backend/config.py` or set environment variables:
```env
GEMINI_API_KEY=your-gemini-api-key
USE_HTML_OVERLAY=True
```

### Step 4: Run Python Backend

```bash
source .venv/bin/activate
cd backend
python app.py
```

**Expected output:**
```
✅ CONFIG LOADED - USE_HTML_OVERLAY=True
 * Running on http://0.0.0.0:7001
```

### Python API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/generate` | Generate AI infographic image |

---

## 🟨 Backend 2 — Node.js Express (Auth + Listings, PORT 7000)

### Prerequisites
- Node.js v16+ installed
- Google Sheets service account

### Step 1: Install Node.js Dependencies

```bash
cd backend
npm install
```

### Step 2: Configure Environment Variables

Create `backend/.env`:
```env
JWT_SECRET=your-super-secret-key-change-this-in-production
JWT_EXPIRY=2h
PORT=7000
GOOGLE_SHEET_ID=1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo
GOOGLE_SHEET_NAME=Listro Imagen | User Credentials
GOOGLE_SHEET_RANGE=Users!A:C
```

**Service Account:** Save your Google service account key as `backend/service-account.json`

### Step 3: Run Node.js Backend

**Development mode (auto-reload):**
```bash
cd backend
npm run dev
```

**Production mode:**
```bash
cd backend
npm start
```

**Expected output:**
```
🟦 Listro Imagen Backend running on http://localhost:7000
   - POST  /auth/login
   - GET   /api/sellers
   - GET   /api/claims
```

### Node.js API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | Login with Google Sheets credentials |
| GET | `/auth/verify` | Verify JWT token |
| GET | `/api/sellers` | Get all sellers |
| GET | `/api/sellers/:name/listings` | Get seller listings |
| GET | `/api/claims` | Get all claims |
| POST | `/api/claims` | Claim a listing |
| DELETE | `/api/claims/:asin` | Release a claim |

---

## 🟪 Frontend Setup (React + Vite, PORT 8000)

### Prerequisites
- Node.js v16+ installed

### Step 1: Install Frontend Dependencies

```bash
cd frontend
npm install
```

### Step 2: Run Frontend

```bash
cd frontend
npm run dev
```

**Expected output:**
```
VITE v5.x  ready in XXX ms

➜  Local:   http://localhost:8000/
```

### Step 3: Access the App

Open **http://localhost:8000** in your browser.

> The frontend calls:
> - **Python backend** at `http://localhost:7001` (image generation)
> - **Node.js backend** at `http://localhost:7000` (auth & listings)

---

## 🔑 Authentication Flow

### 1. User Logs In (In Main Listro App)
- User enters email and password in Listro app login page
- Listro app sends POST request to backend `/auth/login`

### 2. Backend Validates Credentials
- Backend reads from Google Sheets
- Checks email exists, password matches, and account is active
- Generates JWT token (valid for 2 hours)

### 3. Redirect to Dashboard
- Listro app redirects to:
```
http://localhost:8000/dashboard?token=<JWT_TOKEN>
```

### 4. Frontend Processes Token
- Dashboard.jsx extracts token from URL query parameter
- Optional: Calls backend `/auth/verify` to validate token
- If valid: Shows dashboard
- If invalid: Redirects to login page

---

## 🔗 Integration with Listro App

From your Listro app login page, after successful authentication, redirect with:

```javascript
// In Listro app (after successful login)
const token = /* JWT token from your backend */;
window.location.href = `http://localhost:8000/dashboard?token=${token}`;
```

Or from backend:

```javascript
res.json({
  success: true,
  redirectUrl: `http://localhost:8000/dashboard?token=${token}`
});
```

---

## � Quick Start — Run All Three Servers

Open **three separate terminals**:

**Terminal 1 — Python backend (image generation):**
```bash
cd listro-imagen
source .venv/bin/activate
cd backend
python app.py
```

**Terminal 2 — Node.js backend (auth & listings):**
```bash
cd listro-imagen/backend
npm run dev
```

**Terminal 3 — Frontend:**
```bash
cd listro-imagen/frontend
npm run dev
```

**Or use the quick-start script (background processes):**
```bash
cd listro-imagen
bash start_servers.sh
```

Once running:
| Service | URL |
|---------|-----|
| Frontend | http://localhost:8000 |
| Python API | http://localhost:7001/health |
| Node.js API | http://localhost:7000/auth/login |

**Stop all servers:**
```bash
pkill -f 'python.*app.py' && pkill -f 'node.*index.js' && pkill -f 'node.*vite'
```

---

## 🔄 Token Extraction (Frontend)

The Dashboard component extracts JWT from URL:

```javascript
// Extract token from URL query parameter
const params = new URLSearchParams(window.location.search);
const token = params.get('token');

// Call backend to verify (optional)
axios.get('http://localhost:7000/auth/verify', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});
```

---

## 🛡️ Security Considerations

### Backend
- ✅ Store `JWT_SECRET` in `.env` (never commit to git)
- ✅ Validate all inputs
- ✅ Use HTTPS in production (not just HTTP)
- ✅ Implement rate limiting for `/auth/login`
- ✅ Use service account for private Google Sheets
- ✅ Set JWT expiry to reasonable time (2 hours)

### Frontend
- ✅ Extract token from URL (one-time use)
- ✅ Don't expose token in console logs in production
- ✅ Verify token with backend before showing sensitive data
- ✅ Handle token expiry gracefully

### Google Sheets
- ✅ Never store plain-text passwords in production
- ✅ Consider using hashed passwords or OAuth
- ✅ Restrict sheet access (service account or public read-only)
- ✅ Use columns with headers: `email | password | active`

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check if port 7000 is available
lsof -i :7000
# Kill process on port 7000 if needed
kill -9 <PID>
```

### Frontend won't start
```bash
# Check if port 8000 is available
lsof -i :8000
# Clear Vite cache
rm -rf frontend/node_modules/.vite
```

### Google Sheets not accessible
- Verify sheet is publicly accessible (or service account has access)
- Check `GOOGLE_SHEET_ID` matches actual sheet ID
- Verify sheet name matches exactly: `Listro Imagen | User Credentials`
- Check tab name is `Users`

### Token verification fails
- Ensure backend is running on port 7000
- Check CORS is enabled (should be by default)
- Verify token is being sent in `Authorization` header

### CORS errors
- Frontend should add header: `Authorization: Bearer ${token}`
- Backend has CORS enabled for `http://localhost:8000`

---

## 📝 Environment Variables Explained

### Backend `.env`
```env
JWT_SECRET              # Secret key for signing JWT tokens (change this!)
JWT_EXPIRY              # Token expiry time (e.g., "2h", "24h")
PORT                    # Backend server port (default: 7000)
GOOGLE_SHEET_ID         # Google Sheet ID containing user credentials
GOOGLE_SHEET_NAME       # Sheet tab name (e.g., "Listro Imagen | User Credentials")
GOOGLE_SHEET_RANGE      # Column range (e.g., "Users!A:C")
```

---

## 🚀 Deployment

### Heroku (Backend)
```bash
# Create Heroku app
heroku create listro-imagen-backend

# Set environment variables
heroku config:set JWT_SECRET=your-secret-key

# Deploy
git push heroku main
```

### Vercel (Frontend)
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel
```

### Environment URLs
- Update backend API calls to use production URL
- Update CORS origin to production domain
- Update redirect URLs in frontend

---

## 📞 Support

For issues or questions:
1. Check that both servers are running
2. Verify JWT_SECRET in `.env` is set
3. Check Google Sheets is accessible
4. Review browser console for errors
5. Check backend logs for error details

---

## 📜 License

MIT

---

**Last Updated:** February 20, 2026
