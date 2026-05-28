#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════════
# Run comprehensive test suite with coverage report
# Usage: ./scripts/run_tests.sh
# ════════════════════════════════════════════════════════════════════════════════

echo "🧪 Running Feature Selection API Test Suite..."
cd "$(dirname "$0")/.."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r config/requirements.txt
pip install -q pytest pytest-cov

# Create .env if doesn't exist (for test DB)
if [ ! -f ".env" ]; then
    cp config/.env.example .env
fi

# Run tests with coverage
echo "Running pytest (32 tests across 4 categories)..."
echo "  • Numerical → Numerical (3 tests)"
echo "  • Numerical → Categorical (4 tests)"
echo "  • Categorical → Numerical (3 tests)"
echo "  • Categorical → Categorical (4 tests)"
echo "  • Parametrized Coverage (14 tests)"
echo "  • Endpoint Integration (4 tests)"
echo ""

pytest tests/test_techniques.py -v --tb=short --cov=app --cov-report=html --cov-report=term-missing

echo ""
echo "✅ Tests complete!"
echo "📊 Coverage report: htmlcov/index.html"
echo "📝 Test log above shows all 32 tests"
