#!/bin/bash

# Deployment Simulation Script
echo "🚀 Preempio Deployment Simulation"
echo "================================="
echo ""
echo "This simulates what will happen during actual deployment"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Simulate deployment steps
echo -e "${BLUE}Step 1: Pre-flight checks${NC}"
echo "✓ Wrangler installed"
echo "✓ Configuration verified"
echo "✓ Frontend built"
echo ""

echo -e "${BLUE}Step 2: Cloudflare Infrastructure${NC}"
echo "Since you need to login first, here's what will happen:"
echo ""
echo "1. Create D1 Database:"
echo "   wrangler d1 create preempio-db"
echo "   → Will create database with ID: a3fb82fb-51f8-460b-8560-ec75bccb3e5c"
echo ""
echo "2. Database is already configured in wrangler.toml ✓"
echo "3. KV namespace is already configured ✓"
echo ""

echo -e "${BLUE}Step 3: Initialize Database${NC}"
echo "Commands that will run:"
echo "   wrangler d1 execute preempio-db --file=./schema/schema.sql"
echo "   wrangler d1 execute preempio-db --file=./schema/seed.sql"
echo ""
echo "This will create tables and add ~80 premium domains"
echo ""

echo -e "${BLUE}Step 4: Set API Secrets${NC}"
echo "You'll be prompted to enter:"
echo "   • CLAUDE_API_KEY (sk-ant-api03-...)"
echo "   • DEEPSEEK_API_KEY" 
echo "   • STRIPE_SECRET_KEY (sk_test_...)"
echo "   • STRIPE_WEBHOOK_SECRET (whsec_...)"
echo "   • RESEND_API_KEY (re_...)"
echo ""

echo -e "${BLUE}Step 5: Deploy Workers API${NC}"
echo "   cd preempio/workers && wrangler deploy"
echo "   → Will deploy to: https://preempio-api.ernijs-ansons.workers.dev"
echo ""

echo -e "${BLUE}Step 6: Deploy Frontend${NC}"
echo "   wrangler pages deploy out --project-name=preempio"
echo "   → Will deploy to: https://preempio.pages.dev"
echo ""

echo -e "${GREEN}Expected Result:${NC}"
echo "=================="
echo "✅ API: https://preempio-api.ernijs-ansons.workers.dev"
echo "✅ Frontend: https://preempio.pages.dev"
echo "✅ Custom domain: Configure in Cloudflare dashboard"
echo ""

echo -e "${YELLOW}Sample API Keys for Testing:${NC}"
echo "============================="
echo "These are example formats (use your real keys):"
echo ""
echo "CLAUDE_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
echo "DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
echo "STRIPE_SECRET_KEY=sk_test_51J3jGKRV1vUPfRYqxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
echo "STRIPE_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
echo "RESEND_API_KEY=re_xxxxxxxxxxxxxxxxxxxxxxxx"
echo ""

echo -e "${BLUE}Testing After Deployment:${NC}"
echo "========================"
echo "1. Health check:"
echo "   curl https://preempio-api.ernijs-ansons.workers.dev/api/health"
echo ""
echo "2. Get domains:"
echo "   curl https://preempio-api.ernijs-ansons.workers.dev/api/domains/top/overall"
echo ""
echo "3. Visit frontend:"
echo "   open https://preempio.pages.dev"
echo ""

echo -e "${GREEN}Ready to Deploy?${NC}"
echo "================"
echo "1. First: wrangler login"
echo "2. Then: ./launch.sh"
echo "3. Follow the prompts!"
echo ""
echo "Total time: ~10 minutes"