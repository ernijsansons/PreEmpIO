"""Alert management and notification system"""

import asyncio
import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum

import aiohttp
from loguru import logger
from pydantic import BaseModel

from ..config import settings


class AlertPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AlertType(str, Enum):
    DOMAIN_AVAILABLE = "domain_available"
    HIGH_VALUE_OPPORTUNITY = "high_value_opportunity"
    PRICE_DROP = "price_drop"
    TREND_EMERGING = "trend_emerging"
    PORTFOLIO_RISK = "portfolio_risk"
    TRADEMARK_CONFLICT = "trademark_conflict"
    MARKET_SHIFT = "market_shift"
    SYSTEM_ERROR = "system_error"


class Alert(BaseModel):
    id: str
    type: AlertType
    priority: AlertPriority
    title: str
    message: str
    data: Dict[str, Any]
    created_at: datetime
    sent_at: Optional[datetime] = None
    channels: List[str] = []


class AlertChannel(ABC):
    """Base class for alert channels"""
    
    @abstractmethod
    async def send(self, alert: Alert) -> bool:
        """Send alert through this channel"""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Get channel name"""
        pass


class SlackChannel(AlertChannel):
    """Slack notification channel"""
    
    def __init__(self, webhook_url: str, channel: Optional[str] = None):
        self.webhook_url = webhook_url
        self.channel = channel
    
    async def send(self, alert: Alert) -> bool:
        """Send alert to Slack"""
        try:
            # Format message based on priority
            color = {
                AlertPriority.CRITICAL: "#FF0000",
                AlertPriority.HIGH: "#FF8C00",
                AlertPriority.MEDIUM: "#FFD700",
                AlertPriority.LOW: "#90EE90"
            }.get(alert.priority, "#808080")
            
            # Build attachment
            attachment = {
                "fallback": f"{alert.priority.upper()}: {alert.title}",
                "color": color,
                "title": alert.title,
                "text": alert.message,
                "fields": [
                    {
                        "title": key.replace("_", " ").title(),
                        "value": str(value),
                        "short": True
                    }
                    for key, value in alert.data.items()
                    if key not in ["domains", "trends", "raw_data"]
                ],
                "footer": "Domain Radar Alert System",
                "ts": int(alert.created_at.timestamp())
            }
            
            # Add special formatting for domains
            if "domains" in alert.data:
                domains = alert.data["domains"][:5]  # Top 5
                attachment["fields"].append({
                    "title": "Top Domains",
                    "value": "\n".join([f"• {d}" for d in domains]),
                    "short": False
                })
            
            payload = {
                "attachments": [attachment]
            }
            
            if self.channel:
                payload["channel"] = self.channel
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent Slack alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send Slack alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Slack alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "slack"


class TelegramChannel(AlertChannel):
    """Telegram notification channel"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def send(self, alert: Alert) -> bool:
        """Send alert to Telegram"""
        try:
            # Format message with markdown
            priority_emoji = {
                AlertPriority.CRITICAL: "🚨",
                AlertPriority.HIGH: "⚠️",
                AlertPriority.MEDIUM: "📊",
                AlertPriority.LOW: "ℹ️"
            }.get(alert.priority, "📌")
            
            message = f"{priority_emoji} *{alert.title}*\n\n"
            message += f"{alert.message}\n\n"
            
            # Add key data points
            for key, value in alert.data.items():
                if key not in ["domains", "trends", "raw_data"]:
                    formatted_key = key.replace("_", " ").title()
                    message += f"• *{formatted_key}:* {value}\n"
            
            # Add domains if present
            if "domains" in alert.data:
                domains = alert.data["domains"][:5]
                message += "\n*Top Domains:*\n"
                for domain in domains:
                    message += f"  ◦ {domain}\n"
            
            # Send message
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.api_url}/sendMessage"
                async with session.post(url, json=payload) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent Telegram alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send Telegram alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Telegram alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "telegram"


