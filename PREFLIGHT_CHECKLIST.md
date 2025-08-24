# ✈️ Pre-Flight Checklist

## Before You Launch

### 1. Accounts Ready
- [ ] **Cloudflare Account** - https://cloudflare.com
- [ ] **Stripe Account** - https://stripe.com (with bank account connected)
- [ ] **Claude API Access** - https://console.anthropic.com
- [ ] **DeepSeek API Access** - https://platform.deepseek.com
- [ ] **Resend Account** - https://resend.com

### 2. API Keys Collected
Copy these to a secure note, you'll need them during setup:

```
CLAUDE_API_KEY=
DEEPSEEK_API_KEY=
KIMI_API_KEY= (optional)
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET= (get after creating webhook)
RESEND_API_KEY=
CLERK_SECRET_KEY= (if using auth)
```

### 3. Domain Ready
- [ ] Domain registered (e.g., preempio.com)
- [ ] Domain added to Cloudflare (for DNS management)

### 4. Local Setup
- [ ] Node.js installed (v18+)
- [ ] Git installed
- [ ] Terminal/Command line ready

### 5. Stripe Products
Plan what to charge:
- **Professional**: $49/month (Recommended)
- **Enterprise**: $199/month (Premium features)

## Launch Commands

Once everything above is ready, run:

```bash
# 1. Install Wrangler globally
npm install -g wrangler

# 2. Login to Cloudflare
wrangler login

# 3. Run the launch script
./launch.sh
```

## What Happens During Launch

1. **Infrastructure Creation** (~2 min)
   - Creates Cloudflare D1 database
   - Creates KV storage for caching
   - Sets up edge workers

2. **Configuration** (~5 min)
   - You'll enter API keys securely
   - Database gets initialized with data
   - Security settings configured

3. **Deployment** (~3 min)
   - API deploys to Cloudflare Workers
   - Frontend deploys to Cloudflare Pages
   - SSL certificates auto-configured

4. **Post-Deploy** (~10 min)
   - Configure Stripe products
   - Set up custom domain
   - Run initial tests

## Total Time: ~20 minutes

## Success Indicators

✅ You'll see these URLs after deployment:
- Frontend: `https://[your-project].pages.dev`
- API: `https://[your-api].workers.dev`

✅ Health check passes:
```bash
curl https://[your-api].workers.dev/api/health
# Should return: {"status":"ok","timestamp":"..."}
```

✅ Frontend loads with:
- Homepage with domain lists
- Working navigation
- Legal pages accessible

## Common Issues & Fixes

### "Not logged in to Cloudflare"
```bash
wrangler login
```

### "Database already exists"
This is fine, it means you've run setup before.

### "Secret already exists"
Also fine, you can update secrets anytime with:
```bash
wrangler secret put SECRET_NAME
```

### "Build failed"
```bash
cd preempio
npm install
npm run build
```

## Ready to Launch? 🚀

If all boxes are checked above, run:
```bash
./launch.sh
```

Your AI-powered domain intelligence platform will be live in ~20 minutes!