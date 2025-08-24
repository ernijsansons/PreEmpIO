"""Metrics collection and export for monitoring"""

from datetime import datetime
from typing import Dict, List, Optional
from collections import defaultdict
import time

from prometheus_client import Counter, Gauge, Histogram, Info, generate_latest
from loguru import logger


class MetricsCollector:
    """Collect and expose metrics for monitoring"""
    
    def __init__(self):
        # Counters
        self.domains_checked = Counter(
            'domain_radar_domains_checked_total',
            'Total number of domains checked',
            ['checker_type']
        )
        
        self.trends_analyzed = Counter(
            'domain_radar_trends_analyzed_total',
            'Total number of trends analyzed',
            ['source']
        )
        
        self.names_generated = Counter(
            'domain_radar_names_generated_total',
            'Total number of names generated',
            ['strategy']
        )
        
        self.alerts_sent = Counter(
            'domain_radar_alerts_sent_total',
            'Total number of alerts sent',
            ['alert_type', 'priority', 'channel']
        )
        
        self.api_calls = Counter(
            'domain_radar_api_calls_total',
            'Total number of API calls made',
            ['api_name', 'endpoint']
        )
        
        self.errors = Counter(
            'domain_radar_errors_total',
            'Total number of errors',
            ['component', 'error_type']
        )
        
        # Gauges
        self.portfolio_value = Gauge(
            'domain_radar_portfolio_value_dollars',
            'Current portfolio value in dollars'
        )
        
        self.portfolio_size = Gauge(
            'domain_radar_portfolio_size',
            'Number of domains in portfolio'
        )
        
        self.portfolio_risk_score = Gauge(
            'domain_radar_portfolio_risk_score',
            'Current portfolio risk score (0-100)'
        )
        
        self.monitoring_targets = Gauge(
            'domain_radar_monitoring_targets',
            'Number of domains being monitored'
        )
        
        self.trend_momentum = Gauge(
            'domain_radar_trend_momentum',
            'Current momentum for trends',
            ['trend_name']
        )
        
        # Histograms
        self.domain_check_duration = Histogram(
            'domain_radar_domain_check_duration_seconds',
            'Time taken to check domain availability',
            ['checker_type']
        )
        
        self.scoring_duration = Histogram(
            'domain_radar_scoring_duration_seconds',
            'Time taken to score a domain'
        )
        
        self.generation_duration = Histogram(
            'domain_radar_generation_duration_seconds',
            'Time taken to generate names'
        )
        
        self.api_response_time = Histogram(
            'domain_radar_api_response_time_seconds',
            'API response time',
            ['api_name', 'endpoint']
        )
        
        # Info
        self.system_info = Info(
            'domain_radar_system',
            'System information'
        )
        self.system_info.info({
            'version': '1.0.0',
            'start_time': datetime.now().isoformat()
        })
        
        # Custom metrics storage
        self.custom_metrics: Dict[str, Dict[str, float]] = defaultdict(dict)
    
    def track_domain_check(self, checker_type: str, duration: float):
        """Track domain check metrics"""
        self.domains_checked.labels(checker_type=checker_type).inc()
        self.domain_check_duration.labels(checker_type=checker_type).observe(duration)
    
    def track_trend_analysis(self, source: str):
        """Track trend analysis"""
        self.trends_analyzed.labels(source=source).inc()
    
    def track_name_generation(self, strategy: str, count: int, duration: float):
        """Track name generation"""
        self.names_generated.labels(strategy=strategy).inc(count)
        self.generation_duration.observe(duration)
    
    def track_alert(self, alert_type: str, priority: str, channels: List[str]):
        """Track alert metrics"""
        for channel in channels:
            self.alerts_sent.labels(
                alert_type=alert_type,
                priority=priority,
                channel=channel
            ).inc()
    
    def track_api_call(self, api_name: str, endpoint: str, duration: float):
        """Track API call metrics"""
        self.api_calls.labels(api_name=api_name, endpoint=endpoint).inc()
        self.api_response_time.labels(api_name=api_name, endpoint=endpoint).observe(duration)
    
    def track_error(self, component: str, error_type: str):
        """Track errors"""
        self.errors.labels(component=component, error_type=error_type).inc()
    
    def update_portfolio_metrics(self, 
                               value: float,
                               size: int,
                               risk_score: float):
        """Update portfolio metrics"""
        self.portfolio_value.set(value)
        self.portfolio_size.set(size)
        self.portfolio_risk_score.set(risk_score)
    
    def update_monitoring_targets(self, count: int):
        """Update monitoring targets count"""
        self.monitoring_targets.set(count)
    
    def update_trend_momentum(self, trend_name: str, momentum: float):
        """Update trend momentum"""
        self.trend_momentum.labels(trend_name=trend_name).set(momentum)
    
    def track_custom_metric(self, metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Track custom metric"""
        key = f"{metric_name}"
        if labels:
            key += f"_{','.join([f'{k}={v}' for k, v in labels.items()])}"
        
        self.custom_metrics[metric_name][key] = value
    
    def get_metrics_summary(self) -> Dict[str, any]:
        """Get summary of all metrics"""
        return {
            "domains_checked": self._get_counter_value(self.domains_checked),
            "trends_analyzed": self._get_counter_value(self.trends_analyzed),
            "names_generated": self._get_counter_value(self.names_generated),
            "alerts_sent": self._get_counter_value(self.alerts_sent),
            "api_calls": self._get_counter_value(self.api_calls),
            "errors": self._get_counter_value(self.errors),
            "portfolio": {
                "value": self._get_gauge_value(self.portfolio_value),
                "size": self._get_gauge_value(self.portfolio_size),
                "risk_score": self._get_gauge_value(self.portfolio_risk_score)
            },
            "monitoring_targets": self._get_gauge_value(self.monitoring_targets),
            "custom_metrics": dict(self.custom_metrics)
        }
    
    def _get_counter_value(self, counter) -> float:
        """Get current counter value"""
        # This is a simplified version - in production would query Prometheus
        return 0
    
    def _get_gauge_value(self, gauge) -> float:
        """Get current gauge value"""
        # This is a simplified version - in production would query Prometheus
        return 0


class PrometheusExporter:
    """Export metrics in Prometheus format"""
    
    def __init__(self, metrics_collector: MetricsCollector, port: int = 8000):
        self.metrics_collector = metrics_collector
        self.port = port
    
    def get_metrics(self) -> bytes:
        """Get metrics in Prometheus format"""
        return generate_latest()
    
    async def start_server(self):
        """Start Prometheus metrics server"""
        from aiohttp import web
        
        async def metrics_handler(request):
            metrics = self.get_metrics()
            return web.Response(body=metrics, content_type='text/plain')
        
        app = web.Application()
        app.router.add_get('/metrics', metrics_handler)
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, 'localhost', self.port)
        await site.start()
        
        logger.info(f"Prometheus metrics server started on port {self.port}")


class PerformanceTracker:
    """Track performance metrics"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.timers: Dict[str, float] = {}
    
    def start_timer(self, operation: str):
        """Start timing an operation"""
        self.timers[operation] = time.time()
    
    def end_timer(self, operation: str) -> float:
        """End timing and return duration"""
        if operation not in self.timers:
            return 0
        
        duration = time.time() - self.timers[operation]
        del self.timers[operation]
        return duration
    
    async def track_async_operation(self, operation: str, func, *args, **kwargs):
        """Track an async operation"""
        start = time.time()
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start
            
            # Track based on operation type
            if "domain_check" in operation:
                self.metrics.track_domain_check(
                    operation.split("_")[-1],
                    duration
                )
            elif "scoring" in operation:
                self.metrics.scoring_duration.observe(duration)
            elif "generation" in operation:
                self.metrics.generation_duration.observe(duration)
            
            return result
            
        except Exception as e:
            self.metrics.track_error(operation, type(e).__name__)
            raise


class HealthChecker:
    """System health checking"""
    
    def __init__(self):
        self.checks: Dict[str, Dict[str, any]] = {}
        self.last_check = datetime.now()
    
    def add_check(self, name: str, check_func):
        """Add health check"""
        self.checks[name] = {
            "func": check_func,
            "status": "unknown",
            "last_success": None,
            "error": None
        }
    
    async def run_checks(self) -> Dict[str, any]:
        """Run all health checks"""
        results = {}
        overall_status = "healthy"
        
        for name, check_info in self.checks.items():
            try:
                result = await check_info["func"]()
                self.checks[name]["status"] = "healthy" if result else "unhealthy"
                self.checks[name]["last_success"] = datetime.now()
                self.checks[name]["error"] = None
                
                results[name] = {
                    "status": self.checks[name]["status"],
                    "last_success": self.checks[name]["last_success"].isoformat()
                }
                
                if self.checks[name]["status"] != "healthy":
                    overall_status = "degraded"
                    
            except Exception as e:
                self.checks[name]["status"] = "error"
                self.checks[name]["error"] = str(e)
                overall_status = "unhealthy"
                
                results[name] = {
                    "status": "error",
                    "error": str(e)
                }
        
        self.last_check = datetime.now()
        
        return {
            "status": overall_status,
            "checks": results,
            "last_check": self.last_check.isoformat()
        }
    
    def get_status(self) -> Dict[str, any]:
        """Get current health status"""
        return {
            "checks": {
                name: {
                    "status": info["status"],
                    "last_success": info["last_success"].isoformat() if info["last_success"] else None,
                    "error": info["error"]
                }
                for name, info in self.checks.items()
            },
            "last_check": self.last_check.isoformat()
        }