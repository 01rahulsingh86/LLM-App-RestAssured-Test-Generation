#!/bin/bash
echo "🧪 Running Fixed API Tests"
echo "=========================="

# Set default values
export API_TOKEN="${API_TOKEN:-demo-token}"
export BASE_URL="${BASE_URL:-https://petstore.swagger.io/v2}"

echo "🌐 Base URL: $BASE_URL"
echo "🔑 API Token: ${API_TOKEN:0:8}..."

echo ""
echo "🧪 Starting test execution..."

# Clean and run tests
mvn clean test -DbaseUrl="$BASE_URL" -DapiToken="$API_TOKEN"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Tests completed successfully!"
    echo "📊 Results: target/surefire-reports/index.html"
else
    echo ""
    echo "❌ Some tests failed - check output above"
fi
