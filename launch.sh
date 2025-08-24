#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🚀 Preempio Launch Script"
echo "========================"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command_exists node; then
    echo -e "${RED}❌ Node.js is not installed${NC}"
    echo "Please install Node.js from https://nodejs.org"
    exit 1
fi

if ! command_exists wrangler; then
    echo -e "${YELLOW}⚠️  Wrangler CLI not found. Installing...${NC}"
    npm install -g wrangler
fi

# Check if logged in to Cloudflare
echo ""
echo "🔐 Checking Cloudflare login..."
if ! wrangler whoami &> /dev/null; then
    echo -e "${YELLOW}Please login to Cloudflare:${NC}"
    wrangler login
fi

echo -e "${GREEN}✅ Logged in to Cloudflare${NC}"

# Check if wrangler.toml has placeholder IDs
echo ""
echo "📝 Checking configuration..."
cd preempio/workers

if grep -q "your-d1-database-id\|your-kv-namespace-id" wrangler.toml; then
    echo -e "${RED}❌ wrangler.toml still has placeholder values${NC}"
    echo ""
    echo "You need to:"
    echo "1. Create D1 database: wrangler d1 create preempio-db"
    echo "2. Create KV namespace: wrangler kv:namespace create DOMAIN_CACHE"
    echo "3. Update wrangler.toml with the IDs"
    exit 1
fi

echo -e "${GREEN}✅ Configuration looks good${NC}"

# Initialize database
echo ""
echo "🗄️  Initializing database..."
echo "Running schema..."
wrangler d1 execute preempio-db --file=./schema/schema.sql --yes

echo "Running seed data..."
wrangler d1 execute preempio-db --file=./schema/seed.sql --yes

echo -e "${GREEN}✅ Database initialized${NC}"

# Check if secrets are set
echo ""
echo "🔑 Checking API secrets..."
SECRETS_NEEDED=("CLAUDE_API_KEY" "DEEPSEEK_API_KEY" "STRIPE_SECRET_KEY" "STRIPE_WEBHOOK_SECRET" "RESEND_API_KEY")
MISSING_SECRETS=()

for secret in "${SECRETS_NEEDED[@]}"; do
    if ! wrangler secret list | grep -q "$secret"; then
        MISSING_SECRETS+=("$secret")
    fi
done

if [ ${#MISSING_SECRETS[@]} -ne 0 ]; then
    echo -e "${YELLOW}⚠️  Missing secrets: ${MISSING_SECRETS[*]}${NC}"
    echo ""
    echo "Would you like to set them now? (y/n)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        npm run secrets:set
    else
        echo "Please run 'npm run secrets:set' later to configure secrets"
    fi
else
    echo -e "${GREEN}✅ All required secrets are configured${NC}"
fi

# Deploy Workers API
echo ""
echo "🚀 Deploying Workers API..."
wrangler deploy
API_URL=$(wrangler deployment list | grep -oP 'https://[^\s]+\.workers\.dev' | head -1)
echo -e "${GREEN}✅ Workers API deployed${NC}"

# Deploy Frontend
echo ""
echo "📄 Deploying Frontend to Cloudflare Pages..."
cd ../..
cd preempio

# Check if static build exists
if [ ! -d "out" ]; then
    echo "Building frontend..."
    npm run build
    npm run export
fi

wrangler pages deploy out --project-name=preempio
PAGES_URL=$(wrangler pages deployment list --project-name=preempio | grep -oP 'https://[^\s]+\.pages\.dev' | head -1)
echo -e "${GREEN}✅ Frontend deployed${NC}"

# Summary
echo ""
echo "🎉 ${GREEN}Deployment Complete!${NC}"
echo "===================="
echo ""
echo "📱 Frontend URL: $PAGES_URL"
echo "🔧 API URL: $API_URL"
echo ""
echo "📋 Next Steps:"
echo "1. Configure custom domain in Cloudflare Pages dashboard"
echo "2. Set up Stripe products and webhook:"
echo "   - Professional Plan: \$49/month"
echo "   - Enterprise Plan: \$199/month"
echo "   - Webhook URL: https://api.preempio.com/api/stripe/webhook"
echo "3. Test the application:"
echo "   - Sign up for an account"
echo "   - Search for domains"
echo "   - Try the AI analysis (requires Pro plan)"
echo ""
echo "📊 Monitor your deployment:"
echo "   - API logs: wrangler tail"
echo "   - Analytics: Cloudflare dashboard"
echo "   - Errors: Check Workers logs"
echo ""
echo "🔗 Useful Links:"
echo "   - Cloudflare Dashboard: https://dash.cloudflare.com"
echo "   - Stripe Dashboard: https://dashboard.stripe.com"
echo "   - Documentation: /DEPLOYMENT_CHECKLIST.md"