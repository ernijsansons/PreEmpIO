#!/bin/bash

# Real-time Monitoring Dashboard for Preempio
echo "📊 Preempio Monitoring Dashboard"
echo "================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check if in workers directory
if [ ! -f "preempio/workers/wrangler.toml" ]; then
    echo -e "${RED}Error: Run this script from the FutureName root directory${NC}"
    exit 1
fi

show_menu() {
    echo ""
    echo "Select monitoring option:"
    echo "------------------------"
    echo "1) 📊 Live API Logs (tail)"
    echo "2) 🔍 Database Stats"
    echo "3) 📈 API Health Check"
    echo "4) 🚨 Recent Errors"
    echo "5) 💰 Stripe Webhook Test"
    echo "6) 📊 Full System Report"
    echo "7) 🔄 Continuous Health Monitor"
    echo "8) 🗄️ Database Query"
    echo "9) ❌ Exit"
    echo ""
}

# Function to check API health
check_health() {
    echo -e "${BLUE}Checking API health...${NC}"
    API_URL=$(cd preempio/workers && wrangler deployment list | grep -oP 'https://[^\s]+\.workers\.dev' | head -1)
    
    if [ -z "$API_URL" ]; then
        echo -e "${RED}No deployment found. Deploy first with ./launch.sh${NC}"
        return
    fi
    
    RESPONSE=$(curl -s $API_URL/api/health)
    if echo "$RESPONSE" | grep -q '"status":"ok"'; then
        echo -e "${GREEN}✅ API is healthy${NC}"
        echo "Response: $RESPONSE"
    else
        echo -e "${RED}❌ API health check failed${NC}"
        echo "Response: $RESPONSE"
    fi
}

# Function to show database stats
show_db_stats() {
    echo -e "${BLUE}Database Statistics:${NC}"
    echo "-------------------"
    
    cd preempio/workers
    
    # Count domains
    echo -n "Total domains: "
    wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM domains" --json | jq -r '.[0].results[0].count'
    
    # Count users
    echo -n "Total users: "
    wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM users" --json | jq -r '.[0].results[0].count'
    
    # Count subscriptions
    echo -n "Active subscriptions: "
    wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM subscriptions WHERE status='active'" --json | jq -r '.[0].results[0].count'
    
    # Recent domains
    echo ""
    echo "Recent domains added:"
    wrangler d1 execute preempio-db --command="SELECT name, created_at FROM domains ORDER BY created_at DESC LIMIT 5" --json | jq -r '.[0].results[] | "\(.name) - \(.created_at)"'
    
    cd ../..
}

# Function to tail logs
tail_logs() {
    echo -e "${BLUE}Starting live log stream...${NC}"
    echo "Press Ctrl+C to stop"
    echo ""
    cd preempio/workers
    wrangler tail
    cd ../..
}

# Function to check recent errors
check_errors() {
    echo -e "${BLUE}Checking recent errors...${NC}"
    echo "Press Ctrl+C to stop after reviewing"
    echo ""
    cd preempio/workers
    wrangler tail --format json | grep -E "error|Error|ERROR|failed|Failed"
    cd ../..
}

# Function to test Stripe webhook
test_stripe() {
    echo -e "${BLUE}Testing Stripe webhook...${NC}"
    API_URL=$(cd preempio/workers && wrangler deployment list | grep -oP 'https://[^\s]+\.workers\.dev' | head -1)
    
    # Create test payload
    TEST_PAYLOAD='{
        "id": "evt_test_webhook",
        "object": "event",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": "cs_test_123",
                "customer": "cus_test_123",
                "subscription": "sub_test_123"
            }
        }
    }'
    
    echo "Sending test webhook..."
    RESPONSE=$(curl -s -X POST $API_URL/api/stripe/webhook \
        -H "Content-Type: application/json" \
        -H "stripe-signature: test_signature" \
        -d "$TEST_PAYLOAD")
    
    echo "Response: $RESPONSE"
}

# Function to generate system report
system_report() {
    echo -e "${BLUE}Generating System Report...${NC}"
    echo "=========================="
    echo "Generated at: $(date)"
    echo ""
    
    # API Health
    echo "1. API Status:"
    check_health
    echo ""
    
    # Database Stats
    echo "2. Database Statistics:"
    show_db_stats
    echo ""
    
    # Deployment Info
    echo "3. Deployment Information:"
    cd preempio/workers
    wrangler deployment list | head -5
    cd ../..
    echo ""
    
    # Recent Activity
    echo "4. Recent API Activity:"
    echo "(This would show last 10 requests in production)"
    echo ""
    
    echo -e "${GREEN}Report complete!${NC}"
}

# Continuous health monitor
continuous_monitor() {
    echo -e "${BLUE}Starting continuous health monitor...${NC}"
    echo "Checking every 30 seconds. Press Ctrl+C to stop."
    echo ""
    
    API_URL=$(cd preempio/workers && wrangler deployment list | grep -oP 'https://[^\s]+\.workers\.dev' | head -1)
    
    while true; do
        TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S")
        RESPONSE=$(curl -s -w "\n%{http_code}" $API_URL/api/health)
        HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
        BODY=$(echo "$RESPONSE" | head -n-1)
        
        if [ "$HTTP_CODE" = "200" ] && echo "$BODY" | grep -q '"status":"ok"'; then
            echo -e "[$TIMESTAMP] ${GREEN}✅ Healthy${NC} - Response time: $(curl -s -o /dev/null -w "%{time_total}" $API_URL/api/health)s"
        else
            echo -e "[$TIMESTAMP] ${RED}❌ Unhealthy${NC} - HTTP $HTTP_CODE"
        fi
        
        sleep 30
    done
}

# Database query function
db_query() {
    echo -e "${BLUE}Enter your SQL query:${NC}"
    read -p "> " QUERY
    
    cd preempio/workers
    wrangler d1 execute preempio-db --command="$QUERY"
    cd ../..
}

# Main loop
while true; do
    show_menu
    read -p "Select option (1-9): " choice
    
    case $choice in
        1)
            tail_logs
            ;;
        2)
            show_db_stats
            ;;
        3)
            check_health
            ;;
        4)
            check_errors
            ;;
        5)
            test_stripe
            ;;
        6)
            system_report
            ;;
        7)
            continuous_monitor
            ;;
        8)
            db_query
            ;;
        9)
            echo "Exiting monitoring dashboard..."
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid option. Please select 1-9.${NC}"
            ;;
    esac
done