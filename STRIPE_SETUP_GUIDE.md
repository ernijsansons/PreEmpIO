# Stripe Integration Setup Guide

Your project already has a complete Stripe integration! Here's how to finalize the setup:

## 🎯 Current Status

✅ **Backend Integration**: Complete Cloudflare Workers API with Stripe routes  
✅ **Frontend Integration**: Next.js components for pricing, checkout, and billing  
✅ **Database Schema**: User tables with Stripe customer fields  
✅ **Dependencies**: All required packages installed  

## 📋 Setup Steps

### 1. Create Stripe Account & Products

1. **Sign up at [stripe.com](https://stripe.com)**
2. **Create Products in Stripe Dashboard**:
   - Go to Products → Add Product
   - Create "Professional Plan" ($49/month)
   - Create "Enterprise Plan" ($199/month)
   - Note down the Price IDs (start with `price_`)

### 2. Configure Environment Variables

#### Frontend (.env.local)
```bash
# Stripe Configuration
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key_here
NEXT_PUBLIC_STRIPE_PRO_PRICE_ID=price_your_pro_plan_id_here
NEXT_PUBLIC_STRIPE_ENTERPRISE_PRICE_ID=price_your_enterprise_plan_id_here

# API Configuration
NEXT_PUBLIC_API_URL=https://api.preempio.com
NEXT_PUBLIC_APP_URL=https://preempio.com
```

#### Backend (Cloudflare Workers Secrets)
```bash
cd preempio/workers

# Set Stripe secrets
wrangler secret put STRIPE_SECRET_KEY
wrangler secret put STRIPE_WEBHOOK_SECRET
```

### 3. Set Up Stripe Webhook

1. **In Stripe Dashboard**: Go to Developers → Webhooks
2. **Add endpoint**: `https://api.preempio.com/api/stripe/webhook`
3. **Select events**:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
4. **Copy webhook secret** and set it as `STRIPE_WEBHOOK_SECRET`

### 4. Deploy Your Application

```bash
# Deploy Workers API
cd preempio/workers
wrangler deploy

# Deploy Frontend
cd preempio
npm run build
wrangler pages deploy out --project-name=preempio
```

## 🔧 Features Included

### Payment Processing
- ✅ Secure checkout with Stripe Checkout
- ✅ Subscription management
- ✅ Customer portal for billing management
- ✅ Webhook handling for payment events

### User Management
- ✅ Stripe customer creation
- ✅ Subscription status tracking
- ✅ AI credits allocation based on plan
- ✅ Payment history logging

### Frontend Components
- ✅ Pricing page with plan comparison
- ✅ Checkout flow integration
- ✅ Billing dashboard
- ✅ Customer portal access

## 🧪 Testing

### Test Mode
Use Stripe's test cards:
- **Success**: `4242 4242 4242 4242`
- **Decline**: `4000 0000 0000 0002`
- **Expiry**: Any future date
- **CVC**: Any 3 digits

### Test Webhooks
Use Stripe CLI for local testing:
```bash
stripe listen --forward-to localhost:8787/api/stripe/webhook
```

## 📊 Database Schema

The integration includes these database tables:
- `users` - User accounts with Stripe customer IDs
- `subscription_logs` - Payment and subscription events
- Proper indexes for performance

## 🚀 Production Checklist

- [ ] Set up production Stripe account
- [ ] Configure production webhook endpoint
- [ ] Update environment variables for production
- [ ] Test end-to-end payment flow
- [ ] Verify webhook event handling
- [ ] Set up monitoring and alerts

## 🔒 Security Features

- ✅ Webhook signature verification
- ✅ Rate limiting on payment endpoints
- ✅ Authentication middleware
- ✅ Secure customer data handling

## 📞 Support

If you encounter issues:
1. Check Stripe Dashboard for webhook delivery status
2. Review Cloudflare Workers logs
3. Verify environment variables are set correctly
4. Test with Stripe's test mode first

Your Stripe integration is production-ready once you complete the environment configuration!
