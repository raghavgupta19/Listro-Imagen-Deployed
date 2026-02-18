# Listro Imagen - Full Stack Application

A complete full-stack application for image creation workspace with JWT authentication via Google Sheets.

**This is a SEPARATE application from the main Listro app** - it only handles image creation and management after users are authenticated.

---

## 📋 Project Structure

```
listro-imagen/
├── backend/                      # Node.js + Express backend (PORT: 7000)
│   ├── index.js                 # Main server file with Express setup
│   ├── auth.js                  # JWT generation & token verification
│   ├── sheets.js                # Google Sheets API integration
│   ├── package.json             # Dependencies
│   ├── .env.example             # Environment template
│   └── .env                     # ⚠️ Create this (copy from .env.example)
│
├── frontend/                     # React + Vite frontend (PORT: 8000)
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx   # Main dashboard (token extraction & display)
│   │   │   └── Unauthorized.jsx # Error page
│   │   ├── App.jsx              # Router setup
│   │   ├── main.jsx             # React entry point
│   │   └── index.css            # Global styles
│   ├── index.html               # HTML template
│   ├── vite.config.js           # Vite configuration (port 8000)
│   └── package.json             # Dependencies
│
└── README.md                      # This file
```

---

## 🟦 Backend Setup (Node.js + Express)

### Prerequisites
- Node.js v16+ installed
- npm or yarn

### Step 1: Install Backend Dependencies

```bash
cd backend
npm install
```

This installs:
- `express` - Web server framework
- `cors` - Cross-Origin Resource Sharing
- `jsonwebtoken` - JWT token generation
- `dotenv` - Environment variables
- `googleapis` - Google Sheets API

### Step 2: Configure Environment Variables

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
JWT_SECRET=your-super-secret-key-change-this-in-production
JWT_EXPIRY=2h
PORT=7000
GOOGLE_SHEET_ID=1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo
GOOGLE_SHEET_NAME=Listro Imagen | User Credentials
GOOGLE_SHEET_RANGE=Users!A:C
```

**🔒 Important:**
- Change `JWT_SECRET` to a strong random string in production
- Keep `.env` file secure and never commit it to version control

### Step 3: Setup Google Sheets Access

The backend reads user credentials from:
- **Google Sheet ID:** `1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo`
- **Sheet Name:** `Listro Imagen | User Credentials`
- **Tab:** `Users`
- **Columns:** `email | password | active`

**Sheet Format:**
| email | password | active |
|-------|----------|--------|
| user1@example.com | password123 | TRUE |
| user2@example.com | mypassword | 1 |
| user3@example.com | test | FALSE |

#### Option A: Public Sheet (Easiest)
If the Google Sheet is publicly accessible (anyone with link can view):
- Sheets API will work without additional auth
- Make sure the sheet is marked as "Viewer" or "Editor" access

#### Option B: Service Account (Recommended for Production)
For private sheets or production use:
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a Service Account
3. Download service account JSON key
4. Save as `backend/service-account.json`
5. Update `sheets.js` to use service account auth
6. Add service account email as editor to the Google Sheet

### Step 4: Run Backend Server

**Development mode (with auto-reload):**
```bash
npm run dev
```

**Production mode:**
```bash
npm start
```

**Expected output:**
```
🟦 Listro Imagen Backend running on http://localhost:7000
   - POST  /auth/login       → User login with Google Sheets credentials
   - GET   /auth/verify      → Verify JWT token
   - GET   /health           → Health check
```

### Backend API Endpoints

#### 1. Health Check
```bash
GET http://localhost:7000/health
```
Response:
```json
{ "status": "Backend is running", "timestamp": "2026-01-31T..." }
```

#### 2. Login
```bash
POST http://localhost:7000/auth/login
Content-Type: application/json

{
  "email": "user1@example.com",
  "password": "password123"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "email": "user1@example.com"
  }
}
```

**Error Response (401):**
```json
{
  "success": false,
  "error": "Invalid credentials"
}
```

#### 3. Verify Token (Optional)
```bash
GET http://localhost:7000/auth/verify
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Success Response (200):**
```json
{
  "success": true,
  "user": {
    "email": "user1@example.com"
  }
}
```

---

## 🟪 Frontend Setup (React + Vite)

### Prerequisites
- Node.js v16+ installed
- npm or yarn

### Step 1: Install Frontend Dependencies

```bash
cd frontend
npm install
```

This installs:
- `react` - UI library
- `react-dom` - React DOM renderer
- `react-router-dom` - Client-side routing
- `vite` - Lightning-fast build tool
- `@vitejs/plugin-react` - Vite React support
- `axios` - HTTP client (optional, for API calls)

### Step 2: Run Frontend Server

**Development mode (with hot reload):**
```bash
npm run dev
```

**Expected output:**
```
VITE v5.0.8  ready in XXX ms

➜  Local:   http://localhost:8000/
➜  press h to show help
```

### Step 3: Access Dashboard

Frontend automatically starts at: **http://localhost:8000**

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

## 📦 Complete Setup Script

Run all steps at once:

```bash
# Backend
cd backend
npm install
cp .env.example .env
# Edit .env with your JWT_SECRET and Google Sheets info
npm run dev

# In another terminal - Frontend
cd frontend
npm install
npm run dev
```

Then:
1. Backend runs on: http://localhost:7000
2. Frontend runs on: http://localhost:8000
3. Access: http://localhost:8000/dashboard?token=YOUR_JWT_TOKEN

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

**Last Updated:** January 31, 2026
