#!/bin/bash

echo "=========================================="
echo "Starting Listro Imagen Backend"
echo "HTML/Playwright Overlay: ENABLED ✨"
echo "=========================================="

# Navigate to backend directory
cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "venv" ]; then
    echo "✅ Activating virtual environment..."
    source venv/bin/activate
else
    echo "❌ Virtual environment not found!"
    echo "Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found"
fi

# Start Flask app
echo "🚀 Starting Flask server..."
echo ""
python app.py
