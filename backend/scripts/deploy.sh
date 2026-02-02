#!/bin/bash

# Production deployment script
set -e

echo "🚀 Deploying Agent Benchmark Platform..."

# Load environment variables
if [ -f .env.production ]; then
    export $(cat .env.production | grep -v '^#' | xargs)
fi

# Build images
echo "📦 Building Docker images..."
docker-compose build

# Stop existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Start services
echo "▶️  Starting services..."
docker-compose up -d postgres redis

# Wait for database
echo "⏳ Waiting for database..."
sleep 10

# Run migrations
echo "🔄 Running database migrations..."
docker-compose run --rm backend poetry run alembic upgrade head

# Start backend and worker
echo "▶️  Starting backend and worker..."
docker-compose up -d backend worker flower

# Show status
echo "✅ Deployment complete!"
echo ""
echo "Services:"
echo "  - Backend API: http://localhost:${BACKEND_PORT:-8000}"
echo "  - API Docs: http://localhost:${BACKEND_PORT:-8000}/api/docs"
echo "  - Flower (Celery): http://localhost:${FLOWER_PORT:-5555}"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f backend"
echo "  docker-compose logs -f worker"
