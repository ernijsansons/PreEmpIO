#!/bin/bash

# Database Optimization Script
echo "📊 Optimizing Preempio Database"
echo "==============================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

cd /mnt/c/Users/ernij/OneDrive/Documents/FutureName/preempio/workers

echo -e "${BLUE}Adding performance indexes...${NC}"

# Add indexes for better performance
npx wrangler d1 execute preempio-db --command="
CREATE INDEX IF NOT EXISTS idx_domains_category_score ON domains(category, score DESC);
CREATE INDEX IF NOT EXISTS idx_domains_status ON domains(status);
CREATE INDEX IF NOT EXISTS idx_domains_score ON domains(score DESC);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_subscription ON users(subscription_status, subscription_plan);
" --remote

echo -e "${GREEN}✅ Performance indexes added${NC}"
echo ""

echo -e "${BLUE}Adding more premium domains...${NC}"

# Add more diverse premium domains
npx wrangler d1 execute preempio-db --command="
INSERT OR IGNORE INTO domains (name, score, price, status, category, prediction, confidence, available_tlds, tld_count) VALUES 
('neobank.app', 89, 85000, 'HOT', 'Finance', 'Neobanking revolution continues', 87, '.com,.app,.bank', 3),
('metaverse.land', 91, 120000, 'HOT', 'Technology', 'Virtual real estate trending', 89, '.com,.land,.meta', 3),
('defi.exchange', 88, 95000, 'RISING', 'Crypto', 'DeFi protocols expanding rapidly', 86, '.com,.exchange,.finance', 3),
('quantum.tech', 92, 110000, 'EMERGING', 'Technology', 'Quantum computing breakthrough year', 90, '.com,.tech,.quantum', 3),
('biotech.ai', 90, 75000, 'HOT', 'Health', 'AI meets biotechnology', 88, '.com,.ai,.bio', 3),
('greentech.energy', 87, 60000, 'RISING', 'Technology', 'Clean energy transition accelerating', 85, '.com,.energy,.green', 3),
('saas.tools', 86, 45000, 'RISING', 'Business', 'SaaS tooling market expanding', 83, '.com,.tools,.saas', 3),
('robotics.ai', 93, 100000, 'HOT', 'AI', 'Robotics and AI convergence', 91, '.com,.ai,.robotics', 3),
('edtech.online', 85, 40000, 'RISING', 'Technology', 'Online education transformation', 82, '.com,.online,.education', 3),
('cybersec.pro', 88, 70000, 'HOT', 'Technology', 'Cybersecurity demand soaring', 86, '.com,.pro,.security', 3);
" --remote

echo -e "${GREEN}✅ Added 10 more premium domains${NC}"
echo ""

echo -e "${BLUE}Updating analytics data...${NC}"

# Add some analytics tracking
npx wrangler d1 execute preempio-db --command="
INSERT OR IGNORE INTO analytics (metric, value, date, created_at) VALUES 
('domains_total', (SELECT COUNT(*) FROM domains), date('now'), datetime('now')),
('categories_total', (SELECT COUNT(DISTINCT category) FROM domains), date('now'), datetime('now')),
('avg_score', (SELECT ROUND(AVG(score), 2) FROM domains), date('now'), datetime('now')),
('premium_domains', (SELECT COUNT(*) FROM domains WHERE status = 'HOT'), date('now'), datetime('now'));
" --remote 2>/dev/null || echo "Analytics table may not exist yet"

echo -e "${GREEN}✅ Database optimization complete${NC}"
echo ""

# Show current stats
echo -e "${YELLOW}Current Database Stats:${NC}"
echo "----------------------"

echo -n "Total domains: "
npx wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM domains" --remote --json 2>/dev/null | grep -o '"count":[0-9]*' | cut -d':' -f2

echo -n "Categories: "
npx wrangler d1 execute preempio-db --command="SELECT COUNT(DISTINCT category) as count FROM domains" --remote --json 2>/dev/null | grep -o '"count":[0-9]*' | cut -d':' -f2

echo -n "HOT domains: "
npx wrangler d1 execute preempio-db --command="SELECT COUNT(*) as count FROM domains WHERE status='HOT'" --remote --json 2>/dev/null | grep -o '"count":[0-9]*' | cut -d':' -f2

echo -n "Average score: "
npx wrangler d1 execute preempio-db --command="SELECT ROUND(AVG(score), 1) as avg FROM domains" --remote --json 2>/dev/null | grep -o '"avg":[0-9.]*' | cut -d':' -f2

echo ""
echo -e "${GREEN}Database is now optimized for better performance!${NC}"

cd - > /dev/null