#!/bin/bash

echo "Stopping all running servers..."

# Stop Node backend
pkill -f "node.*index.js" 2>/dev/null && echo "✅ Stopped Node Backend" || echo "ℹ️ Node Backend was not running"

# Stop Python backend
pkill -f "python.*app.py" 2>/dev/null && echo "✅ Stopped Python Backend" || echo "ℹ️ Python Backend was not running"

# Stop Frontend (Vite)
pkill -f "node.*vite" 2>/dev/null && echo "✅ Stopped Frontend (Vite)" || echo "ℹ️ Frontend was not running"

echo "All servers stopped."
