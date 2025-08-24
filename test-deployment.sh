#!/bin/bash

# Post-Deployment Testing Script
echo "🧪 Preempio Deployment Test Suite"
echo "================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Get deployment URLs
echo "Enter your deployment URLs:"
read -p "API URL (e.g., https://preempio-api.user.workers.dev): " API_URL
read -p "Frontend URL (e.g., https://preempio.pages.dev): " FRONTEND_URL

echo ""
echo "Starting tests..."
echo ""

# Test counter
PASSED=0
FAILED=0

# Function to run test
run_test() {
    local test_name=$1
    local test_command=$2
    local expected_result=$3
    
    echo -n "Testing $test_name... "
    
    if eval "$test_command"; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        echo "  Command: $test_command"
        ((FAILED++))
    fi
}

# 1. API Health Check
run_test "API Health" \
    "curl -s $API_URL/api/health | grep -q '\"status\":\"ok\"'" \
    "Health endpoint responds"

# 2. Frontend Loading
run_test "Frontend Homepage" \
    "curl -s $FRONTEND_URL | grep -q 'Preempio'" \
    "Homepage loads"

# 3. API Endpoints
echo ""
echo "📡 Testing API Endpoints..."

# Public endpoints
run_test "Domain Stats" \
    "curl -s $API_URL/api/stats | grep -q '\"total\"'" \
    "Stats endpoint works"

run_test "Top Domains" \
    "curl -s $API_URL/api/domains/top/overall | grep -q '\"domains\"'" \
    "Domain listing works"

# 4. Frontend Pages
echo ""
echo "📄 Testing Frontend Pages..."

PAGES=("pricing" "terms" "privacy" "cookies" "learn")
for page in "${PAGES[@]}"; do
    run_test "$page page" \
        "curl -s $FRONTEND_URL/$page | grep -q '</html>'" \
        "$page page loads"
done

# 5. Security Headers
echo ""
echo "🔒 Testing Security..."

run_test "CORS Headers" \
    "curl -s -I $API_URL/api/health | grep -q 'access-control-allow-origin'" \
    "CORS configured"

run_test "Security Headers" \
    "curl -s -I $API_URL/api/health | grep -q 'x-content-type-options'" \
    "Security headers present"

# 6. Rate Limiting
echo ""
echo "⏱️ Testing Rate Limiting..."

echo -n "Testing rate limits... "
for i in {1..10}; do
    STATUS=$(curl -s -o /dev/null -w "%{http_code}" $API_URL/api/domains/top/overall)
    if [ "$STATUS" = "429" ]; then
        echo -e "${GREEN}✅ Rate limiting works${NC}"
        ((PASSED++))
        break
    fi
done

if [ "$STATUS" != "429" ]; then
    echo -e "${YELLOW}⚠️  Rate limiting might not be working${NC}"
fi

# 7. Database Connection
echo ""
echo "🗄️ Testing Database..."

run_test "Database Query" \
    "curl -s $API_URL/api/domains/top/overall | jq -e '.domains | length > 0' > /dev/null" \
    "Database returns data"

# Summary
echo ""
echo "==============================="
echo "📊 Test Summary"
echo "==============================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Your deployment is working correctly.${NC}"
else
    echo -e "${YELLOW}⚠️  Some tests failed. Check the logs above.${NC}"
fi

echo ""
echo "📝 Manual Testing Checklist:"
echo "---------------------------- "
echo "[ ] Create a test account (sign up)"
echo "[ ] Search for a domain"
echo "[ ] View domain details"
echo "[ ] Try to purchase a subscription (use test card: 4242 4242 4242 4242)"
echo "[ ] Check email delivery (welcome email)"
echo "[ ] Test AI analysis (requires auth + credits)"
echo "[ ] Check Stripe webhook logs"
echo "[ ] Monitor error logs: wrangler tail"
echo ""
echo "🔍 Debugging Commands:"
echo "----------------------"
echo "View API logs: cd preempio/workers && wrangler tail"
echo "Check database: wrangler d1 execute preempio-db --command='SELECT COUNT(*) FROM domains'"
echo "Test specific endpoint: curl -X POST $API_URL/api/domains/search -H 'Content-Type: application/json' -d '{\"query\":\"tech\"}'"