#!/bin/bash

# Stripe Setup Helper Script
echo "💳 Stripe Configuration Helper"
echo "=============================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}This script will help you configure Stripe for Preempio${NC}"
echo ""

# Check if .env.local exists
if [ ! -f "preempio/.env.local" ]; then
    echo "Creating .env.local from template..."
    cp preempio/.env.example preempio/.env.local
fi

echo "📋 Stripe Setup Steps:"
echo ""
echo "1. Go to https://dashboard.stripe.com"
echo "2. Make sure you're in TEST mode (toggle in dashboard)"
echo ""

echo -e "${YELLOW}Step 1: Get your API keys${NC}"
echo "----------------------------------------"
echo "Navigate to: Developers → API keys"
echo ""
echo "Copy your keys and paste them here:"
echo ""

read -p "Publishable key (pk_test_...): " STRIPE_PK
read -p "Secret key (sk_test_...): " STRIPE_SK

echo ""
echo -e "${YELLOW}Step 2: Create Products${NC}"
echo "----------------------------------------"
echo "Navigate to: Products → Add product"
echo ""
echo "Create these products:"
echo ""
echo "1. Professional Plan"
echo "   - Name: Preempio Professional"
echo "   - Price: \$49.00"
echo "   - Billing: Recurring monthly"
echo ""
echo "2. Enterprise Plan"
echo "   - Name: Preempio Enterprise"  
echo "   - Price: \$199.00"
echo "   - Billing: Recurring monthly"
echo ""
echo "After creating, copy the PRICE IDs (not product IDs!)"
echo ""

read -p "Professional Price ID (price_...): " PRO_PRICE_ID
read -p "Enterprise Price ID (price_...): " ENT_PRICE_ID

echo ""
echo -e "${YELLOW}Step 3: Configure Webhook${NC}"
echo "----------------------------------------"
echo "Navigate to: Developers → Webhooks → Add endpoint"
echo ""
echo "Endpoint URL: https://preempio-api.ernijs-ansons.workers.dev/api/stripe/webhook"
echo ""
echo "Select these events:"
echo "  ✓ checkout.session.completed"
echo "  ✓ customer.subscription.created"
echo "  ✓ customer.subscription.updated"
echo "  ✓ customer.subscription.deleted"
echo "  ✓ invoice.payment_succeeded"
echo "  ✓ invoice.payment_failed"
echo ""
echo "After creating, click on the webhook to see the signing secret"
echo ""

read -p "Webhook signing secret (whsec_...): " WEBHOOK_SECRET

echo ""
echo -e "${GREEN}✅ Updating configuration...${NC}"

# Update .env.local
sed -i.bak "s|NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=.*|NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=$STRIPE_PK|" preempio/.env.local
sed -i.bak "s|NEXT_PUBLIC_STRIPE_PRO_PRICE_ID=.*|NEXT_PUBLIC_STRIPE_PRO_PRICE_ID=$PRO_PRICE_ID|" preempio/.env.local
sed -i.bak "s|NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID=.*|NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID=$ENT_PRICE_ID|" preempio/.env.local

echo ""
echo -e "${GREEN}✅ Frontend configuration updated!${NC}"
echo ""
echo "Now setting Worker secrets..."
echo ""

cd preempio/workers

# Set Stripe secrets
echo "$STRIPE_SK" | wrangler secret put STRIPE_SECRET_KEY
echo "$WEBHOOK_SECRET" | wrangler secret put STRIPE_WEBHOOK_SECRET

cd ../..

echo ""
echo -e "${GREEN}🎉 Stripe configuration complete!${NC}"
echo ""
echo "Test your setup:"
echo "1. Deploy your app: ./launch.sh"
echo "2. Visit /pricing page"
echo "3. Try purchasing with test card: 4242 4242 4242 4242"
echo "4. Check webhook logs in Stripe dashboard"
echo ""
echo -e "${BLUE}Remember to switch to LIVE mode when ready for production!${NC}"