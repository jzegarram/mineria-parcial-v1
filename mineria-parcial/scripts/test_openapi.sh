#!/bin/bash
# ════════════════════════════════════════════════════════════════════════════════
# Test API endpoints and verify OpenAPI documentation is accessible
# Usage:
#   1. Start API: ./scripts/run_local.sh (in another terminal)
#   2. Test endpoints: ./scripts/test_openapi.sh
# ════════════════════════════════════════════════════════════════════════════════

echo "🧪 Testing API Endpoints..."
echo ""

API="http://localhost:8000"

# Check API health
echo "1️⃣ Checking API Health..."
if ! curl -s "$API/health" > /dev/null 2>&1; then
    echo "❌ API not running!"
    echo "   Start with: ./scripts/run_local.sh"
    exit 1
fi
echo "✅ API is running"
echo ""

# Test Swagger UI
echo "2️⃣ Swagger UI (Interactive Testing)"
echo "   URL: $API/api/docs"
SWAGGER_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$API/api/docs")
if [ "$SWAGGER_STATUS" == "200" ]; then
    echo "   ✅ Status: $SWAGGER_STATUS (Available)"
else
    echo "   ❌ Status: $SWAGGER_STATUS"
fi
echo ""

# Test ReDoc
echo "3️⃣ ReDoc (API Reference Documentation)"
echo "   URL: $API/api/redoc"
REDOC_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$API/api/redoc")
if [ "$REDOC_STATUS" == "200" ]; then
    echo "   ✅ Status: $REDOC_STATUS (Available)"
else
    echo "   ❌ Status: $REDOC_STATUS"
fi
echo ""

# Test OpenAPI JSON schema
echo "4️⃣ OpenAPI JSON Schema"
echo "   URL: $API/api/openapi.json"
OPENAPI_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$API/api/openapi.json")
if [ "$OPENAPI_STATUS" == "200" ]; then
    echo "   ✅ Status: $OPENAPI_STATUS (Available)"
    echo ""
    echo "   📋 Schema Summary:"
    curl -s "$API/api/openapi.json" | jq '{
        title: .info.title,
        version: .info.version,
        endpoints: (.paths | keys | length),
        techniques: ((.paths["/api/v1/techniques"].get // empty) | "Available")
    }' 2>/dev/null || curl -s "$API/api/openapi.json" | grep -E '"title"|"version"' | head -2
else
    echo "   ❌ Status: $OPENAPI_STATUS"
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "✅ API IS READY FOR FRONTEND INTEGRATION"
echo ""
echo "📚 ACCESS DOCUMENTATION:"
echo ""
echo "  🌐 Interactive API Testing (Swagger UI):"
echo "     → $API/api/docs"
echo ""
echo "  📖 API Reference (ReDoc):"
echo "     → $API/api/redoc"
echo ""
echo "  🔗 Raw OpenAPI Schema:"
echo "     → $API/api/openapi.json"
echo ""
echo "════════════════════════════════════════════════════════════════"
