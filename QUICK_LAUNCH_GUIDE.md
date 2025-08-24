# 🚀 Quick Launch Guide - Preempio

## Prerequisites
Make sure you have:
- [ ] Cloudflare account
- [ ] Stripe account  
- [ ] API keys ready (Claude, DeepSeek, Resend)
- [ ] Node.js installed
- [ ] Wrangler CLI installed (`npm install -g wrangler`)

## Step 1: Login to Cloudflare
```bash
wrangler login
```

## Step 2: Create Cloudflare Resources
```bash
# Create D1 database
wrangler d1 create preempio-db

# Create KV namespace
wrangler kv:namespace create DOMAIN_CACHE

# Note the IDs that are displayed!
```

## Step 3: Update Configuration
Edit `preempio/workers/wrangler.toml` with the IDs from step 2:
```toml
[[d1_databases]]
binding = "DB"
database_name = "preempio-db"
database_id = "YOUR-D1-DATABASE-ID-HERE"

[[kv_namespaces]]
binding = "DOMAIN_CACHE"
id = "YOUR-KV-NAMESPACE-ID-HERE"
```

## Step 4: Initialize Database
```bash
cd preempio/workers
npm install

# Initialize database schema
wrangler d1 execute preempio-db --file=./schema/schema.sql

# Seed initial data
wrangler d1 execute preempio-db --file=./schema/seed.sql
```

## Step 5: Set API Secrets
```bash
# Still in preempio/workers directory
npm run secrets:set

# You'll be prompted for:
# - CLAUDE_API_KEY
# - DEEPSEEK_API_KEY  
# - KIMI_API_KEY (optional)
# - CLERK_SECRET_KEY
# - STRIPE_SECRET_KEY
# - STRIPE_WEBHOOK_SECRET
# - RESEND_API_KEY
```

## Step 6: Deploy Everything
```bash
# Go back to preempio root
cd ..

# Run the deployment script
chmod +x deploy.sh
./deploy.sh
```

## Step 7: Configure Stripe
1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. Create products:
   - Professional Plan: $49/month
   - Enterprise Plan: $199/month
3. Set up webhook:
   - Endpoint URL: `https://api.preempio.com/api/stripe/webhook`
   - Events: `checkout.session.completed`, `customer.subscription.*`, `invoice.*`
4. Copy the webhook signing secret and update it using:
   ```bash
   cd workers
   wrangler secret put STRIPE_WEBHOOK_SECRET
   ```

## Step 8: Configure Custom Domain
1. Go to Cloudflare Pages dashboard
2. Select your `preempio` project
3. Go to Custom domains
4. Add `preempio.com` (or your domain)
5. Follow DNS setup instructions

## Step 9: Test Everything
```bash
# Check API health
curl https://api.preempio.com/api/health

# Visit your site
# https://preempio.com (or your Pages URL)
```

## 🎉 You're Live!

### Quick Verification Checklist
- [ ] Homepage loads correctly
- [ ] Domain search works
- [ ] Authentication works (sign up/login)
- [ ] Pricing page shows plans
- [ ] Legal pages accessible (Privacy, Terms, Cookies)

### Monitor Your Launch
```bash
# Watch API logs
cd preempio/workers
wrangler tail

# Check Cloudflare Analytics for traffic
# Check Stripe Dashboard for payments
```

## Troubleshooting

### If deployment fails:
```bash
# Check you're logged in
wrangler whoami

# Check your wrangler.toml has correct IDs
# Make sure all dependencies are installed
```

### If API doesn't work:
```bash
# Check secrets are set
wrangler secret list

# Check logs
wrangler tail
```

### If payments fail:
- Verify Stripe webhook secret is correct
- Check webhook endpoint in Stripe dashboard
- Ensure products have correct price IDs

## Cost Summary
- **Infrastructure**: $0/month (Cloudflare free tier)
- **APIs**: ~$15-45/month (usage-based)
- **Stripe**: 2.9% + 30¢ per transaction

---

**Need help?** Check the detailed guides:
- `/DEPLOYMENT_CHECKLIST.md`
- `/preempio/LAUNCH_CHECKLIST.md`
- `/STRIPE_SETUP_GUIDE.md`