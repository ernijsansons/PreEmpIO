# 🔧 Preempio Troubleshooting Guide

## Common Issues & Solutions

### 🚨 Deployment Issues

#### "Not logged in to Cloudflare"
```bash
wrangler login
```

#### "Database already exists"
This is normal if you've run the setup before. Continue with deployment.

#### "KV namespace already exists"
Also normal. The infrastructure is already set up.

#### "Failed to deploy Workers"
1. Check your wrangler.toml has valid IDs
2. Ensure you're logged in: `wrangler whoami`
3. Check for syntax errors: `cd preempio/workers && npm run build`

#### "Failed to deploy Pages"
1. Ensure the `out/` directory exists
2. Rebuild if needed: `cd preempio && npm run build && npm run export`
3. Check if project name is taken: use a different name

---

### 💳 Stripe Issues

#### "Invalid API key"
- Make sure you're using the correct key (test vs live)
- Keys should start with `sk_test_` for test mode
- Don't include quotes around keys

#### "Webhook failing"
1. Check the signing secret is correct
2. Verify the endpoint URL matches exactly
3. Check logs: `cd preempio/workers && wrangler tail`
4. Test with Stripe CLI: `stripe listen --forward-to localhost:8787/api/stripe/webhook`

#### "Payment not processing"
- Ensure products have price IDs (not product IDs)
- Verify price IDs in .env.local match Stripe dashboard
- Check subscription creation in database

---

### 🔑 API Key Issues

#### "Claude API error"
- Verify key starts with `sk-ant-api03-`
- Check you have credits in your Anthropic account
- Ensure key has correct permissions

#### "DeepSeek API error"
- Confirm API key is active
- Check rate limits haven't been exceeded
- Verify account has credits

#### "Email not sending"
- Check Resend API key is correct
- Verify sender domain is configured in Resend
- Check spam folder for test emails

---

### 🌐 Frontend Issues

#### "Page not loading"
1. Check if static files were built: `ls preempio/out/`
2. Verify deployment URL is correct
3. Check browser console for errors
4. Try hard refresh: Ctrl+Shift+R (Cmd+Shift+R on Mac)

#### "API calls failing"
- Check NEXT_PUBLIC_API_BASE_URL in .env.local
- Ensure it points to your Workers deployment
- Verify CORS is configured correctly
- Check API health: `curl [your-api-url]/api/health`

#### "Authentication not working"
- Static export doesn't support server-side auth
- Clerk keys must be configured correctly
- Check both publishable and secret keys are set

---

### 🗄️ Database Issues

#### "No data showing"
```bash
# Check if data exists
cd preempio/workers
wrangler d1 execute preempio-db --command="SELECT COUNT(*) FROM domains"

# Re-run seed if needed
wrangler d1 execute preempio-db --file=./schema/seed.sql
```

#### "Database query failed"
- Check SQL syntax
- Verify table names (domains, users, subscriptions, etc.)
- Ensure D1 database ID is correct in wrangler.toml

---

### 🔒 Security Issues

#### "Rate limit hit too quickly"
- Default is 100 requests per 15 minutes
- Adjust in `workers/src/middleware/rateLimit.ts` if needed
- Clear KV cache if testing

#### "CORS errors"
- Check allowed origins in `workers/src/middleware/security.ts`
- Ensure frontend URL is whitelisted
- Verify API URL in frontend config

---

### 📊 Monitoring & Debugging

#### View real-time logs
```bash
cd preempio/workers
wrangler tail
```

#### Check specific errors
```bash
wrangler tail --format json | grep -i error
```

#### Database debugging
```bash
# List all tables
wrangler d1 execute preempio-db --command="SELECT name FROM sqlite_master WHERE type='table'"

# Check specific table
wrangler d1 execute preempio-db --command="SELECT * FROM users LIMIT 10"
```

#### Test API endpoints
```bash
# Health check
curl https://your-api.workers.dev/api/health

# Get domains
curl https://your-api.workers.dev/api/domains/top/overall

# Search domains
curl -X POST https://your-api.workers.dev/api/domains/search \
  -H "Content-Type: application/json" \
  -d '{"query": "tech"}'
```

---

### 🚑 Emergency Fixes

#### Rollback deployment
```bash
# List recent deployments
wrangler deployments list

# Rollback to previous version
wrangler rollback [deployment-id]
```

#### Clear cache
```bash
# Clear KV namespace
cd preempio/workers
wrangler kv:bulk delete DOMAIN_CACHE --namespace-id=[your-kv-id]
```

#### Reset database
```bash
# BE CAREFUL - This will delete all data!
cd preempio/workers
wrangler d1 execute preempio-db --file=./schema/schema.sql
wrangler d1 execute preempio-db --file=./schema/seed.sql
```

---

### 📞 Still Need Help?

1. **Check logs first**: Most issues are visible in logs
2. **Review configuration**: Double-check all keys and IDs
3. **Test incrementally**: Isolate the problem component
4. **Use monitoring tools**: `./monitor.sh` for system health

### Debug Checklist
- [ ] API health check passes
- [ ] Database has seed data
- [ ] All secrets are configured
- [ ] Frontend can reach API
- [ ] No CORS errors in browser
- [ ] Stripe webhook is active
- [ ] Email service is configured

---

## 🎯 Quick Commands Reference

```bash
# Check deployment status
wrangler deployments list

# View logs
wrangler tail

# Test API
curl https://your-api.workers.dev/api/health

# Database query
wrangler d1 execute preempio-db --command="YOUR SQL"

# Update secret
wrangler secret put SECRET_NAME

# Rebuild frontend
cd preempio && npm run build && npm run export

# Full redeploy
./launch.sh
```