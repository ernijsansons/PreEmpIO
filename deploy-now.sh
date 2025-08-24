#!/bin/bash

# Real Deployment Script for Preempio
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

# Step 1: Check if logged in
echo -e "${BLUE}Step 1: Checking Cloudflare login...${NC}"
if ! wrangler whoami &> /dev/null; then
    echo -e "${YELLOW}Please login to Cloudflare first${NC}"
    wrangler login
    echo ""
    echo "After logging in, run this script again"
    exit 0
fi
echo -e "${GREEN}✅ Logged in to Cloudflare${NC}"
echo ""

# Step 2: Deploy Workers API
echo -e "${BLUE}Step 2: Deploying Workers API...${NC}"
cd preempio/workers

# Check if database exists, if not create it
echo "Checking D1 database..."
if ! wrangler d1 list | grep -q "preempio-db"; then
    echo "Creating D1 database..."
    wrangler d1 create preempio-db
    echo ""
    echo -e "${YELLOW}⚠️  Please update wrangler.toml with the new database ID${NC}"
    echo "Then run this script again"
    exit 1
fi

# Initialize database
echo "Initializing database schema..."
wrangler d1 execute preempio-db --file=./schema/schema.sql --yes
check_status

echo "Loading seed data..."
wrangler d1 execute preempio-db --file=./schema/seed.sql --yes
check_status

# Deploy Workers
echo "Deploying Workers API..."
wrangler deploy
check_status

# Get the deployed URL
API_URL=$(wrangler deployments list | grep -oP 'https://[^\s]+\.workers\.dev' | head -1)
echo -e "${GREEN}✅ Workers API deployed to: $API_URL${NC}"

cd ../..
echo ""

# Step 3: Deploy Frontend
echo -e "${BLUE}Step 3: Deploying Frontend...${NC}"
cd preempio

# Check if build exists
if [ ! -d "out" ]; then
    echo "Building frontend..."
    npm run build
    npm run export
    check_status
fi

echo "Deploying to Cloudflare Pages..."
wrangler pages deploy out --project-name=preempio
check_status

# Get the Pages URL
PAGES_URL=$(wrangler pages deployment list --project-name=preempio | grep -oP 'https://[^\s]+\.pages\.dev' | head -1)
echo -e "${GREEN}✅ Frontend deployed to: $PAGES_URL${NC}"

cd ..
echo ""

# Step 4: Configure API Secrets
echo -e "${BLUE}Step 4: Setting API Secrets...${NC}"
echo "You'll now be prompted to enter your API keys"
echo ""

cd preempio/workers

# Array of secrets to set
declare -a secrets=(
    "CLAUDE_API_KEY:Claude API Key (sk-ant-api03-...)"
    "DEEPSEEK_API_KEY:DeepSeek API Key"
    "STRIPE_SECRET_KEY:Stripe Secret Key (sk_test_... or sk_live_...)"
    "STRIPE_WEBHOOK_SECRET:Stripe Webhook Secret (whsec_...)"
    "RESEND_API_KEY:Resend Email API Key (re_...)"
)

for secret_info in "${secrets[@]}"; do
    IFS=':' read -r secret_name secret_desc <<< "$secret_info"
    
    echo -e "${YELLOW}Setting $secret_desc${NC}"
    
    # Check if secret already exists
    if wrangler secret list | grep -q "$secret_name"; then
        echo -n "Secret already exists. Update it? (y/n): "
        read -r response
        if [[ ! "$response" =~ ^[Yy]$ ]]; then
            echo "Skipping $secret_name"
            continue
        fi
    fi
    
    wrangler secret put "$secret_name"
    echo ""
done

cd ../..
echo ""

# Step 5: Test Deployment
echo -e "${BLUE}Step 5: Testing Deployment...${NC}"
echo "Running health check..."
HEALTH_RESPONSE=$(curl -s "$API_URL/api/health")
if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
    echo -e "${GREEN}✅ API is healthy${NC}"
else
    echo -e "${RED}❌ API health check failed${NC}"
    echo "Response: $HEALTH_RESPONSE"
fi

echo ""
echo "Checking domain data..."
DOMAINS_RESPONSE=$(curl -s "$API_URL/api/domains/top/overall" | head -c 100)
if echo "$DOMAINS_RESPONSE" | grep -q '"domains"'; then
    echo -e "${GREEN}✅ Domain API working${NC}"
else
    echo -e "${YELLOW}⚠️  Domain API may have issues${NC}"
fi

echo ""
echo "=================================="
echo -e "${GREEN}🎉 Deployment Complete!${NC}"
echo "=================================="
echo ""
echo "📱 Frontend: $PAGES_URL"
echo "🔧 API: $API_URL"
echo ""
echo "📋 Next Steps:"
echo "1. Visit your site: $PAGES_URL"
echo "2. Configure Stripe webhook:"
echo "   - URL: $API_URL/api/stripe/webhook"
echo "   - Events: checkout.session.completed, customer.subscription.*, invoice.*"
echo "3. Test payment flow with card: 4242 4242 4242 4242"
echo "4. Configure custom domain in Cloudflare Pages"
echo ""
echo "🔍 Monitoring:"
echo "   - View logs: cd preempio/workers && wrangler tail"
echo "   - Check analytics: Cloudflare dashboard"
echo "   - Test suite: ./test-deployment.sh"
echo ""
echo -e "${BLUE}Your AI-powered domain intelligence platform is now live!${NC}"