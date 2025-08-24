#!/bin/bash

# Frontend Deployment Script
echo "📱 Deploying Preempio Frontend"
echo "=============================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio

# Check if build exists
if [ ! -d "out" ]; then
    echo "Building frontend..."
    npm run build
    npm run export
fi

echo -e "${BLUE}Deploying to Cloudflare Pages...${NC}"
npx wrangler pages deploy out --project-name=preempio

echo ""
echo -e "${GREEN}✅ Frontend deployment complete!${NC}"
echo ""
echo "Your site will be available at:"
echo "https://preempio.pages.dev"
echo ""
echo "It may take a few minutes for the deployment to propagate."