class EmailChannel(AlertChannel):
    """Email notification channel using SendGrid"""
    
    def __init__(self, api_key: str, from_email: str, to_emails: List[str]):
        self.api_key = api_key
        self.from_email = from_email
        self.to_emails = to_emails
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via email"""
        try:
            # Create HTML email
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #333;">{alert.title}</h2>
                <p style="font-size: 16px; color: #666;">{alert.message}</p>
                
                <h3 style="color: #333; margin-top: 20px;">Details:</h3>
                <table style="border-collapse: collapse; width: 100%;">
            """
            
            for key, value in alert.data.items():
                if key not in ["domains", "trends", "raw_data"]:
                    formatted_key = key.replace("_", " ").title()
                    html_content += f"""
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>{formatted_key}:</strong></td>
                        <td style="padding: 8px; border-bottom: 1px solid #ddd;">{value}</td>
                    </tr>
                    """
            
            html_content += "</table>"
            
            # Add domains section
            if "domains" in alert.data:
                domains = alert.data["domains"][:10]
                html_content += """
                <h3 style="color: #333; margin-top: 20px;">Top Domains:</h3>
                <ul style="color: #666;">
                """
                for domain in domains:
                    html_content += f"<li>{domain}</li>"
                html_content += "</ul>"
            
            html_content += """
                <hr style="margin-top: 30px; border: 1px solid #eee;">
                <p style="font-size: 12px; color: #999;">
                    Sent by Domain Radar Alert System at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </body>
            </html>
            """
            
            # Send via SendGrid API
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "personalizations": [
                    {
                        "to": [{"email": email} for email in self.to_emails]
                    }
                ],
                "from": {"email": self.from_email},
                "subject": f"[{alert.priority.upper()}] {alert.title}",
                "content": [
                    {
                        "type": "text/html",
                        "value": html_content
                    }
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                url = "https://api.sendgrid.com/v3/mail/send"
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status in [200, 202]:
                        logger.info(f"Sent email alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send email alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "email"


class SMSChannel(AlertChannel):
    """SMS notification channel using Twilio"""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str, to_numbers: List[str]):
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.from_number = from_number
        self.to_numbers = to_numbers
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via SMS"""
        try:
            # Format SMS (limited to 160 chars)
            priority_emoji = {
                AlertPriority.CRITICAL: "🚨",
                AlertPriority.HIGH: "⚠️",
                AlertPriority.MEDIUM: "📊",
                AlertPriority.LOW: "ℹ️"
            }.get(alert.priority, "📌")
            
            message = f"{priority_emoji} {alert.title}\n{alert.message[:100]}"
            
            # Add most important data point
            if "value" in alert.data:
                message += f"\nValue: ${alert.data['value']:,.0f}"
            elif "domains" in alert.data and alert.data["domains"]:
                message += f"\nDomain: {alert.data['domains'][0]}"
            
            # Send to each number
            success_count = 0
            for to_number in self.to_numbers:
                payload = {
                    "From": self.from_number,
                    "To": to_number,
                    "Body": message
                }
                
                auth = aiohttp.BasicAuth(self.account_sid, self.auth_token)
                
                async with aiohttp.ClientSession(auth=auth) as session:
                    url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"
                    async with session.post(url, data=payload) as resp:
                        if resp.status == 201:
                            success_count += 1
                        else:
                            logger.error(f"Failed to send SMS to {to_number}: {resp.status}")
            
            if success_count > 0:
                logger.info(f"Sent SMS alert to {success_count} numbers: {alert.title}")
                return True
            return False
                        
        except Exception as e:
            logger.error(f"Error sending SMS alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "sms"


class AlertManager:
    """Manages alert routing and delivery"""
    
    def __init__(self):
        self.channels: Dict[str, AlertChannel] = {}
        self.alert_history: List[Alert] = []
        self.rules: List[Dict[str, Any]] = []
    
    def add_channel(self, channel: AlertChannel):
        """Add notification channel"""
        self.channels[channel.get_name()] = channel
        logger.info(f"Added alert channel: {channel.get_name()}")
    
    def add_rule(self, rule: Dict[str, Any]):
        """Add alert routing rule"""
        self.rules.append(rule)
    
    async def send_alert(self, 
                        alert_type: AlertType,
                        priority: AlertPriority,
                        title: str,
                        message: str,
                        data: Dict[str, Any]) -> Alert:
        """Create and send alert"""
        # Create alert
        alert = Alert(
            id=f"{alert_type}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            type=alert_type,
            priority=priority,
            title=title,
            message=message,
            data=data,
            created_at=datetime.now()
        )
        
        # Determine channels based on rules
        channels_to_use = self._determine_channels(alert)
        
        # Send through each channel
        success = False
        for channel_name in channels_to_use:
            if channel_name in self.channels:
                try:
                    if await self.channels[channel_name].send(alert):
                        alert.channels.append(channel_name)
                        success = True
                except Exception as e:
                    logger.error(f"Failed to send alert via {channel_name}: {e}")
        
        if success:
            alert.sent_at = datetime.now()
        
        # Store in history
        self.alert_history.append(alert)
        
        # Trim history to last 1000 alerts
        if len(self.alert_history) > 1000:
            self.alert_history = self.alert_history[-1000:]
        
        return alert
    
    def _determine_channels(self, alert: Alert) -> List[str]:
        """Determine which channels to use based on rules"""
        channels = set()
        
        # Default rules
        if alert.priority == AlertPriority.CRITICAL:
            channels.update(["slack", "telegram", "sms", "email"])
        elif alert.priority == AlertPriority.HIGH:
            channels.update(["slack", "telegram", "email"])
        elif alert.priority == AlertPriority.MEDIUM:
            channels.update(["slack", "email"])
        else:
            channels.update(["slack"])
        
        # Apply custom rules
        for rule in self.rules:
            if self._match_rule(alert, rule):
                if "channels" in rule:
                    channels.update(rule["channels"])
                if "exclude_channels" in rule:
                    channels.difference_update(rule["exclude_channels"])
        
        return list(channels)
    
    def _match_rule(self, alert: Alert, rule: Dict[str, Any]) -> bool:
        """Check if alert matches rule conditions"""
        if "type" in rule and alert.type != rule["type"]:
            return False
        
        if "priority" in rule and alert.priority != rule["priority"]:
            return False
        
        if "min_value" in rule and "value" in alert.data:
            if alert.data["value"] < rule["min_value"]:
                return False
        
        if "keywords" in rule:
            text = f"{alert.title} {alert.message}".lower()
            if not any(kw.lower() in text for kw in rule["keywords"]):
                return False
        
        return True
    
    def get_recent_alerts(self, limit: int = 100) -> List[Alert]:
        """Get recent alerts"""
        return self.alert_history[-limit:]
    
    def get_alerts_by_type(self, alert_type: AlertType, limit: int = 100) -> List[Alert]:
        """Get alerts by type"""
        filtered = [a for a in self.alert_history if a.type == alert_type]
        return filtered[-limit:]


class AlertTemplates:
    """Pre-defined alert templates"""
    
    @staticmethod
    def domain_available(domain: str, score: float, value: float) -> Dict[str, Any]:
        """Template for domain availability alert"""
        return {
            "type": AlertType.DOMAIN_AVAILABLE,
            "priority": AlertPriority.HIGH if score >= 85 else AlertPriority.MEDIUM,
            "title": f"🎯 Premium Domain Available: {domain}",
            "message": f"High-value domain {domain} is available for registration!",
            "data": {
                "domain": domain,
                "score": f"{score:.1f}",
                "predicted_value": f"${value:,.0f}",
                "action": "Register immediately"
            }
        }
    
    @staticmethod
    def high_value_opportunity(domains: List[str], total_value: float) -> Dict[str, Any]:
        """Template for high-value opportunity alert"""
        return {
            "type": AlertType.HIGH_VALUE_OPPORTUNITY,
            "priority": AlertPriority.CRITICAL,
            "title": f"💎 {len(domains)} High-Value Domains Found",
            "message": f"Discovered {len(domains)} premium domains worth ${total_value:,.0f}",
            "data": {
                "count": len(domains),
                "total_value": f"${total_value:,.0f}",
                "domains": domains,
                "action": "Review and register top candidates"
            }
        }
    
    @staticmethod
    def trend_emerging(trend: str, growth: float, domains: List[str]) -> Dict[str, Any]:
        """Template for emerging trend alert"""
        return {
            "type": AlertType.TREND_EMERGING,
            "priority": AlertPriority.HIGH,
            "title": f"🚀 Emerging Trend: {trend}",
            "message": f"Trend '{trend}' showing {growth:.0%} growth potential",
            "data": {
                "trend": trend,
                "growth_potential": f"{growth:.0%}",
                "available_domains": len(domains),
                "domains": domains[:5],
                "action": "Secure related domains before saturation"
            }
        }
    
    @staticmethod
    def portfolio_risk(risk_score: float, issues: List[str]) -> Dict[str, Any]:
        """Template for portfolio risk alert"""
        return {
            "type": AlertType.PORTFOLIO_RISK,
            "priority": AlertPriority.HIGH if risk_score > 70 else AlertPriority.MEDIUM,
            "title": f"⚠️ Portfolio Risk Alert",
            "message": f"Portfolio risk score has increased to {risk_score:.0f}/100",
            "data": {
                "risk_score": f"{risk_score:.0f}",
                "issues": ", ".join(issues),
                "action": "Review portfolio and consider rebalancing"
            }
        }


def setup_alert_manager(use_free_only: bool = None) -> AlertManager:
    """Setup alert manager with configured channels"""
    from .free_alerts import setup_free_alerts
    
    if use_free_only is None:
        use_free_only = settings.use_free_apis_only
    
    manager = AlertManager()
    
    if use_free_only:
        # Use only free alert channels
        logger.info("Setting up free alert channels only")
        
        free_config = {
            "telegram_bot_token": settings.telegram_bot_token,
            "telegram_chat_id": settings.telegram_chat_id,
            "discord_webhook_url": settings.discord_webhook_url,
            "ntfy_topic": settings.ntfy_topic,
            "gotify_server": settings.gotify_server,
            "gotify_token": settings.gotify_token,
            "ifttt_webhook_key": settings.ifttt_webhook_key,
            "pushover_app_token": settings.pushover_app_token,
            "pushover_user_key": settings.pushover_user_key
        }
        
        free_channels = setup_free_alerts(free_config)
        for channel in free_channels.values():
            manager.add_channel(channel)
    
    else:
        # Use all configured channels (including paid)
        if settings.slack_webhook_url:
            manager.add_channel(SlackChannel(settings.slack_webhook_url))
        
        if settings.telegram_bot_token and settings.telegram_chat_id:
            manager.add_channel(TelegramChannel(
                settings.telegram_bot_token,
                settings.telegram_chat_id
            ))
        
        if settings.email_username and settings.email_password and settings.email_to_addresses:
            # Use SendGrid if available, otherwise fall back to SMTP
            manager.add_channel(EmailChannel(
                settings.email_password,  # API key
                settings.email_username,
                settings.email_to_addresses
            ))
        
        if settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_from_phone:
            manager.add_channel(SMSChannel(
                settings.twilio_account_sid,
                settings.twilio_auth_token,
                settings.twilio_from_phone,
                [settings.twilio_from_phone]  # Configure to_numbers
            ))
    
    # Add default routing rules
    manager.add_rule({
        "type": AlertType.HIGH_VALUE_OPPORTUNITY,
        "channels": ["telegram", "discord", "ntfy", "pushover"] if use_free_only else ["slack", "telegram", "sms"],
        "min_value": 10000
    })
    
    manager.add_rule({
        "type": AlertType.DOMAIN_AVAILABLE,
        "priority": AlertPriority.CRITICAL,
        "channels": ["telegram", "discord", "pushover"] if use_free_only else ["slack", "telegram", "email", "sms"]
    })
    
    manager.add_rule({
        "type": AlertType.TREND_EMERGING,
        "channels": ["ntfy", "discord"] if use_free_only else ["slack", "email"]
    })
    
    logger.info(f"Alert manager configured with {len(manager.channels)} channels")
    
    return manager