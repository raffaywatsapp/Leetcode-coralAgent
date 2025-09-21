#!/bin/bash

# Setup script for Custom-Leet Agent
echo "🚀 Setting up Custom-Leet Agent for Coral Studio..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate
echo "✅ Virtual environment activated"

# Upgrade pip
pip install --upgrade pip

# Install required packages
echo "📦 Installing required packages..."
pip install python-dotenv requests flask flask-cors

# Install LangChain packages
echo "📦 Installing LangChain packages..."
pip install langchain langchain-openai langchain-groq

# Try to install langchain-mcp-adapters (may not be available yet)
echo "📦 Trying to install MCP adapters..."
pip install langchain-mcp-adapters || echo "⚠️ langchain-mcp-adapters not available - agent will use fallback mode"

# Make scripts executable
chmod +x run-agent.sh 2>/dev/null || echo "run-agent.sh not found or already executable"

echo "✅ Setup complete!"
echo ""
echo "Your current files:"
echo "  ✅ .env - Environment configuration"
echo "  ✅ app.py - Flask backend"
echo "  ✅ coral-studio-agent.py - Main agent"
echo "  ✅ coral-agent.toml - Coral configuration"
echo "  ✅ requirements.txt - Dependencies"
echo "  ✅ run-agent.sh - Startup script"
echo ""
echo "Next steps:"
echo "1. Update your .env file with API keys if needed"
echo "2. Run: bash run-agent.sh"
echo ""