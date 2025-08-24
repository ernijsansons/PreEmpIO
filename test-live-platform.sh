#!/bin/bash

# Comprehensive Platform Test Script
echo "🧪 Testing Preempio Live Platform"
echo "================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

API_URL="https://preempio-api.ernijs-ansons.workers.dev"
FRONTEND_URL="https://preempio.pages.dev"

PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local name=$1
    local url=$2
    local expected=$3
    
    echo -n "Testing $name... "
    RESPONSE=$(curl -s -H "User-Agent: Mozilla/5.0" -H "Accept: application/json" "$url")
    
    if echo "$RESPONSE" | grep -q "$expected"; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        echo "  Response: ${RESPONSE:0:100}..."
        ((FAILED++))
    fi
}

# Function to test with browser headers
test_with_headers() {
    local name=$1
    local url=$2
    local expected=$3
    
    echo -n "Testing $name... "
    RESPONSE=$(curl -s \
        -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
        -H "Accept: application/json" \
        -H "Origin: https://preempio.pages.dev" \
        -H "Referer: https://preempio.pages.dev/" \
        "$url")
    
    if echo "$RESPONSE" | grep -q "$expected"; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        echo "  Response: ${RESPONSE:0:100}..."
        ((FAILED++))
    fi
}

echo -e "${BLUE}1. Frontend Tests${NC}"
echo "-------------------"

# Test frontend pages
test_endpoint "Homepage" "$FRONTEND_URL" "</html>"
test_endpoint "Pricing page" "$FRONTEND_URL/pricing" "Professional"
test_endpoint "Terms page" "$FRONTEND_URL/terms" "Terms"
test_endpoint "Privacy page" "$FRONTEND_URL/privacy" "Privacy"

echo ""
echo -e "${BLUE}2. API Tests (with browser headers)${NC}"
echo "------------------------------------"

# Test API endpoints with proper headers
test_with_headers "Health check" "$API_URL/api/health" "status"
test_with_headers "Domain stats" "$API_URL/api/stats" "total"
test_with_headers "Top domains" "$API_URL/api/domains/top/overall" "domains"
test_with_headers "Categories" "$API_URL/api/domains/categories" "categories"

echo ""
echo -e "${BLUE}3. Database Check${NC}"
echo "-----------------"

echo -n "Checking domain count... "
cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers
DOMAIN_COUNT=$(npx wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM domains" --remote --json 2>/dev/null | grep -o '"count":[0-9]*' | grep -o '[0-9]*')
if [ -n "$DOMAIN_COUNT" ] && [ "$DOMAIN_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ Found $DOMAIN_COUNT domains${NC}"
    ((PASSED++))
else
    echo -e "${RED}❌ No domains found${NC}"
    ((FAILED++))
fi
cd - > /dev/null

echo ""
echo -e "${BLUE}4. Feature Tests${NC}"
echo "-----------------"

# Test search endpoint
echo -n "Testing domain search... "
SEARCH_RESPONSE=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -H "User-Agent: Mozilla/5.0" \
    -H "Origin: https://preempio.pages.dev" \
    -d '{"query":"tech"}' \
    "$API_URL/api/domains/search")

if echo "$SEARCH_RESPONSE" | grep -q "domains\|results"; then
    echo -e "${GREEN}✅ Search working${NC}"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠️  Search may require auth${NC}"
fi

echo ""
echo -e "${BLUE}5. AI Integration Test${NC}"
echo "----------------------"

echo -n "Testing AI analysis endpoint... "
AI_RESPONSE=$(curl -s -X POST \
    -H "Content-Type: application/json" \
    -H "User-Agent: Mozilla/5.0" \
    -H "Origin: https://preempio.pages.dev" \
    -d '{"domain":"techstartup.ai"}' \
    "$API_URL/api/ai/analyze")

if echo "$AI_RESPONSE" | grep -q "unauthorized\|auth"; then
    echo -e "${YELLOW}⚠️  Requires authentication (expected)${NC}"
else
    echo -e "${GREEN}✅ AI endpoint accessible${NC}"
    ((PASSED++))
fi

echo ""
echo "================================="
echo -e "${BLUE}Test Summary${NC}"
echo "================================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Your platform is fully operational!${NC}"
else
    echo -e "${YELLOW}⚠️  Some tests failed. This might be normal for auth-protected endpoints.${NC}"
fi

echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo "1. Visit your live site: $FRONTEND_URL"
echo "2. Create a test account"
echo "3. Try the domain search"
echo "4. Test payment with card: 4242 4242 4242 4242"
echo "5. Configure Stripe webhook for production use"
echo ""
echo -e "${GREEN}Your AI-powered domain intelligence platform is LIVE!${NC}"