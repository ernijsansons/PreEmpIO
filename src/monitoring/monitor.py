"""Domain and portfolio monitoring system"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from pathlib import Path
import json

from loguru import logger
from pydantic import BaseModel

from ..availability.engine import AvailabilityEngine
from ..scoring.engine import ScoringEngine
from ..trends.engine import TrendEngine
from .alerts import AlertManager, AlertTemplates, AlertPriority, AlertType


class MonitoringTarget(BaseModel):
    """Target for monitoring"""
    domain: str
    initial_score: float
    initial_value: float
    last_checked: datetime
    check_frequency: int = 3600  # seconds
    alert_on_availability: bool = True
    alert_on_price_drop: bool = True
    price_threshold: Optional[float] = None
    metadata: Dict[str, Any] = {}


class MonitoringResult(BaseModel):
    """Result of monitoring check"""
    domain: str
    available: bool
    score: float
    value: float
    changes: Dict[str, Any]
    checked_at: datetime
    alerts_sent: List[str] = []


class DomainMonitor:
    """Monitor individual domains for changes"""
    
    def __init__(self,
                 availability_checker: AvailabilityEngine,
                 scoring_engine: ScoringEngine,
                 alert_manager: AlertManager,
                 storage_path: Optional[Path] = None):
        self.availability_checker = availability_checker
        self.scoring_engine = scoring_engine
        self.alert_manager = alert_manager
        self.storage_path = storage_path or Path("data/monitoring")
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.targets: Dict[str, MonitoringTarget] = {}
        self.results_history: Dict[str, List[MonitoringResult]] = {}
        self.running = False
        
        # Load existing targets
        self._load_targets()
    
    def add_target(self, 
                   domain: str,
                   score: float,
                   value: float,
                   check_frequency: int = 3600,
                   alert_on_availability: bool = True,
                   alert_on_price_drop: bool = True,
                   price_threshold: Optional[float] = None) -> MonitoringTarget:
        """Add domain to monitoring"""
        target = MonitoringTarget(
            domain=domain,
            initial_score=score,
            initial_value=value,
            last_checked=datetime.now(),
            check_frequency=check_frequency,
            alert_on_availability=alert_on_availability,
            alert_on_price_drop=alert_on_price_drop,
            price_threshold=price_threshold
        )
        
        self.targets[domain] = target
        self._save_targets()
        
        logger.info(f"Added monitoring target: {domain}")
        return target
    
    def remove_target(self, domain: str):
        """Remove domain from monitoring"""
        if domain in self.targets:
            del self.targets[domain]
            self._save_targets()
            logger.info(f"Removed monitoring target: {domain}")
    
    async def check_domain(self, target: MonitoringTarget) -> MonitoringResult:
        """Check a single domain"""
        try:
            # Check availability
            availability = await self.availability_checker.check_availability(
                target.domain.split('.')[0],
                [f".{target.domain.split('.')[-1]}"]
            )
            
            # Get current score
            domain_score = self.scoring_engine.score_domain(
                target.domain,
                availability=availability
            )
            
            # Determine changes
            changes = {
                "score_change": domain_score.overall_score - target.initial_score,
                "value_change": domain_score.predicted_value - target.initial_value,
                "availability_changed": False,
                "newly_available": False
            }
            
            # Check if domain became available
            tld = f".{target.domain.split('.')[-1]}"
            is_available = (
                tld in availability.domains and 
                availability.domains[tld].available
            )
            
            if is_available and not target.metadata.get("was_available", False):
                changes["availability_changed"] = True
                changes["newly_available"] = True
            
            # Create result
            result = MonitoringResult(
                domain=target.domain,
                available=is_available,
                score=domain_score.overall_score,
                value=domain_score.predicted_value,
                changes=changes,
                checked_at=datetime.now()
            )
            
            # Send alerts if needed
            await self._send_alerts(target, result, domain_score, availability)
            
            # Update target metadata
            target.metadata["was_available"] = is_available
            target.last_checked = datetime.now()
            
            # Store result
            if target.domain not in self.results_history:
                self.results_history[target.domain] = []
            self.results_history[target.domain].append(result)
            
            # Trim history to last 100 results per domain
            if len(self.results_history[target.domain]) > 100:
                self.results_history[target.domain] = self.results_history[target.domain][-100:]
            
            return result
            
        except Exception as e:
            logger.error(f"Error checking domain {target.domain}: {e}")
            return MonitoringResult(
                domain=target.domain,
                available=False,
                score=0,
                value=0,
                changes={},
                checked_at=datetime.now()
            )
    
    async def _send_alerts(self, 
                          target: MonitoringTarget,
                          result: MonitoringResult,
                          score,
                          availability):
        """Send alerts based on monitoring results"""
        alerts_sent = []
        
        # Domain became available
        if (result.changes.get("newly_available") and 
            target.alert_on_availability):
            
            alert = await self.alert_manager.send_alert(
                alert_type=AlertType.DOMAIN_AVAILABLE,
                priority=AlertPriority.HIGH if score.overall_score >= 80 else AlertPriority.MEDIUM,
                title=f"🎯 Domain Available: {target.domain}",
                message=f"The monitored domain {target.domain} is now available for registration!",
                data={
                    "domain": target.domain,
                    "score": score.overall_score,
                    "value": score.predicted_value,
                    "grade": score.investment_grade,
                    "availability_score": availability.overall_availability
                }
            )
            alerts_sent.append(alert.id)
        
        # Price dropped significantly
        if (target.alert_on_price_drop and 
            target.price_threshold and
            result.value < target.price_threshold):
            
            alert = await self.alert_manager.send_alert(
                alert_type=AlertType.PRICE_DROP,
                priority=AlertPriority.MEDIUM,
                title=f"💰 Price Drop: {target.domain}",
                message=f"Domain value dropped below threshold: ${result.value:,.0f} < ${target.price_threshold:,.0f}",
                data={
                    "domain": target.domain,
                    "current_value": result.value,
                    "threshold": target.price_threshold,
                    "drop_percentage": ((target.initial_value - result.value) / target.initial_value * 100)
                }
            )
            alerts_sent.append(alert.id)
        
        # Score increased significantly (>10 points)
        if result.changes.get("score_change", 0) > 10:
            alert = await self.alert_manager.send_alert(
                alert_type=AlertType.HIGH_VALUE_OPPORTUNITY,
                priority=AlertPriority.MEDIUM,
                title=f"📈 Score Increase: {target.domain}",
                message=f"Domain score increased by {result.changes['score_change']:.1f} points",
                data={
                    "domain": target.domain,
                    "old_score": target.initial_score,
                    "new_score": result.score,
                    "score_increase": result.changes["score_change"]
                }
            )
            alerts_sent.append(alert.id)
        
        result.alerts_sent = alerts_sent
    
    async def start_monitoring(self):
        """Start continuous monitoring"""
        self.running = True
        logger.info("Starting domain monitoring...")
        
        while self.running:
            try:
                # Check domains that need checking
                now = datetime.now()
                tasks = []
                
                for domain, target in self.targets.items():
                    time_since_check = (now - target.last_checked).total_seconds()
                    
                    if time_since_check >= target.check_frequency:
                        tasks.append(self.check_domain(target))
                
                # Run checks concurrently
                if tasks:
                    results = await asyncio.gather(*tasks, return_exceptions=True)
                    
                    # Save updated targets
                    self._save_targets()
                    
                    # Log summary
                    successful = sum(1 for r in results if isinstance(r, MonitoringResult))
                    logger.info(f"Completed {successful}/{len(tasks)} monitoring checks")
                
                # Sleep for 60 seconds before next cycle
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(60)
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False
        logger.info("Stopping domain monitoring...")
    
    def _save_targets(self):
        """Save targets to disk"""
        try:
            data = {
                domain: target.dict()
                for domain, target in self.targets.items()
            }
            
            # Convert datetime objects
            for domain_data in data.values():
                domain_data["last_checked"] = domain_data["last_checked"].isoformat()
            
            with open(self.storage_path / "targets.json", "w") as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving targets: {e}")
    
    def _load_targets(self):
        """Load targets from disk"""
        try:
            targets_file = self.storage_path / "targets.json"
            if targets_file.exists():
                with open(targets_file, "r") as f:
                    data = json.load(f)
                
                for domain, target_data in data.items():
                    # Convert datetime strings
                    target_data["last_checked"] = datetime.fromisoformat(target_data["last_checked"])
                    
                    self.targets[domain] = MonitoringTarget(**target_data)
                
                logger.info(f"Loaded {len(self.targets)} monitoring targets")
                
        except Exception as e:
            logger.error(f"Error loading targets: {e}")


class PortfolioMonitor:
    """Monitor portfolio health and opportunities"""
    
    def __init__(self,
                 scoring_engine: ScoringEngine,
                 trend_engine: TrendEngine,
                 alert_manager: AlertManager):
        self.scoring_engine = scoring_engine
        self.trend_engine = trend_engine
        self.alert_manager = alert_manager
        
        self.portfolio_domains: List[str] = []
        self.last_analysis = None
        self.running = False
    
    def set_portfolio(self, domains: List[str]):
        """Set portfolio domains to monitor"""
        self.portfolio_domains = domains
        logger.info(f"Set portfolio with {len(domains)} domains")
    
    async def analyze_portfolio(self):
        """Analyze portfolio health"""
        if not self.portfolio_domains:
            return None
        
        try:
            # Score all domains
            domain_scores = self.scoring_engine.score_batch(self.portfolio_domains)
            
            # Analyze portfolio
            portfolio_analysis = self.scoring_engine.analyze_portfolio(domain_scores)
            
            # Check for alerts
            await self._check_portfolio_alerts(portfolio_analysis, domain_scores)
            
            self.last_analysis = portfolio_analysis
            return portfolio_analysis
            
        except Exception as e:
            logger.error(f"Error analyzing portfolio: {e}")
            return None
    
    async def _check_portfolio_alerts(self, analysis, domain_scores):
        """Check for portfolio-level alerts"""
        # High risk alert
        if analysis.risk_score > 70:
            issues = []
            if analysis.average_score < 50:
                issues.append("Low average domain quality")
            if analysis.diversification_score < 0.3:
                issues.append("Poor diversification")
            
            await self.alert_manager.send_alert(
                alert_type=AlertType.PORTFOLIO_RISK,
                priority=AlertPriority.HIGH,
                title="⚠️ High Portfolio Risk",
                message=f"Portfolio risk score: {analysis.risk_score:.0f}/100",
                data={
                    "risk_score": analysis.risk_score,
                    "issues": issues,
                    "total_domains": analysis.total_domains,
                    "total_value": analysis.total_value
                }
            )
        
        # Low quality domains alert
        low_quality = [d for d in domain_scores if d.overall_score < 40]
        if len(low_quality) > analysis.total_domains * 0.3:  # >30% low quality
            await self.alert_manager.send_alert(
                alert_type=AlertType.PORTFOLIO_RISK,
                priority=AlertPriority.MEDIUM,
                title="📉 Too Many Low-Quality Domains",
                message=f"{len(low_quality)} domains scoring below 40",
                data={
                    "low_quality_count": len(low_quality),
                    "percentage": len(low_quality) / analysis.total_domains * 100,
                    "domains": [d.domain for d in low_quality[:10]]
                }
            )
    
    async def monitor_trends(self):
        """Monitor trends for opportunities"""
        try:
            # Analyze current trends
            trends = await self.trend_engine.analyze_trends(
                lookback_days=7,
                prediction_days=30
            )
            
            # Check for emerging trends
            for trend_name, prediction in trends.items():
                if (prediction.growth_potential > 0.5 and 
                    prediction.current_momentum < 0.4):
                    
                    # Generate related domains
                    from ..generation.engine import NameGenerator
                    generator = NameGenerator()
                    
                    generated = generator.generate_names(
                        source_terms=[trend_name],
                        target_count=100
                    )
                    
                    # Check availability of top candidates
                    top_domains = [g.domain for g in generated[:20]]
                    available_domains = []
                    
                    for domain in top_domains:
                        try:
                            base = domain.split('.')[0]
                            tld = f".{domain.split('.')[-1]}"
                            
                            availability = await self.availability_checker.check_availability(
                                base, [tld]
                            )
                            
                            if tld in availability.domains and availability.domains[tld].available:
                                available_domains.append(domain)
                                
                        except:
                            pass
                    
                    # Send alert if good domains available
                    if len(available_domains) >= 5:
                        await self.alert_manager.send_alert(
                            alert_type=AlertType.TREND_EMERGING,
                            priority=AlertPriority.HIGH,
                            title=f"🚀 Emerging Trend: {trend_name}",
                            message=f"High-growth trend with {len(available_domains)} domains available",
                            data={
                                "trend": trend_name,
                                "growth_potential": prediction.growth_potential,
                                "current_momentum": prediction.current_momentum,
                                "available_domains": available_domains[:10],
                                "total_available": len(available_domains)
                            }
                        )
                        
        except Exception as e:
            logger.error(f"Error monitoring trends: {e}")
    
    async def start_monitoring(self, check_interval: int = 3600):
        """Start continuous portfolio monitoring"""
        self.running = True
        logger.info("Starting portfolio monitoring...")
        
        while self.running:
            try:
                # Analyze portfolio
                await self.analyze_portfolio()
                
                # Monitor trends
                await self.monitor_trends()
                
                # Wait for next check
                await asyncio.sleep(check_interval)
                
            except Exception as e:
                logger.error(f"Error in portfolio monitoring: {e}")
                await asyncio.sleep(check_interval)
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False
        logger.info("Stopping portfolio monitoring...")


class MarketWatcher:
    """Watch market for opportunities"""
    
    def __init__(self,
                 trend_engine: TrendEngine,
                 scoring_engine: ScoringEngine,
                 alert_manager: AlertManager):
        self.trend_engine = trend_engine
        self.scoring_engine = scoring_engine
        self.alert_manager = alert_manager
        
        self.watched_keywords: Set[str] = set()
        self.running = False
    
    def add_keyword(self, keyword: str):
        """Add keyword to watch"""
        self.watched_keywords.add(keyword.lower())
        logger.info(f"Added market watch keyword: {keyword}")
    
    def remove_keyword(self, keyword: str):
        """Remove keyword from watch"""
        self.watched_keywords.discard(keyword.lower())
        logger.info(f"Removed market watch keyword: {keyword}")
    
    async def scan_market(self):
        """Scan market for opportunities"""
        try:
            # Get current trends
            trends = await self.trend_engine.analyze_trends()
            
            # Check watched keywords
            for keyword in self.watched_keywords:
                matching_trends = [
                    (name, pred) for name, pred in trends.items()
                    if keyword in name.lower()
                ]
                
                for trend_name, prediction in matching_trends:
                    if prediction.investment_score > 70:
                        await self.alert_manager.send_alert(
                            alert_type=AlertType.MARKET_SHIFT,
                            priority=AlertPriority.MEDIUM,
                            title=f"📊 Market Movement: {keyword}",
                            message=f"Keyword '{keyword}' showing strong market signals",
                            data={
                                "keyword": keyword,
                                "trend": trend_name,
                                "investment_score": prediction.investment_score,
                                "current_momentum": prediction.current_momentum,
                                "predicted_momentum": prediction.predicted_momentum
                            }
                        )
                        
        except Exception as e:
            logger.error(f"Error scanning market: {e}")