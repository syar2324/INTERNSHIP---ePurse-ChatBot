#!/bin/bash
# Docker entrypoint script

echo "🚀 Starting ePurse Offline Banking Bot..."

# Start Ollama in background
echo "📦 Starting Ollama server..."
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama..."
sleep 10

# Verify model is available
echo "🔍 Checking Ollama model..."
ollama list

# Start FastAPI
echo "🌐 Starting FastAPI server..."
python fastapi_app.py

# Cleanup on exit
trap "kill $OLLAMA_PID" EXIT
