#!/bin/bash

# Kill any existing servers
echo "Stopping any existing servers..."
pkill -f "python.*app.py" 2>/dev/null || true
pkill -f "node.*vite" 2>/dev/null || true
sleep 2

# Start backend server
echo "Starting backend server on port 7001..."
cd /home/ashutoshsingh/listro-imagen/backend
nohup /home/ashutoshsingh/listro-imagen/backend/venv/bin/python app.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Wait a moment for backend to start
sleep 3

# Start frontend server
echo "Starting frontend server on port 8000..."
cd /home/ashutoshsingh/listro-imagen/frontend
nohup /home/ashutoshsingh/.nvm/versions/node/v20.19.5/bin/npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait a moment for frontend to start
sleep 3

# Verify servers are running
echo ""
echo "Checking server status..."
if ps -p $BACKEND_PID > /dev/null; then
    echo "✅ Backend running (PID: $BACKEND_PID) - http://localhost:7001"
else
    echo "❌ Backend failed to start"
fi

if ps -p $FRONTEND_PID > /dev/null; then
    echo "✅ Frontend running (PID: $FRONTEND_PID) - http://localhost:8000"
else
    echo "❌ Frontend failed to start"
fi

echo ""
echo "Server PIDs saved:"
echo $BACKEND_PID > /tmp/backend.pid
echo $FRONTEND_PID > /tmp/frontend.pid

echo ""
echo "To view logs:"
echo "  Backend:  tail -f /tmp/backend.log"
echo "  Frontend: tail -f /tmp/frontend.log"
echo ""
echo "To stop servers: pkill -f 'python.*app.py' && pkill -f 'node.*vite'"
