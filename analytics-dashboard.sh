#!/bin/bash

# Analytics Dashboard for Preempio
echo "📊 Preempio Analytics Dashboard"
echo "==============================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers

# Function to get metric from database
get_metric() {
    local query=$1
    npx wrangler d1 execute preempio-db --command="$query" --remote --json 2>/dev/null | grep -o '"[^"]*":[0-9.]*' | tail -1 | cut -d':' -f2
}

echo -e "${BLUE}📈 Platform Statistics${NC}"
echo "======================"

# Domain Statistics
TOTAL_DOMAINS=$(get_metric "SELECT COUNT(*) as count FROM domains")
HOT_DOMAINS=$(get_metric "SELECT COUNT(*) as count FROM domains WHERE status='HOT'")
RISING_DOMAINS=$(get_metric "SELECT COUNT(*) as count FROM domains WHERE status='RISING'")
EMERGING_DOMAINS=$(get_metric "SELECT COUNT(*) as count FROM domains WHERE status='EMERGING'")
AVG_SCORE=$(get_metric "SELECT ROUND(AVG(score), 1) as avg FROM domains")
TOTAL_CATEGORIES=$(get_metric "SELECT COUNT(DISTINCT category) as count FROM domains")

echo -e "📝 Total Domains: ${GREEN}$TOTAL_DOMAINS${NC}"
echo -e "🔥 HOT Domains: ${RED}$HOT_DOMAINS${NC}"
echo -e "📈 RISING Domains: ${YELLOW}$RISING_DOMAINS${NC}"
echo -e "🌱 EMERGING Domains: ${BLUE}$EMERGING_DOMAINS${NC}"
echo -e "⭐ Average Score: ${GREEN}$AVG_SCORE${NC}"
echo -e "📂 Categories: ${BLUE}$TOTAL_CATEGORIES${NC}"
echo ""

echo -e "${BLUE}💰 Value Analysis${NC}"
echo "=================="

# Price Analysis
MAX_PRICE=$(get_metric "SELECT MAX(price) as max FROM domains")
MIN_PRICE=$(get_metric "SELECT MIN(price) as min FROM domains")
AVG_PRICE=$(get_metric "SELECT ROUND(AVG(price), 0) as avg FROM domains")
TOTAL_VALUE=$(get_metric "SELECT SUM(price) as sum FROM domains")

echo -e "💎 Highest Value: ${GREEN}\$$(printf "%'d" $MAX_PRICE 2>/dev/null || echo $MAX_PRICE)${NC}"
echo -e "💵 Lowest Value: ${YELLOW}\$$(printf "%'d" $MIN_PRICE 2>/dev/null || echo $MIN_PRICE)${NC}"
echo -e "📊 Average Value: ${BLUE}\$$(printf "%'d" $AVG_PRICE 2>/dev/null || echo $AVG_PRICE)${NC}"
echo -e "💰 Total Portfolio: ${GREEN}\$$(printf "%'d" $TOTAL_VALUE 2>/dev/null || echo $TOTAL_VALUE)${NC}"
echo ""

echo -e "${BLUE}🏆 Top Categories${NC}"
echo "=================="

# Category breakdown
echo "Getting category breakdown..."
npx wrangler d1 execute preempio-db --command="
SELECT 
    category,
    COUNT(*) as count,
    ROUND(AVG(score), 1) as avg_score,
    ROUND(AVG(price), 0) as avg_price
FROM domains 
GROUP BY category 
ORDER BY count DESC, avg_score DESC
" --remote 2>/dev/null | grep -E '"(category|count|avg_score|avg_price)"' | paste - - - - | while read line; do
    if echo "$line" | grep -q "AI"; then
        echo -e "🤖 AI: $(echo "$line" | grep -o '"count":[0-9]*' | cut -d':' -f2) domains"
    elif echo "$line" | grep -q "Finance"; then
        echo -e "💰 Finance: $(echo "$line" | grep -o '"count":[0-9]*' | cut -d':' -f2) domains"
    elif echo "$line" | grep -q "Technology"; then
        echo -e "💻 Technology: $(echo "$line" | grep -o '"count":[0-9]*' | cut -d':' -f2) domains"
    elif echo "$line" | grep -q "Health"; then
        echo -e "🏥 Health: $(echo "$line" | grep -o '"count":[0-9]*' | cut -d':' -f2) domains"
    elif echo "$line" | grep -q "Crypto"; then
        echo -e "₿ Crypto: $(echo "$line" | grep -o '"count":[0-9]*' | cut -d':' -f2) domains"
    fi
done

echo ""

echo -e "${BLUE}🔝 Premium Domains${NC}"
echo "=================="

echo "Top 5 highest value domains:"
npx wrangler d1 execute preempio-db --command="
SELECT name, price, score, category 
FROM domains 
ORDER BY price DESC 
LIMIT 5
" --remote 2>/dev/null

echo ""

echo -e "${BLUE}🚀 System Health${NC}"
echo "================"

# API Health Check
API_HEALTH=$(curl -s -H "User-Agent: Mozilla/5.0" https://preempio-api.ernijs-ansons.workers.dev/api/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4)

if [ "$API_HEALTH" = "ok" ]; then
    echo -e "✅ API Status: ${GREEN}Healthy${NC}"
else
    echo -e "⚠️ API Status: ${YELLOW}Check Required${NC}"
fi

# Check secrets
SECRETS_COUNT=$(npx wrangler secret list 2>/dev/null | grep -c '"name"')
echo -e "🔐 API Secrets: ${GREEN}$SECRETS_COUNT configured${NC}"

# Deployment info
echo -e "🌐 Frontend: ${GREEN}https://preempio.pages.dev${NC}"
echo -e "🔧 API: ${GREEN}https://preempio-api.ernijs-ansons.workers.dev${NC}"

echo ""
echo -e "${BLUE}💡 Recommendations${NC}"
echo "==================="

if [ "$TOTAL_DOMAINS" -lt 50 ]; then
    echo -e "📈 Consider adding more domains to reach 50+ for better variety"
fi

if [ "$TOTAL_CATEGORIES" -lt 10 ]; then
    echo -e "📂 Add more categories like Gaming, Real Estate, Travel"
fi

echo -e "🔄 Set up automated domain refreshing with fresh market data"
echo -e "📊 Add user analytics tracking for better insights"
echo -e "🎯 Consider A/B testing different pricing strategies"

echo ""
echo -e "${GREEN}Dashboard refresh complete!${NC}"
echo "Run this script regularly to track your platform growth."

cd - > /dev/null