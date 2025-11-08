#!/bin/bash
# Quick start script for Vehicle Parking App

echo "🚀 Starting Vehicle Parking App..."
echo ""

# Navigate to submission folder
cd "$(dirname "$0")"

# Check Redis
echo "📡 Checking Redis..."
if ! redis-cli ping > /dev/null 2>&1; then
    echo "   Starting Redis..."
    redis-server --daemonize yes
    sleep 1
else
    echo "   ✓ Redis is running"
fi

# Activate virtual environment
echo "🐍 Activating virtual environment..."
source venv/bin/activate

# Start the app
echo "🌟 Starting Flask application..."
echo "   Frontend: http://localhost:5050/static/index.html"
echo "   API Health: http://localhost:5050/api/health"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m backend.app
