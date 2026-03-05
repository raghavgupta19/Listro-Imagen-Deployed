#!/bin/bash

echo "================================================"
echo "Installing New Dependencies for HTML Overlay"
echo "================================================"

# Navigate to backend directory
cd "$(dirname "$0")"

echo ""
echo "📦 Installing Python packages..."
pip install Jinja2==3.1.2
pip install playwright==1.40.0

echo ""
echo "🎭 Installing Playwright browsers (this may take a few minutes)..."
playwright install chromium

echo ""
echo "✅ Installation complete!"
echo ""
echo "To enable HTML overlay rendering, ensure USE_HTML_OVERLAY=true in your environment"
echo "or in backend/.env file."
echo ""
echo "To test the new system, you can run:"
echo "  python backend/generate_infographic.py"
echo ""
