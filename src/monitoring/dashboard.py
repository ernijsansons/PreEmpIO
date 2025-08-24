"""Real-time monitoring dashboard"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from loguru import logger

from .metrics import MetricsCollector
from .monitor import DomainMonitor, PortfolioMonitor
from .alerts import AlertManager


class DashboardServer:
    """Real-time monitoring dashboard server"""
    
    def __init__(self,
                 metrics_collector: MetricsCollector,
                 domain_monitor: DomainMonitor,
                 portfolio_monitor: PortfolioMonitor,
                 alert_manager: AlertManager,
                 port: int = 8080):
        self.metrics = metrics_collector
        self.domain_monitor = domain_monitor
        self.portfolio_monitor = portfolio_monitor
        self.alert_manager = alert_manager
        self.port = port
        
        self.app = FastAPI(title="Domain Radar Dashboard")
        self.websocket_clients: List[WebSocket] = []
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/", response_class=HTMLResponse)
        async def dashboard():
            """Serve dashboard HTML"""
            return self._get_dashboard_html()
        
        @self.app.get("/api/metrics")
        async def get_metrics():
            """Get current metrics"""
            return self.metrics.get_metrics_summary()
        
        @self.app.get("/api/portfolio")
        async def get_portfolio():
            """Get portfolio analysis"""
            if self.portfolio_monitor.last_analysis:
                return self.portfolio_monitor.last_analysis.dict()
            return {"error": "No portfolio analysis available"}
        
        @self.app.get("/api/monitoring")
        async def get_monitoring():
            """Get monitoring targets and results"""
            return {
                "targets": [
                    {
                        "domain": target.domain,
                        "score": target.initial_score,
                        "value": target.initial_value,
                        "last_checked": target.last_checked.isoformat(),
                        "check_frequency": target.check_frequency
                    }
                    for target in self.domain_monitor.targets.values()
                ],
                "recent_results": self._get_recent_results()
            }
        
        @self.app.get("/api/alerts")
        async def get_alerts():
            """Get recent alerts"""
            alerts = self.alert_manager.get_recent_alerts(50)
            return [
                {
                    "id": alert.id,
                    "type": alert.type,
                    "priority": alert.priority,
                    "title": alert.title,
                    "message": alert.message,
                    "created_at": alert.created_at.isoformat(),
                    "sent_at": alert.sent_at.isoformat() if alert.sent_at else None,
                    "channels": alert.channels
                }
                for alert in alerts
            ]
        
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            """WebSocket for real-time updates"""
            await websocket.accept()
            self.websocket_clients.append(websocket)
            
            try:
                while True:
                    # Keep connection alive
                    await websocket.receive_text()
                    
            except WebSocketDisconnect:
                self.websocket_clients.remove(websocket)
    
    async def broadcast_update(self, update_type: str, data: Dict):
        """Broadcast update to all connected clients"""
        message = json.dumps({
            "type": update_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        })
        
        # Send to all connected clients
        disconnected = []
        for client in self.websocket_clients:
            try:
                await client.send_text(message)
            except:
                disconnected.append(client)
        
        # Remove disconnected clients
        for client in disconnected:
            self.websocket_clients.remove(client)
    
    def _get_recent_results(self) -> List[Dict]:
        """Get recent monitoring results"""
        results = []
        
        for domain, domain_results in self.domain_monitor.results_history.items():
            if domain_results:
                latest = domain_results[-1]
                results.append({
                    "domain": domain,
                    "available": latest.available,
                    "score": latest.score,
                    "value": latest.value,
                    "checked_at": latest.checked_at.isoformat(),
                    "alerts_sent": len(latest.alerts_sent)
                })
        
        return sorted(results, key=lambda x: x["checked_at"], reverse=True)[:20]
    
    def _get_dashboard_html(self) -> str:
        """Get dashboard HTML"""
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Domain Radar Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f0f0f;
            color: #e0e0e0;
            line-height: 1.6;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            box-shadow: 0 2px 20px rgba(0,0,0,0.3);
        }
        
        .header h1 {
            font-size: 2em;
            margin: 0;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
        }
        
        .card h2 {
            color: #667eea;
            font-size: 1.2em;
            margin-bottom: 15px;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid #333;
        }
        
        .metric:last-child {
            border-bottom: none;
        }
        
        .metric-label {
            color: #999;
            font-size: 0.9em;
        }
        
        .metric-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #667eea;
        }
        
        .alert {
            background: #1a1a1a;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
        }
        
        .alert.critical {
            border-color: #ff4444;
        }
        
        .alert.high {
            border-color: #ff8844;
        }
        
        .alert.medium {
            border-color: #ffaa44;
        }
        
        .alert-title {
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .alert-time {
            font-size: 0.8em;
            color: #666;
        }
        
        .status-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 8px;
        }
        
        .status-healthy {
            background: #44ff44;
        }
        
        .status-warning {
            background: #ffaa44;
        }
        
        .status-error {
            background: #ff4444;
        }
        
        .monitoring-item {
            display: flex;
            justify-content: space-between;
            padding: 10px;
            background: #222;
            margin-bottom: 5px;
            border-radius: 5px;
        }
        
        .domain-name {
            font-weight: bold;
            color: #667eea;
        }
        
        .domain-score {
            color: #44ff44;
        }
        
        .value {
            color: #ffaa44;
        }
        
        @keyframes pulse {
            0% { opacity: 0.6; }
            50% { opacity: 1; }
            100% { opacity: 0.6; }
        }
        
        .loading {
            animation: pulse 2s infinite;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="container">
            <h1>🎯 Domain Radar Dashboard</h1>
        </div>
    </div>
    
    <div class="container">
        <!-- Metrics Grid -->
        <div class="grid">
            <div class="card">
                <h2>Portfolio Metrics</h2>
                <div class="metric">
                    <span class="metric-label">Total Value</span>
                    <span class="metric-value" id="portfolio-value">$0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Domain Count</span>
                    <span class="metric-value" id="portfolio-count">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Risk Score</span>
                    <span class="metric-value" id="risk-score">0</span>
                </div>
            </div>
            
            <div class="card">
                <h2>Activity Metrics</h2>
                <div class="metric">
                    <span class="metric-label">Domains Checked</span>
                    <span class="metric-value" id="domains-checked">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Trends Analyzed</span>
                    <span class="metric-value" id="trends-analyzed">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Alerts Sent</span>
                    <span class="metric-value" id="alerts-sent">0</span>
                </div>
            </div>
            
            <div class="card">
                <h2>System Status</h2>
                <div class="metric">
                    <span class="metric-label">
                        <span class="status-indicator status-healthy"></span>
                        API Health
                    </span>
                    <span class="metric-value">OK</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Monitoring Targets</span>
                    <span class="metric-value" id="monitoring-targets">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Uptime</span>
                    <span class="metric-value" id="uptime">0h</span>
                </div>
            </div>
        </div>
        
        <!-- Monitoring and Alerts -->
        <div class="grid">
            <div class="card">
                <h2>Monitored Domains</h2>
                <div id="monitoring-list" class="loading">
                    Loading...
                </div>
            </div>
            
            <div class="card">
                <h2>Recent Alerts</h2>
                <div id="alerts-list" class="loading">
                    Loading...
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let ws = null;
        
        // Connect WebSocket
        function connectWebSocket() {
            ws = new WebSocket(`ws://${window.location.host}/ws`);
            
            ws.onopen = () => {
                console.log('WebSocket connected');
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                handleUpdate(data);
            };
            
            ws.onclose = () => {
                console.log('WebSocket disconnected');
                setTimeout(connectWebSocket, 5000);
            };
        }
        
        // Handle real-time updates
        function handleUpdate(update) {
            if (update.type === 'metrics') {
                updateMetrics(update.data);
            } else if (update.type === 'alert') {
                addAlert(update.data);
            } else if (update.type === 'monitoring') {
                updateMonitoring(update.data);
            }
        }
        
        // Update metrics display
        function updateMetrics(metrics) {
            if (metrics.portfolio) {
                document.getElementById('portfolio-value').textContent = 
                    `$${metrics.portfolio.value.toLocaleString()}`;
                document.getElementById('portfolio-count').textContent = 
                    metrics.portfolio.size;
                document.getElementById('risk-score').textContent = 
                    Math.round(metrics.portfolio.risk_score);
            }
            
            document.getElementById('domains-checked').textContent = 
                metrics.domains_checked || 0;
            document.getElementById('trends-analyzed').textContent = 
                metrics.trends_analyzed || 0;
            document.getElementById('alerts-sent').textContent = 
                metrics.alerts_sent || 0;
            document.getElementById('monitoring-targets').textContent = 
                metrics.monitoring_targets || 0;
        }
        
        // Add new alert
        function addAlert(alert) {
            const alertsDiv = document.getElementById('alerts-list');
            const alertEl = document.createElement('div');
            alertEl.className = `alert ${alert.priority}`;
            alertEl.innerHTML = `
                <div class="alert-title">${alert.title}</div>
                <div>${alert.message}</div>
                <div class="alert-time">${new Date(alert.created_at).toLocaleString()}</div>
            `;
            
            alertsDiv.insertBefore(alertEl, alertsDiv.firstChild);
            
            // Keep only last 10 alerts
            while (alertsDiv.children.length > 10) {
                alertsDiv.removeChild(alertsDiv.lastChild);
            }
        }
        
        // Update monitoring list
        function updateMonitoring(data) {
            const monitoringDiv = document.getElementById('monitoring-list');
            monitoringDiv.innerHTML = '';
            
            data.targets.forEach(target => {
                const itemEl = document.createElement('div');
                itemEl.className = 'monitoring-item';
                itemEl.innerHTML = `
                    <span class="domain-name">${target.domain}</span>
                    <span>
                        <span class="domain-score">Score: ${target.score}</span>
                        <span class="value">$${target.value.toLocaleString()}</span>
                    </span>
                `;
                monitoringDiv.appendChild(itemEl);
            });
        }
        
        // Fetch initial data
        async function fetchData() {
            try {
                // Fetch metrics
                const metricsResp = await fetch('/api/metrics');
                const metrics = await metricsResp.json();
                updateMetrics(metrics);
                
                // Fetch alerts
                const alertsResp = await fetch('/api/alerts');
                const alerts = await alertsResp.json();
                const alertsDiv = document.getElementById('alerts-list');
                alertsDiv.innerHTML = '';
                alerts.slice(0, 10).forEach(alert => addAlert(alert));
                
                // Fetch monitoring
                const monitoringResp = await fetch('/api/monitoring');
                const monitoring = await monitoringResp.json();
                updateMonitoring(monitoring);
                
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }
        
        // Update uptime
        function updateUptime() {
            const uptimeEl = document.getElementById('uptime');
            const hours = Math.floor((Date.now() - startTime) / 3600000);
            uptimeEl.textContent = `${hours}h`;
        }
        
        // Initialize
        const startTime = Date.now();
        connectWebSocket();
        fetchData();
        setInterval(fetchData, 30000); // Refresh every 30 seconds
        setInterval(updateUptime, 60000); // Update uptime every minute
    </script>
</body>
</html>
        '''
    
    async def start(self):
        """Start dashboard server"""
        import uvicorn
        
        logger.info(f"Starting dashboard server on port {self.port}")
        config = uvicorn.Config(
            app=self.app,
            host="0.0.0.0",
            port=self.port,
            log_level="info"
        )
        server = uvicorn.Server(config)
        await server.serve()