#!/bin/bash

# Script to set API secrets
echo "🔐 Setting API Secrets for Preempio"
echo "===================================="
echo ""

cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}You'll be prompted to enter each API key${NC}"
echo "Press Enter after pasting each key"
echo ""

# Function to set secret
set_secret() {
    local secret_name=$1
    local secret_desc=$2
    
    echo -e "${YELLOW}$secret_desc${NC}"
    npx wrangler secret put "$secret_name"
    echo -e "${GREEN}✅ $secret_name set${NC}"
    echo ""
}

# Set each secret
echo "1/5: Claude API Key"
echo "Get it from: https://console.anthropic.com"
set_secret "CLAUDE_API_KEY" "Enter your Claude API Key (sk-ant-api03-...)"

echo "2/5: DeepSeek API Key"
echo "Get it from: https://platform.deepseek.com"
set_secret "DEEPSEEK_API_KEY" "Enter your DeepSeek API Key"

echo "3/5: Stripe Secret Key"
echo "Get it from: https://dashboard.stripe.com/apikeys"
set_secret "STRIPE_SECRET_KEY" "Enter your Stripe Secret Key (sk_test_... or sk_live_...)"

echo "4/5: Stripe Webhook Secret"
echo "Get it after creating webhook at: https://dashboard.stripe.com/webhooks"
set_secret "STRIPE_WEBHOOK_SECRET" "Enter your Stripe Webhook Secret (whsec_...)"

echo "5/5: Resend API Key"
echo "Get it from: https://resend.com/api-keys"
set_secret "RESEND_API_KEY" "Enter your Resend API Key (re_...)"

echo -e "${GREEN}🎉 All secrets configured!${NC}"
echo ""
echo "Next: Deploy the frontend with ./deploy-frontend.sh"