# Cloudflare Domain Setup for preempio.com

## Step-by-Step Instructions

### 1. Access Cloudflare Pages Dashboard
1. Go to https://dash.cloudflare.com
2. Navigate to "Workers & Pages" in the left sidebar
3. Click on your "preempio" project

### 2. Add Custom Domain
1. Click on the "Custom domains" tab
2. Click "Set up a custom domain"
3. Enter: `preempio.com`
4. Click "Continue"

### 3. Configure DNS Records
Cloudflare will show you the required DNS records. Add these in your DNS management:

```
Type: CNAME
Name: @ (or preempio.com)
Value: preempio.pages.dev
Proxy: Yes (orange cloud)

Type: CNAME
Name: www
Value: preempio.pages.dev
Proxy: Yes (orange cloud)
```

### 4. Wait for SSL Certificate
- Cloudflare will automatically provision an SSL certificate
- This usually takes 5-15 minutes
- You'll see a green checkmark when ready

### 5. Verify Setup
Once complete, test these URLs:
- https://preempio.com
- https://www.preempio.com
- https://api.preempio.com (if API subdomain is needed)

### 6. Update Worker Route (if needed)
If you want the API at api.preempio.com:
1. Go to your worker "preempio-api"
2. Add route: `api.preempio.com/*`
3. Update the DNS:
   ```
   Type: CNAME
   Name: api
   Value: preempio-api.ernijs-ansons.workers.dev
   Proxy: Yes
   ```

## Current Status
- Frontend Environment: ✅ Already configured for preempio.com
- Worker API: ✅ Running at preempio-api.ernijs-ansons.workers.dev
- Domain DNS: ⏳ Needs configuration in Cloudflare

## After Domain Setup
The platform will be accessible at:
- Frontend: https://preempio.com
- API: https://preempio-api.ernijs-ansons.workers.dev (unchanged)