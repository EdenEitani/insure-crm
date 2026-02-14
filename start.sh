#!/bin/bash

echo "🚀 Starting Insurance CRM..."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your ANTHROPIC_API_KEY and OPENAI_API_KEY"
    echo "   Then run this script again."
    exit 1
fi

# Detect Docker Compose command
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "❌ Docker Compose not found!"
    echo "📝 Please install Docker Desktop from: https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "✅ Using: $DOCKER_COMPOSE"

# Check for Ollama
echo "🤖 Checking for Ollama..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama is not running!"
    echo ""
    echo "📝 Please install and start Ollama:"
    echo "   1. Install: brew install ollama"
    echo "   2. Start: ollama serve (in a separate terminal)"
    echo "   3. Pull a model: ollama pull llama3.1"
    echo ""
    echo "   See OLLAMA_SETUP.md for detailed instructions"
    echo ""
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ Ollama is running"
    # Show available models
    MODELS=$(curl -s http://localhost:11434/api/tags | grep -o '"name":"[^"]*"' | cut -d'"' -f4 | head -3)
    if [ ! -z "$MODELS" ]; then
        echo "   Available models: $MODELS"
    fi
fi

echo "✅ Environment configured"
echo ""

# Start Docker services
echo "🐳 Starting Docker services..."
$DOCKER_COMPOSE up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Run migrations
echo "📊 Running database migrations..."
$DOCKER_COMPOSE exec backend alembic upgrade head

echo ""
echo "✅ All services are ready!"
echo ""
echo "📱 Access the application:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000/docs"
echo "   MinIO:     http://localhost:9001 (admin/admin)"
echo ""
echo "🎉 Happy insurance selling!"
