# 🔑 API Keys & Configuration Checklist

## Quick Links to Get Your Keys

### 1. **Clerk Authentication** (5,000 users free)
- Sign up: https://clerk.com
- Dashboard: https://dashboard.clerk.com
- Get these keys from your Clerk app dashboard:
  ```
  NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
  CLERK_SECRET_KEY=sk_test_...
  ```

### 2. **Stripe Payments** (Pay per transaction)
- Sign up: https://stripe.com
- Dashboard: https://dashboard.stripe.com
- Get these from API keys section:
  ```
  NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_... (or pk_live_...)
  STRIPE_SECRET_KEY=sk_test_... (or sk_live_...)
  ```
- After creating products, get:
  ```
  NEXT_PUBLIC_STRIPE_PRO_PRICE_ID=price_...
  NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID=price_...
  ```
- After setting up webhook:
  ```
  STRIPE_WEBHOOK_SECRET=whsec_...
  ```

### 3. **Claude AI** (Pay per use)
- Sign up: https://console.anthropic.com
- Get API key from settings:
  ```
  CLAUDE_API_KEY=sk-ant-api03-...
  ```

### 4. **DeepSeek AI** (Pay per use)
- Sign up: https://platform.deepseek.com
- Get API key from account settings:
  ```
  DEEPSEEK_API_KEY=sk-...
  ```

### 5. **Resend Email** (3,000 emails/month free)
- Sign up: https://resend.com
- Get API key from settings:
  ```
  RESEND_API_KEY=re_...
  ```

### 6. **Kimi AI** (Optional)
- Sign up: https://kimi.ai
- Get API key if available:
  ```
  KIMI_API_KEY=...
  ```

## Configuration Steps

### Step 1: Update Frontend Environment
Edit `preempio/.env.local`:
```bash
# Clerk Authentication
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_YOUR_KEY_HERE
CLERK_SECRET_KEY=sk_test_YOUR_KEY_HERE
NEXT_PUBLIC_CLERK_SIGN_IN_URL=/sign-in
NEXT_PUBLIC_CLERK_SIGN_UP_URL=/sign-up
NEXT_PUBLIC_CLERK_AFTER_SIGN_IN_URL=/
NEXT_PUBLIC_CLERK_AFTER_SIGN_UP_URL=/

# Cloudflare Workers API (already configured)
NEXT_PUBLIC_API_BASE_URL=https://preempio-api.ernijs-ansons.workers.dev/api

# Stripe
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_YOUR_KEY_HERE
NEXT_PUBLIC_STRIPE_PRO_PRICE_ID=price_YOUR_PRO_PRICE_ID
NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID=price_YOUR_ENTERPRISE_PRICE_ID
NEXT_PUBLIC_APP_URL=https://preempio.com
```

### Step 2: Configure API Secrets
Run from `preempio/workers` directory:
```bash
npm run secrets:set
```

You'll be prompted to enter:
1. `CLAUDE_API_KEY`
2. `DEEPSEEK_API_KEY`
3. `KIMI_API_KEY` (press Enter to skip if not using)
4. `CLERK_SECRET_KEY` (same as in .env.local)
5. `STRIPE_SECRET_KEY`
6. `STRIPE_WEBHOOK_SECRET`
7. `RESEND_API_KEY`

### Step 3: Create Stripe Products

1. Go to https://dashboard.stripe.com/products
2. Click "Add product"
3. Create Professional Plan:
   - Name: "Preempio Professional"
   - Price: $49.00
   - Billing: Monthly
   - Copy the price ID (starts with `price_`)
4. Create Enterprise Plan:
   - Name: "Preempio Enterprise"
   - Price: $199.00
   - Billing: Monthly
   - Copy the price ID

### Step 4: Set Up Stripe Webhook

1. Go to https://dashboard.stripe.com/webhooks
2. Click "Add endpoint"
3. Endpoint URL: `https://preempio-api.ernijs-ansons.workers.dev/api/stripe/webhook`
4. Select events:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
5. Copy the signing secret (starts with `whsec_`)

## Verification Checklist

### Frontend (.env.local)
- [ ] NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY set
- [ ] CLERK_SECRET_KEY set
- [ ] NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY set
- [ ] NEXT_PUBLIC_STRIPE_PRO_PRICE_ID set
- [ ] NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID set

### API Secrets (via wrangler)
- [ ] CLAUDE_API_KEY configured
- [ ] DEEPSEEK_API_KEY configured
- [ ] CLERK_SECRET_KEY configured
- [ ] STRIPE_SECRET_KEY configured
- [ ] STRIPE_WEBHOOK_SECRET configured
- [ ] RESEND_API_KEY configured

### Stripe Dashboard
- [ ] Professional product created ($49/month)
- [ ] Enterprise product created ($199/month)
- [ ] Webhook endpoint configured
- [ ] Test mode vs Live mode decided

## Testing Your Keys

After configuration, test each service:

### Test Clerk Auth
```bash
# Frontend should show login/signup buttons
# Try creating a test account
```

### Test Stripe
```bash
# Go to /pricing page
# Try selecting a plan (use test card: 4242 4242 4242 4242)
```

### Test AI APIs
```bash
# After deploying, test domain analysis
curl -X POST https://your-api.workers.dev/api/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{"domain": "test.com"}'
```

### Test Email
```bash
# Sign up for a new account
# Check if welcome email is received
```

## Cost Estimates

- **Clerk**: Free up to 5,000 users
- **Stripe**: 2.9% + 30¢ per transaction
- **Claude API**: ~$0.003 per domain analysis
- **DeepSeek API**: ~$0.001 per domain analysis  
- **Resend**: Free up to 3,000 emails/month
- **Total Monthly**: $15-45 (based on usage)

## Security Notes

⚠️ **Never commit API keys to git!**
- `.env.local` is gitignored
- Workers secrets are stored securely in Cloudflare
- Always use test keys for development
- Switch to production keys only when ready to launch

## Ready?

Once all boxes are checked, you're ready to run:
```bash
./launch.sh
```