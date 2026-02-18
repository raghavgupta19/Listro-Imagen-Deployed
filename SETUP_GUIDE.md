# Setup Guide for New Contributors

Welcome! This guide will help you set up the Listro Imagen project on your local machine.

## Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **npm** or **yarn**
- **Google Cloud Platform account** (for image generation)
- **Google Sheets API access** (for data management)

## Required Sensitive Files

These files are **NOT** included in the repository for security reasons. You need to create them yourself:

### 1. `backend/service-account.json`

This is your Google Cloud service account key file.

**How to get it:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project or create a new one
3. Navigate to **IAM & Admin** > **Service Accounts**
4. Create a new service account or select an existing one
5. Click **Keys** > **Add Key** > **Create New Key**
6. Choose **JSON** format and download
7. Rename it to `service-account.json` and place it in the `backend/` directory

**Required APIs to enable:**
- Vertex AI API
- BigQuery API
- Google Sheets API

**Example structure:**
```json
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "your-private-key-id",
  "private_key": "your-private-key",
  "client_email": "your-service-account@your-project.iam.gserviceaccount.com",
  "client_id": "your-client-id",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "your-cert-url"
}
```

### 2. `backend/config.py` (Update with your settings)

Update the following variables in this file:
```python
PROJECT_ID = "your-gcp-project-id"
LOCATION = "us-central1"  # or your preferred location
SERVICE_ACCOUNT_PATH = "service-account.json"
```

## Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd listro-imagen
```

### 2. Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Verify your service-account.json is in place
ls service-account.json

# Test the installation
python verify_installation.py
```

### 3. Frontend Setup

```bash
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```

### 4. Backend Server

In a separate terminal:
```bash
cd backend

# Start the backend server
npm run dev
# OR
python main.py
```

## Environment Variables (Optional)

If you need additional configuration, create a `.env` file in the root directory:

```env
# Backend
BACKEND_PORT=3000
PYTHON_ENV=development

# Frontend
VITE_API_URL=http://localhost:3000

# Google Cloud
GCP_PROJECT_ID=your-project-id
GCP_LOCATION=us-central1
```

## Verification

Once everything is set up:

1. **Backend**: Should be running on `http://localhost:3000`
2. **Frontend**: Should be running on `http://localhost:5173` (or another port shown in terminal)
3. Visit the frontend URL in your browser
4. Try generating an image to verify the setup

## Common Issues

### Issue: "Service account not found"
- Make sure `service-account.json` is in the `backend/` directory
- Verify the file has valid JSON format
- Check that the service account has proper permissions in GCP

### Issue: "Module not found" errors
- Run `pip install -r requirements.txt` again
- Make sure you're using Python 3.8 or higher

### Issue: "Port already in use"
- Kill the process using the port: `lsof -ti:3000 | xargs kill -9`
- Or change the port in the configuration

## Project Structure

```
listro-imagen/
├── backend/           # Python backend (FastAPI/Flask)
│   ├── ai/           # AI image generation logic
│   ├── core/         # Core business logic
│   ├── routes/       # API routes
│   ├── utils/        # Utility functions
│   └── main.py       # Backend entry point
├── frontend/         # React frontend (Vite)
│   └── src/         # Source files
└── docs/            # Documentation
```

## Getting Help

- Check the main [README.md](README.md) for project overview
- Review [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) for architecture details
- See [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) for API integration
- Check [QUICKSTART.md](QUICKSTART.md) for quick setup

## Security Notes

⚠️ **NEVER commit these files:**
- `service-account.json`
- Any files containing API keys or credentials
- `.env` files with sensitive data

These are already included in `.gitignore`, but always double-check before committing.

## Contributing

1. Create a new branch for your feature: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Test thoroughly
4. Commit your changes: `git commit -m "Description of changes"`
5. Push to your branch: `git push origin feature/your-feature-name`
6. Create a Pull Request

---

**Happy Coding! 🚀**
