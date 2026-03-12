#!/bin/bash

# Port Configuration
NODE_PORT=7000
PYTHON_PORT=7001
FRONTEND_PORT=8000

# Directory Paths
BASE_DIR="/home/raghavgupta/Listro-Imagen-Deployed"
BACKEND_DIR="$BASE_DIR/backend"
FRONTEND_DIR="$BASE_DIR/frontend"
VENV_PATH="$BASE_DIR/.venv"

# Kill any existing servers
echo "Stopping any existing servers..."
pkill -f "python.*app.py" 2>/dev/null || true
pkill -f "node.*index.js" 2>/dev/null || true
pkill -f "node.*vite" 2>/dev/null || true
sleep 2

# 1. Start Node.js Backend Server (Port 7000)
echo "Starting Node.js backend server on port $NODE_PORT..."
cd "$BACKEND_DIR"
nohup node index.js > /tmp/node_backend.log 2>&1 &
NODE_PID=$!
echo "Node Backend PID: $NODE_PID"

# 2. Start Python Backend Server (Port 7001)
echo "Starting Python backend server on port $PYTHON_PORT..."
cd "$BACKEND_DIR"
# Check if venv exists
if [ -d "$VENV_PATH" ]; then
    nohup "$VENV_PATH/bin/python" app.py > /tmp/python_backend.log 2>&1 &
    PYTHON_PID=$!
    echo "Python Backend PID: $PYTHON_PID"
else
    echo "❌ Python venv not found at $VENV_PATH"
    PYTHON_PID=0
fi

# Wait a moment for backends to start
sleep 3

# 3. Start Frontend Server (Port 8000)
echo "Starting frontend server on port $FRONTEND_PORT..."
cd "$FRONTEND_DIR"
# Vite default dev port is 5173, forcing 8000 as per script intention
nohup npm run dev -- --port $FRONTEND_PORT --host > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait a moment for frontend to start
sleep 3

# Verify servers are running
echo ""
echo "Checking server status..."

if ps -p $NODE_PID > /dev/null 2>&1; then
    echo "✅ Node Backend running (PID: $NODE_PID) - http://localhost:$NODE_PORT"
else
    echo "❌ Node Backend failed to start (Check /tmp/node_backend.log)"
fi

if [ "$PYTHON_PID" -ne 0 ] && ps -p $PYTHON_PID > /dev/null 2>&1; then
    echo "✅ Python Backend running (PID: $PYTHON_PID) - http://localhost:$PYTHON_PORT"
else
    echo "❌ Python Backend failed to start (Check /tmp/python_backend.log)"
fi

if ps -p $FRONTEND_PID > /dev/null 2>&1; then
    echo "✅ Frontend running (PID: $FRONTEND_PID) - http://localhost:$FRONTEND_PORT"
else
    echo "❌ Frontend failed to start (Check /tmp/frontend.log)"
fi

echo ""
echo "To view logs:"
echo "  Node Backend:   tail -f /tmp/node_backend.log"
echo "  Python Backend: tail -f /tmp/python_backend.log"
echo "  Frontend:       tail -f /tmp/frontend.log"
echo ""
echo "To stop servers: pkill -f 'python.*app.py' && pkill -f 'node.*index.js' && pkill -f 'node.*vite'"
