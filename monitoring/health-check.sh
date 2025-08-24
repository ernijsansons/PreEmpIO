#!/bin/bash

# Automated Health Check Script for Preempio
# Run this via cron for automated monitoring

# Configuration
API_BASE="https://preempio-api.ernijs-ansons.workers.dev"
FRONTEND_URL="https://preempio.pages.dev"
LOG_FILE="/tmp/preempio-health.log"
ALERT_EMAIL="your-email@example.com"  # Update this

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Timestamp
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "[$TIMESTAMP] Starting Preempio health check..." >> $LOG_FILE

# Function to send alert (placeholder - configure with your preferred method)
send_alert() {
    local message="$1"
    echo "[$TIMESTAMP] ALERT: $message" >> $LOG_FILE
    # Add your alerting mechanism here:
    # curl -X POST your-slack-webhook -d "{'text': '$message'}"
    # echo "$message" | mail -s "Preempio Alert" $ALERT_EMAIL
}

# Check API health
check_api() {
    local response=$(curl -s -w "%{http_code}" "$API_BASE/api/health" -o /tmp/health_response.json)
    local http_code="${response: -3}"
    
    if [ "$http_code" = "200" ]; then
        local status=$(cat /tmp/health_response.json | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
        if [ "$status" = "ok" ]; then
            echo -e "${GREEN}✅ API Health: OK${NC}"
            echo "[$TIMESTAMP] API Health: OK" >> $LOG_FILE
            return 0
        else
            echo -e "${RED}❌ API Health: Bad status ($status)${NC}"
            send_alert "API health check failed - bad status: $status"
            return 1
        fi
    else
        echo -e "${RED}❌ API Health: HTTP $http_code${NC}"
        send_alert "API health check failed - HTTP $http_code"
        return 1
    fi
}

# Check frontend
check_frontend() {
    local response=$(curl -s -w "%{http_code}" "$FRONTEND_URL" -o /dev/null)
    local http_code="${response: -3}"
    
    if [ "$http_code" = "200" ]; then
        echo -e "${GREEN}✅ Frontend: OK${NC}"
        echo "[$TIMESTAMP] Frontend: OK" >> $LOG_FILE
        return 0
    else
        echo -e "${RED}❌ Frontend: HTTP $http_code${NC}"
        send_alert "Frontend check failed - HTTP $http_code"
        return 1
    fi
}

# Check database (requires wrangler CLI)
check_database() {
    if command -v wrangler &> /dev/null; then
        local count=$(cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers && wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM domains" --json 2>/dev/null | jq -r '.[0].results[0].count' 2>/dev/null)
        
        if [ "$count" -gt 0 ] 2>/dev/null; then
            echo -e "${GREEN}✅ Database: OK ($count domains)${NC}"
            echo "[$TIMESTAMP] Database: OK ($count domains)" >> $LOG_FILE
            return 0
        else
            echo -e "${RED}❌ Database: No domains found${NC}"
            send_alert "Database check failed - no domains found"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠️ Database: Skipped (wrangler not available)${NC}"
        echo "[$TIMESTAMP] Database: Skipped (wrangler not available)" >> $LOG_FILE
        return 0
    fi
}

# Performance check
check_performance() {
    local response_time=$(curl -w "%{time_total}" -s -o /dev/null "$API_BASE/api/health")
    local threshold=2.0  # 2 seconds
    
    if (( $(echo "$response_time < $threshold" | bc -l) )); then
        echo -e "${GREEN}✅ Performance: ${response_time}s${NC}"
        echo "[$TIMESTAMP] Performance: ${response_time}s" >> $LOG_FILE
        return 0
    else
        echo -e "${YELLOW}⚠️ Performance: Slow (${response_time}s)${NC}"
        send_alert "API response time slow: ${response_time}s"
        return 1
    fi
}

# Main health check
main() {
    echo "🏥 Preempio Health Check - $TIMESTAMP"
    echo "=================================="
    
    local failed=0
    
    check_api || ((failed++))
    check_frontend || ((failed++))
    check_database || ((failed++))
    check_performance || ((failed++))
    
    echo ""
    if [ $failed -eq 0 ]; then
        echo -e "${GREEN}🎉 All systems operational!${NC}"
        echo "[$TIMESTAMP] All systems operational" >> $LOG_FILE
    else
        echo -e "${RED}⚠️ $failed system(s) have issues${NC}"
        echo "[$TIMESTAMP] $failed system(s) have issues" >> $LOG_FILE
        send_alert "Health check completed with $failed issues"
    fi
    
    echo "[$TIMESTAMP] Health check completed" >> $LOG_FILE
    echo "" >> $LOG_FILE
}

# Run if called directly
if [ "${BASH_SOURCE[0]}" = "${0}" ]; then
    main "$@"
fi