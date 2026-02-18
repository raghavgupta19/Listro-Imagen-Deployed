# Listro Imagen - Login Integration Guide

## Overview
This project has been set up to integrate with the **Listro** application for authentication. When a user logs in through Listro with "Imagen Resource" credentials, they will be redirected to this Imagen Dashboard after credential verification.

## Architecture

### Backend (Port 7000)
- **Purpose**: Authenticate users against Google Sheets and issue JWT tokens
- **Stack**: Node.js + Express + JWT
- **Key Endpoint**: `POST /auth/login`

### Frontend (Port 8000)
- **Purpose**: Display Imagen Dashboard after successful authentication
- **Stack**: React + Vite + React Router
- **Key Pages**:
  - `/login` - Login form (for direct access or testing)
  - `/dashboard?token=<JWT>` - Protected dashboard (requires JWT token)

## Login Flow

### Step-by-Step Process

1. **User initiates login in Listro** (external tool at port 3000)
   - User clicks "Sign in as Imagen Resource"
   - Enters email and password

2. **Listro sends credentials to Imagen Backend**
   - POST request to `http://localhost:7000/auth/login`
   - Payload: `{ email: "user@example.com", password: "password" }`

3. **Backend verifies credentials**
   - Fetches user data from Google Sheets
   - Compares password
   - Checks if account is active
   - Generates JWT token if valid

4. **Backend returns JWT token**
   - Response: `{ success: true, token: "<JWT_TOKEN>", user: { email: "..." } }`

5. **Listro redirects to Imagen Dashboard**
   - Redirects to: `http://localhost:8000/dashboard?token=<JWT_TOKEN>`

6. **Imagen Dashboard validates token**
   - Extracts token from URL query parameter
   - Verifies token with backend via `GET /auth/verify`
   - Displays welcome message and user info
   - Shows dashboard content

7. **User sees dashboard**
   - Email confirmation
   - Logout button
   - Image creation tools (to be implemented)

## Testing the Integration

### Option 1: Direct Login via Imagen Frontend
1. Navigate to `http://localhost:8000/login`
2. Enter credentials from Google Sheets
3. Click "Sign in to Imagen Resource"
4. You'll be redirected to the dashboard

### Option 2: Via Listro Integration
1. Open Listro application (localhost:3000)
2. Click "Sign in as Imagen Resource"
3. Enter credentials
4. You'll be redirected to Imagen Dashboard

## Google Sheets Setup

The user credentials are stored in a Google Sheet with the following structure:

| Email | Password | Active |
|-------|----------|--------|
| user@example.com | password123 | TRUE |
| admin@example.com | admin456 | TRUE |

### Configuration
- **Sheet ID**: `1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo`
- **Sheet Name**: `Listro Imagen | User Credentials`
- **Range**: `Users!A:C`

## Environment Variables

### Backend (.env)
```
JWT_SECRET=listro-imagen-secret-key-super-secure
JWT_EXPIRY=2h
PORT=7000
GOOGLE_SHEET_ID=1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo
GOOGLE_SHEET_NAME=Listro Imagen | User Credentials
GOOGLE_SHEET_RANGE=Users!A:C
```

## API Endpoints

### 1. Health Check
```
GET /health
Response: { status: "Backend is running", timestamp: "..." }
```

### 2. Login
```
POST /auth/login
Content-Type: application/json

Request:
{
  "email": "user@example.com",
  "password": "password123"
}

Response (Success):
{
  "success": true,
  "token": "eyJhbGc...",
  "user": {
    "email": "user@example.com"
  }
}

Response (Failure):
{
  "success": false,
  "error": "Invalid credentials"
}
```

### 3. Verify Token
```
GET /auth/verify
Authorization: Bearer <JWT_TOKEN>

Response (Success):
{
  "success": true,
  "user": {
    "email": "user@example.com"
  }
}

Response (Failure):
{
  "success": false,
  "error": "Invalid token"
}
```

## Running the Project

### Start Backend
```bash
cd backend
npm install
npm run dev
# Backend runs on http://localhost:7000
```

### Start Frontend
```bash
cd frontend
npm install
npm run dev
# Frontend runs on http://localhost:8000
```

## Troubleshooting

### "Cannot connect to Listro imagen auth server"
- Ensure backend is running on port 7000
- Check that CORS is enabled (it is by default for localhost:8000)
- Verify network connectivity

### "Invalid credentials"
- Check that credentials match the Google Sheet exactly
- Ensure the email in the sheet is in the correct format
- Verify the user's "Active" status is TRUE

### Token verification fails
- Token may have expired (default 2 hours)
- Try logging in again to get a new token
- Check JWT_SECRET matches between backend and frontend

### Backend cannot fetch from Google Sheets
- Verify the Google Sheet ID is correct
- Check that the sheet is publicly accessible (or API key is configured)
- Verify the sheet name and range match the configuration

## Security Notes

⚠️ **For Production Use**:
1. Use HTTPS instead of HTTP
2. Use a strong JWT_SECRET (not the current default)
3. Store credentials in environment variables securely
4. Consider using Google OAuth for better security
5. Implement rate limiting on login endpoint
6. Add CSRF protection
7. Use service accounts for Google Sheets access
8. Add logging and monitoring

## File Structure

```
listro-imagen/
├── backend/
│   ├── index.js          # Express server & routes
│   ├── auth.js           # JWT & authentication logic
│   ├── sheets.js         # Google Sheets integration
│   ├── package.json
│   └── .env              # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.jsx       # Main routing component
│   │   ├── pages/
│   │   │   ├── Login.jsx      # Login form page
│   │   │   ├── Dashboard.jsx  # Protected dashboard
│   │   │   └── Unauthorized.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Next Steps

1. ✅ Backend authentication setup
2. ✅ Frontend login & dashboard
3. ✅ Listro integration
4. ⏳ Add image creation tools to dashboard
5. ⏳ Database for storing generated images
6. ⏳ API endpoints for image operations
7. ⏳ User profile management

## Support

For issues or questions, check:
- Backend logs: `npm run dev` output
- Browser console: F12 in browser
- Network tab: Check API requests
