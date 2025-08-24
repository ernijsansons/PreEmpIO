#!/bin/bash

# Deployment Verification Script
echo "🔍 Preempio Deployment Verification"
echo "==================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check results
READY=true

echo -e "${BLUE}Checking deployment readiness...${NC}"
echo ""

# 1. Check if wrangler is installed
echo -n "1. Wrangler CLI: "
if command -v wrangler &> /dev/null; then
    echo -e "${GREEN}✅ Installed${NC}"
else
    echo -e "${RED}❌ Not installed${NC}"
    echo "   Run: npm install -g wrangler"
    READY=false
fi

# 2. Check if logged in to Cloudflare
echo -n "2. Cloudflare login: "
if wrangler whoami &> /dev/null; then
    echo -e "${GREEN}✅ Logged in${NC}"
else
    echo -e "${RED}❌ Not logged in${NC}"
    echo "   Run: wrangler login"
    READY=false
fi

# 3. Check wrangler.toml configuration
echo -n "3. Wrangler config: "
if [ -f "preempio/workers/wrangler.toml" ]; then
    if grep -q "your-d1-database-id\|your-kv-namespace-id" preempio/workers/wrangler.toml; then
        echo -e "${RED}❌ Has placeholder values${NC}"
        READY=false
    else
        echo -e "${GREEN}✅ Configured${NC}"
    fi
else
    echo -e "${RED}❌ Not found${NC}"
    READY=false
fi

# 4. Check frontend build
echo -n "4. Frontend build: "
if [ -d "preempio/out" ] && [ -f "preempio/out/index.html" ]; then
    echo -e "${GREEN}✅ Built${NC}"
else
    echo -e "${YELLOW}⚠️  Not built (will build during deployment)${NC}"
fi

# 5. Check .env.local
echo -n "5. Environment config: "
if [ -f "preempio/.env.local" ]; then
    if grep -q "pk_test_your_publishable_key_here" preempio/.env.local; then
        echo -e "${YELLOW}⚠️  Has placeholder Clerk keys${NC}"
        echo "   Note: Static export works without Clerk auth"
    else
        echo -e "${GREEN}✅ Configured${NC}"
    fi
else
    echo -e "${RED}❌ Missing .env.local${NC}"
    READY=false
fi

# 6. Check Stripe configuration
echo -n "6. Stripe config: "
if grep -q "NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_" preempio/.env.local 2>/dev/null; then
    echo -e "${GREEN}✅ Configured${NC}"
else
    echo -e "${YELLOW}⚠️  Missing Stripe keys${NC}"
fi

# 7. Check database files
echo -n "7. Database schema: "
if [ -f "preempio/workers/schema/schema.sql" ] && [ -f "preempio/workers/schema/seed.sql" ]; then
    echo -e "${GREEN}✅ Ready${NC}"
else
    echo -e "${RED}❌ Missing schema files${NC}"
    READY=false
fi

# 8. Check if D1 database exists
echo -n "8. D1 Database: "
if cd preempio/workers && wrangler d1 list 2>/dev/null | grep -q "preempio-db"; then
    echo -e "${GREEN}✅ Exists${NC}"
    cd ../..
else
    echo -e "${YELLOW}⚠️  Not created yet (will create during deployment)${NC}"
    cd ../..
fi

# 9. Check package dependencies
echo -n "9. Dependencies: "
if [ -d "preempio/node_modules" ] && [ -d "preempio/workers/node_modules" ]; then
    echo -e "${GREEN}✅ Installed${NC}"
else
    echo -e "${YELLOW}⚠️  Not fully installed (will install during deployment)${NC}"
fi

# Summary
echo ""
echo "=================================="
echo -e "${BLUE}Deployment Readiness Summary${NC}"
echo "=================================="

if [ "$READY" = true ]; then
    echo -e "${GREEN}✅ READY TO DEPLOY!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Run: ./launch.sh"
    echo "2. Enter API keys when prompted"
    echo "3. Wait for deployment to complete (~5 minutes)"
    echo ""
    echo "Optional pre-deployment tasks:"
    echo "- Set up Stripe products in dashboard"
    echo "- Configure Clerk authentication (or use static export)"
else
    echo -e "${RED}❌ NOT READY - Fix issues above${NC}"
    echo ""
    echo "Required fixes:"
    echo "1. Install wrangler: npm install -g wrangler"
    echo "2. Login to Cloudflare: wrangler login"
    echo "3. Update wrangler.toml with real IDs"
fi

echo ""
echo "Current configuration:"
echo "---------------------"
echo "API URL: https://preempio-api.ernijs-ansons.workers.dev"
echo "D1 Database ID: $(grep 'database_id' preempio/workers/wrangler.toml 2>/dev/null | cut -d'"' -f2)"
echo "KV Namespace ID: $(grep -A1 'DOMAIN_CACHE' preempio/workers/wrangler.toml 2>/dev/null | grep 'id' | cut -d'"' -f2)"

# Check for required secrets
echo ""
echo "Required API secrets (set during deployment):"
echo "--------------------------------------------"
echo "- CLAUDE_API_KEY"
echo "- DEEPSEEK_API_KEY"
echo "- STRIPE_SECRET_KEY"
echo "- STRIPE_WEBHOOK_SECRET"
echo "- RESEND_API_KEY"
echo ""
echo -e "${BLUE}Make sure you have these keys ready before running launch.sh${NC}"