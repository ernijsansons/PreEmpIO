# 📊 Preempio Monitoring & Alerts Setup

## 🎯 Overview

Your platform now has comprehensive monitoring capabilities:

### ✅ What's Configured
1. **Real-time monitoring dashboard** (`./monitor.sh`)
2. **Automated health checks** (`./monitoring/health-check.sh`)
3. **Prometheus/Grafana config** (`./monitoring/prometheus.yml`)
4. **Alert rules** (`./monitoring/alerts.yml`)

---

## 🚀 Quick Start

### 1. Interactive Monitoring Dashboard
```bash
./monitor.sh
```
**Features:**
- Live API logs
- Database statistics
- Health checks
- Error monitoring
- Stripe webhook testing
- Continuous monitoring

### 2. Automated Health Checks
```bash
./monitoring/health-check.sh
```
**Checks:**
- API endpoint response
- Frontend availability
- Database connectivity
- Response time performance

---

## 🔔 Setting Up Alerts

### Option 1: Cloudflare Notifications (Recommended)

1. **Go to Cloudflare Dashboard**
   - Navigate to Workers & Pages → preempio-api
   - Click "Settings" → "Triggers"
   - Set up email alerts for:
     - Error rate > 5%
     - Response time > 2s
     - 4xx/5xx errors

2. **Configure Email Notifications**
   ```bash
   # In Cloudflare dashboard
   Account → Notifications → Add
   Select: Worker error rate
   Threshold: 5% over 5 minutes
   ```

### Option 2: Email Alerts (Manual Setup)

Edit `./monitoring/health-check.sh`:
```bash
# Update line 8:
ALERT_EMAIL="your-email@example.com"

# Uncomment line 18:
echo "$message" | mail -s "Preempio Alert" $ALERT_EMAIL
```

### Option 3: Slack Integration

```bash
# Add to health-check.sh line 17:
curl -X POST YOUR_SLACK_WEBHOOK \
  -H 'Content-type: application/json' \
  -d "{\"text\":\"🚨 Preempio Alert: $message\"}"
```

---

## ⏰ Automated Monitoring (Cron Jobs)

### Set up automated checks every 5 minutes:

```bash
# Add to crontab (run: crontab -e)
*/5 * * * * /path/to/FutureName/monitoring/health-check.sh >> /var/log/preempio.log 2>&1

# Daily system report
0 9 * * * /path/to/FutureName/monitor.sh 6 >> /var/log/preempio-daily.log 2>&1
```

---

## 📈 Key Metrics to Monitor

### 🔍 Critical Alerts
- **API downtime** (response != 200)
- **Database connectivity** (domain count = 0)
- **High error rate** (>5% 4xx/5xx responses)
- **Slow response time** (>2 seconds)

### 📊 Business Metrics
- **New user registrations**
- **Subscription conversions**
- **Domain search volume**
- **API usage patterns**

### 💰 Cost Monitoring
- **Cloudflare Workers requests**
- **D1 database operations**
- **AI API usage** (Claude + DeepSeek)
- **Stripe transaction fees**

---

## 🛠️ Monitoring Commands

### Real-time Logs
```bash
# API logs
cd preempio/workers && npx wrangler tail

# Filter for errors only
cd preempio/workers && npx wrangler tail --format json | grep -i error
```

### Database Queries
```bash
cd preempio/workers

# User count
npx wrangler d1 execute preempio-db --command="SELECT COUNT(*) FROM users"

# Active subscriptions
npx wrangler d1 execute preempio-db --command="SELECT COUNT(*) FROM subscriptions WHERE status='active'"

# Recent activity
npx wrangler d1 execute preempio-db --command="SELECT * FROM users ORDER BY created_at DESC LIMIT 10"
```

### Performance Testing
```bash
# API response time
curl -w "@curl-format.txt" -s -o /dev/null https://preempio-api.ernijs-ansons.workers.dev/api/health

# Load testing (install ab)
ab -n 100 -c 10 https://preempio-api.ernijs-ansons.workers.dev/api/health
```

---

## 🚨 Troubleshooting Common Issues

### API Returning Errors
```bash
# Check recent logs
cd preempio/workers && npx wrangler tail

# Test with curl
curl -v https://preempio-api.ernijs-ansons.workers.dev/api/health
```

### Database Issues
```bash
# Check connection
cd preempio/workers && npx wrangler d1 list

# Test query
npx wrangler d1 execute preempio-db --command="SELECT 1"
```

### High Response Times
```bash
# Check AI API latency
curl -w "%{time_total}" -s -o /dev/null https://api.anthropic.com/v1/health

# Monitor continuous performance
./monitoring/health-check.sh
```

---

## 📋 Monitoring Checklist

### Daily Checks
- [ ] Review error logs
- [ ] Check subscription conversions
- [ ] Monitor API usage costs
- [ ] Verify backup status

### Weekly Reviews
- [ ] Analyze user growth trends
- [ ] Review performance metrics
- [ ] Check security alerts
- [ ] Update monitoring thresholds

### Monthly Tasks
- [ ] Cost optimization review
- [ ] Security audit
- [ ] Performance optimization
- [ ] Monitoring tool updates

---

## 🎯 Recommended Alert Thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| API Response Time | >1s | >3s |
| Error Rate | >2% | >10% |
| Database Queries | >100ms | >500ms |
| Memory Usage | >70% | >90% |
| CPU Usage | >60% | >85% |

---

## 🔧 Advanced Monitoring

### Grafana Dashboard (Optional)
```bash
# Start Grafana locally
docker run -d -p 3000:3000 grafana/grafana

# Import Cloudflare Workers dashboard
# Dashboard ID: 11819
```

### Custom Metrics
```javascript
// Add to your Workers code
console.log(JSON.stringify({
  timestamp: Date.now(),
  metric: 'domain_search',
  value: 1,
  user_id: userId
}));
```

---

## ✅ You're All Set!

Your monitoring infrastructure is now production-ready with:

- **Real-time monitoring** ✅
- **Automated health checks** ✅  
- **Alert configurations** ✅
- **Performance tracking** ✅
- **Error monitoring** ✅

**Next:** Configure your preferred alerting method and set up cron jobs for automated monitoring.

For questions or issues, check the logs first:
```bash
tail -f /tmp/preempio-health.log
./monitor.sh
```