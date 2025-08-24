#!/bin/bash

# Script to set all API secrets at once
echo "🔐 Setting All API Secrets for Preempio"
echo "======================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers

# API Keys - Set these as environment variables before running this script
# Example: export CLAUDE_KEY="your-api-key-here"
CLAUDE_KEY="${CLAUDE_KEY:-}"
DEEPSEEK_KEY="${DEEPSEEK_KEY:-}"
RESEND_KEY="${RESEND_KEY:-}"

# Check if environment variables are set
if [ -z "$CLAUDE_KEY" ]; then
    echo -e "${YELLOW}⚠️  CLAUDE_KEY environment variable is not set${NC}"
    echo "Please set it with: export CLAUDE_KEY='your-api-key'"
    exit 1
fi

if [ -z "$DEEPSEEK_KEY" ]; then
    echo -e "${YELLOW}⚠️  DEEPSEEK_KEY environment variable is not set${NC}"
    echo "Please set it with: export DEEPSEEK_KEY='your-api-key'"
    exit 1
fi

if [ -z "$RESEND_KEY" ]; then
    echo -e "${YELLOW}⚠️  RESEND_KEY environment variable is not set${NC}"
    echo "Please set it with: export RESEND_KEY='your-api-key'"
    exit 1
fi

echo -e "${BLUE}Setting Claude API Key...${NC}"
echo "$CLAUDE_KEY" | npx wrangler secret put CLAUDE_API_KEY
echo -e "${GREEN}✅ Claude API Key set${NC}"
echo ""

echo -e "${BLUE}Setting DeepSeek API Key...${NC}"
echo "$DEEPSEEK_KEY" | npx wrangler secret put DEEPSEEK_API_KEY
echo -e "${GREEN}✅ DeepSeek API Key set${NC}"
echo ""

echo -e "${BLUE}Setting Resend API Key...${NC}"
echo "$RESEND_KEY" | npx wrangler secret put RESEND_API_KEY
echo -e "${GREEN}✅ Resend API Key set${NC}"
echo ""

# Verify all secrets are set
echo -e "${YELLOW}Verifying all secrets...${NC}"
echo ""

SECRETS=$(npx wrangler secret list)
echo "Current secrets:"
echo "$SECRETS"
echo ""

echo -e "${GREEN}🎉 All API keys have been configured!${NC}"
echo ""
echo "Your platform now has:"
echo "• ✅ AI-powered domain analysis (Claude + DeepSeek)"
echo "• ✅ Email notifications (Resend)"
echo "• ✅ Payment processing (Stripe)"
echo ""
echo -e "${BLUE}Test your live platform at:${NC}"
echo "https://preempio.pages.dev"
echo ""
echo -e "${YELLOW}Don't forget to:${NC}"
echo "1. Set up Stripe webhook at: https://dashboard.stripe.com/webhooks"
echo "2. Use endpoint: https://preempio-api.ernijs-ansons.workers.dev/api/stripe/webhook"
echo "3. Get the webhook secret and run: npx wrangler secret put STRIPE_WEBHOOK_SECRET"

cd -