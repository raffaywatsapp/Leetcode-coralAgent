#!/bin/bash

# Custom-Leet Agent for Coral Studio
# Starts Flask backend + Coral Studio agent

set -e

echo "🚀 Starting Custom-Leet Agent for Coral Studio..."

# Check if we're in WSL
if grep -q Microsoft /proc/version 2>/dev/null; then
    echo "🐧 Detected WSL environment"
fi

# Set environment variables directly (safer than parsing .env)
export MODEL_API_KEY=""
export MODEL_PROVIDER="openai"
export MODEL_NAME="gpt-4o"
export MODEL_TEMPERATURE="0.1"
export MODEL_MAX_TOKENS="8000"
export CORAL_SSE_URL="http://localhost:5555/devmode/exampleApplication/privkey/session1/sse"
export CORAL_AGENT_ID="custom-leet"
export TIMEOUT_MS="30000"
export USE_MOCK="true"
export FLASK_ENV="development"
export FLASK_DEBUG="false"

echo "⚙️ Configuration:"
echo "   Agent ID: $CORAL_AGENT_ID"
echo "   Model: $MODEL_PROVIDER/$MODEL_NAME"
echo "   SSE URL: $CORAL_SSE_URL"
echo "   Timeout: ${TIMEOUT_MS}ms"
echo "   Mock Mode: $USE_MOCK"

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "❌ Virtual environment 'venv' not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing required packages..."
    pip install python-dotenv requests flask flask-cors
    echo "✅ Virtual environment created and activated"
fi

# Check if required files exist
required_files=("app.py" "coral-studio-agent.py")
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ Required file '$file' not found!"
        exit 1
    fi
done

# Check Python packages
echo "🔍 Checking required packages..."
python -c "
import sys
missing = []
packages = ['dotenv', 'requests', 'flask']
for pkg in packages:
    try:
        if pkg == 'dotenv':
            import dotenv
        else:
            __import__(pkg)
    except ImportError:
        missing.append(pkg)

if missing:
    print(f'❌ Missing packages: {missing}')
    print('Installing missing packages...')
    import subprocess
    for pkg in missing:
        if pkg == 'dotenv':
            subprocess.call(['pip', 'install', 'python-dotenv'])
        else:
            subprocess.call(['pip', 'install', pkg])
    print('✅ Packages installed')
else:
    print('✅ All required packages available')
"

# Start Flask backend in background
echo "🔥 Starting Flask backend on port 5000..."
python app.py &
FLASK_PID=$!

# Cleanup function
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    if [ ! -z "$FLASK_PID" ]; then
        kill $FLASK_PID 2>/dev/null || true
        wait $FLASK_PID 2>/dev/null || true
        echo "✅ Flask backend stopped"
    fi
}
trap cleanup EXIT INT TERM

# Wait for Flask to start
echo "⏳ Waiting for Flask to start..."
for i in {1..15}; do
    if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
        echo "✅ Flask backend is ready"
        break
    fi
    if [ $i -eq 15 ]; then
        echo "⚠️ Flask backend may not be ready, continuing anyway..."
    else
        echo "   Attempt $i/15..."
        sleep 2
    fi
done

# Test Flask endpoint
echo "🧪 Testing Flask backend..."
if curl -s http://localhost:5000/api/health | grep -q "healthy"; then
    echo "✅ Flask backend health check passed"
    echo "📋 Backend info:"
    curl -s http://localhost:5000/api/health | python3 -m json.tool 2>/dev/null | head -10
else
    echo "⚠️ Flask backend health check failed, but continuing..."
fi

echo ""
echo "🤖 Starting Coral Studio agent..."
echo "💬 Agent will connect to Coral Studio and handle mentions"
echo "🔄 Press Ctrl+C to stop both services"
echo "📍 Flask running at: http://localhost:5000"
echo "🌐 Coral SSE URL: $CORAL_SSE_URL"
echo ""

# Start the Coral Studio agent
python coral-studio-agent.py