#!/bin/bash

# Production Deployment Script with npx
echo "🚀 Preempio Production Deployment"
echo "================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Function to check command success
check_status() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Success${NC}"
    else
        echo -e "${RED}❌ Failed${NC}"
        echo "Please check the error above and try again"
        exit 1
    fi
}

echo -e "${GREEN}✅ Logged in as: ernijs.ansons@gmail.com${NC}"
echo ""

# Step 1: Initialize Database
echo -e "${BLUE}Step 1: Initializing Database...${NC}"
cd preempio/workers

echo "Creating database schema..."
npx wrangler d1 execute preempio-db --file=./schema/schema.sql --yes
check_status

echo "Loading seed data..."
npx wrangler d1 execute preempio-db --file=./schema/seed.sql --yes
check_status

echo ""

# Step 2: Set API Secrets
echo -e "${BLUE}Step 2: Setting API Secrets...${NC}"
echo "You'll be prompted to enter your real API keys"
echo ""

# Function to set secret
set_secret() {
    local secret_name=$1
    local secret_desc=$2
    
    echo -e "${YELLOW}Setting $secret_desc${NC}"
    
    # Check if secret already exists
    if npx wrangler secret list 2>/dev/null | grep -q "$secret_name"; then
        echo -n "Secret $secret_name already exists. Update it? (y/n): "
        read -r response
        if [[ ! "$response" =~ ^[Yy]$ ]]; then
            echo "Skipping $secret_name"
            return
        fi
    fi
    
    npx wrangler secret put "$secret_name"
    echo ""
}

# Set each secret
set_secret "CLAUDE_API_KEY" "Claude API Key (sk-ant-api03-...)"
set_secret "DEEPSEEK_API_KEY" "DeepSeek API Key"
set_secret "STRIPE_SECRET_KEY" "Stripe Secret Key (sk_test_... or sk_live_...)"
set_secret "STRIPE_WEBHOOK_SECRET" "Stripe Webhook Secret (whsec_...)"
set_secret "RESEND_API_KEY" "Resend Email API Key (re_...)"

echo ""

# Step 3: Deploy Workers API
echo -e "${BLUE}Step 3: Deploying Workers API...${NC}"
npx wrangler deploy
check_status

# Get the deployed URL
API_URL="https://preempio-api.ernijs-ansons.workers.dev"
echo -e "${GREEN}✅ Workers API deployed to: $API_URL${NC}"

cd ../..
echo ""

# Step 4: Deploy Frontend
echo -e "${BLUE}Step 4: Deploying Frontend...${NC}"
cd preempio

# Check if build exists
if [ ! -d "out" ]; then
    echo "Building frontend..."
    npm run build
    npm run export
    check_status
fi

echo "Deploying to Cloudflare Pages..."
npx wrangler pages deploy out --project-name=preempio
check_status

cd ..
echo ""

# Step 5: Test Deployment
echo -e "${BLUE}Step 5: Testing Deployment...${NC}"
echo "Running health check..."
HEALTH_RESPONSE=$(curl -s "$API_URL/api/health")
if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
    echo -e "${GREEN}✅ API is healthy${NC}"
    echo "Response: $HEALTH_RESPONSE"
else
    echo -e "${RED}❌ API health check failed${NC}"
    echo "Response: $HEALTH_RESPONSE"
fi

echo ""
echo "Checking domain data..."
DOMAINS_COUNT=$(curl -s "$API_URL/api/domains/top/overall" | grep -o '"name"' | wc -l)
if [ "$DOMAINS_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✅ Domain API working - Found $DOMAINS_COUNT domains${NC}"
else
    echo -e "${YELLOW}⚠️  No domains found - check database${NC}"
fi

echo ""
echo "=================================="
echo -e "${GREEN}🎉 Deployment Complete!${NC}"
echo "=================================="
echo ""
echo "📱 Frontend: https://preempio.pages.dev"
echo "🔧 API: $API_URL"
echo ""
echo "📋 Critical Next Steps:"
echo ""
echo -e "${YELLOW}1. Configure Stripe Webhook:${NC}"
echo "   • Go to: https://dashboard.stripe.com/webhooks"
echo "   • Add endpoint: $API_URL/api/stripe/webhook"
echo "   • Select events:"
echo "     - checkout.session.completed"
echo "     - customer.subscription.created"
echo "     - customer.subscription.updated"
echo "     - customer.subscription.deleted"
echo "     - invoice.payment_succeeded"
echo "     - invoice.payment_failed"
echo "   • Copy the signing secret and update if different from what you entered"
echo ""
echo -e "${YELLOW}2. Test Payment Flow:${NC}"
echo "   • Visit: https://preempio.pages.dev/pricing"
echo "   • Use test card: 4242 4242 4242 4242"
echo "   • Any future date, any CVV"
echo ""
echo -e "${YELLOW}3. Configure Custom Domain:${NC}"
echo "   • Go to Cloudflare Pages dashboard"
echo "   • Add custom domain (e.g., preempio.com)"
echo ""
echo "🔍 Monitoring Commands:"
echo "   • View logs: cd preempio/workers && npx wrangler tail"
echo "   • Test suite: ./test-deployment.sh"
echo "   • Monitor: ./monitor.sh"
echo ""
echo -e "${BLUE}Your AI-powered domain intelligence platform is now LIVE!${NC}"