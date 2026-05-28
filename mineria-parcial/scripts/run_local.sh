#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════════
# Run API locally in development mode with hot reload
# Usage: ./scripts/run_local.sh
# ════════════════════════════════════════════════════════════════════════════════

echo "🚀 Starting Feature Selection Mining API (Development)..."
cd "$(dirname "$0")/.."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "📦 Installing dependencies..."
pip install -r config/requirements.txt

# Create .env if doesn't exist
if [ ! -f ".env" ]; then
    cp config/.env.example .env
    echo "⚠️  Created .env from template. UPDATE DATABASE_URL with your PostgreSQL credentials."
fi

# Run API with hot reload
echo "✅ Starting API on http://localhost:8000"
echo "📚 Swagger Docs: http://localhost:8000/api/docs"
echo "📖 ReDoc: http://localhost:8000/api/redoc"
echo "🏥 Health Check: http://localhost:8000/health"
echo ""
echo "Press CTRL+C to stop"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
