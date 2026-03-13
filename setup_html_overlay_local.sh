#!/bin/bash
set -euo pipefail

echo "============================================================"
echo "🚀 LISTRO IMAGEN - HTML OVERLAY LOCAL TEST SETUP"
echo "============================================================"
echo ""

cd "$(dirname "$0")/backend"

# Step 1: Verify venv exists
echo "📦 Step 1: Checking virtual environment..."
if [[ ! -d ".venv" ]]; then
    echo "❌ Virtual environment not found at backend/.venv"
    echo "   Creating it now..."
    python3 -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment exists"
fi

# Step 2: Activate venv
echo ""
echo "🔌 Step 2: Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"

# Step 3: Install requirements
echo ""
echo "📥 Step 3: Installing Python dependencies..."
echo "   This will take 2-5 minutes (Playwright is large)..."
pip install --upgrade pip > /dev/null 2>&1
pip install -q -r requirements.txt
echo "✅ All Python packages installed"

# Step 4: Install Playwright browsers
echo ""
echo "🎬 Step 4: Installing Playwright Chromium browser..."
echo "   This will take 1-3 minutes (downloading ~200MB)..."
python -m playwright install chromium > /dev/null 2>&1
echo "✅ Playwright Chromium installed"

# Step 5: Update .env with HTML overlay flag
echo ""
echo "⚙️  Step 5: Checking .env configuration..."
if grep -q "USE_HTML_OVERLAY" .env 2>/dev/null; then
    echo "✅ USE_HTML_OVERLAY already in .env"
else
    echo "   Adding USE_HTML_OVERLAY=true to .env..."
    echo "" >> .env
    echo "# HTML/Playwright Overlay Configuration" >> .env
    echo "USE_HTML_OVERLAY=true" >> .env
    echo "✅ .env updated with HTML overlay flag"
fi

# Step 6: Verify setup
echo ""
echo "🧪 Step 6: Verifying setup..."
python -c "
import sys
errors = []

# Check USE_HTML_OVERLAY config
try:
    from config import USE_HTML_OVERLAY
    if USE_HTML_OVERLAY:
        print('   ✅ USE_HTML_OVERLAY = True')
    else:
        errors.append('USE_HTML_OVERLAY is False')
except Exception as e:
    errors.append(f'Config loading failed: {e}')

# Check Playwright
try:
    import playwright
    print(f'   ✅ Playwright {playwright.__version__} installed')
except ImportError:
    errors.append('Playwright not installed')

# Check other dependencies
try:
    import numpy, cv2, jinja2, PIL
    print(f'   ✅ Core dependencies installed (numpy, cv2, jinja2, PIL)')
except ImportError as e:
    errors.append(f'Missing core dependency: {e}')

# Check HTML overlay module
try:
    from ai.image_generator import HTML_OVERLAY_AVAILABLE
    status = '✅ ENABLED' if HTML_OVERLAY_AVAILABLE else '❌ DISABLED'
    print(f'   {status} HTML_OVERLAY_AVAILABLE = {HTML_OVERLAY_AVAILABLE}')
    if not HTML_OVERLAY_AVAILABLE:
        errors.append('HTML overlay not available (check import errors above)')
except Exception as e:
    errors.append(f'HTML overlay check failed: {e}')

if errors:
    print()
    print('⚠️  WARNINGS:')
    for err in errors:
        print(f'   • {err}')
    sys.exit(1)
"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Setup verification failed!"
    echo ""
    echo "Common issues:"
    echo "  1. Missing system libraries (run: sudo apt-get install libglib2.0-0 libx11-6)"
    echo "  2. Playwright browser failed to install (run: python -m playwright install chromium)"
    echo "  3. Check logs above for specific errors"
    exit 1
fi

echo ""
echo "============================================================"
echo "✨ SETUP COMPLETE!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "  1. Start the backend:"
echo "     $ cd backend && python app.py"
echo ""
echo "  2. Look for these lines in the startup log:"
echo "     ✅ HTML OVERLAY MODULE SUCCESSFULLY IMPORTED"
echo "     ✅ CONFIG LOADED - USE_HTML_OVERLAY=True"
echo ""
echo "  3. The backend will run on http://localhost:7001"
echo ""
echo "To test image generation with text overlay:"
echo "  $ curl -X POST http://localhost:7001/api/generate \\\"
echo "    -H 'Content-Type: application/json' \\\"
echo "    -d '{\"infographic_type\": \"use_cases\", \"headline\": \"Test\"}'"
echo ""

