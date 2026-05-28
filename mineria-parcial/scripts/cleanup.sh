#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════════
# Clean up temporary files, caches, and test artifacts
# Usage: ./scripts/cleanup.sh
# ════════════════════════════════════════════════════════════════════════════════

echo "🧹 Cleaning up temporary files and caches..."
cd "$(dirname "$0")/.."

# Remove Python cache
echo "  • Removing Python cache..."
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete
find . -type f -name ".DS_Store" -delete
find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null

# Remove test coverage reports
echo "  • Removing test coverage..."
rm -rf htmlcov .coverage

# Remove test databases
echo "  • Removing test.db..."
rm -f test.db

# Remove uploaded datasets (but keep ideal test CSVs)
echo "  • Removing test dataset uploads (keeping ideal CSVs)..."
find uploads/datasets -name "ds_*.csv" -delete 2>/dev/null
rm -f uploads/exports/*.csv 2>/dev/null
rm -f uploads/exports/*.parquet 2>/dev/null

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Kept:"
echo "  • uploads/datasets/*ideal*.csv (test data)"
echo "  • config/ and app/ (source code)"
echo "  • tests/ (test suite)"
echo ""
echo "To remove venv: rm -rf venv"
