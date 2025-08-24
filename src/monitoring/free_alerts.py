"""Free alert channels - no paid APIs required"""

import asyncio
import json
from typing import Dict, List, Optional
from datetime import datetime
import aiohttp
from loguru import logger

from .alerts import AlertChannel, Alert


class TelegramFreeChannel(AlertChannel):
    """Telegram Bot API - 100% FREE"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def send(self, alert: Alert) -> bool:
        """Send alert to Telegram"""
        try:
            # Format message with markdown
            priority_emoji = {
                "critical": "🚨",
                "high": "⚠️",
                "medium": "📊",
                "low": "ℹ️"
            }.get(alert.priority, "📌")
            
            message = f"{priority_emoji} *{alert.title}*\n\n"
            message += f"{alert.message}\n\n"
            
            # Add key data points
            for key, value in alert.data.items():
                if key not in ["domains", "raw_data"]:
                    formatted_key = key.replace("_", " ").title()
                    message += f"• *{formatted_key}:* {value}\n"
            
            # Add domains if present
            if "domains" in alert.data:
                domains = alert.data["domains"][:5]
                message += "\n*Top Domains:*\n"
                for domain in domains:
                    message += f"  ◦ `{domain}`\n"
            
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


class DiscordWebhookChannel(AlertChannel):
    """Discord Webhook - 100% FREE"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    async def send(self, alert: Alert) -> bool:
        """Send alert to Discord"""
        try:
            # Create embed
            color = {
                "critical": 0xFF0000,  # Red
                "high": 0xFF8C00,      # Orange
                "medium": 0xFFD700,    # Gold
                "low": 0x90EE90        # Light Green
            }.get(alert.priority, 0x808080)
            
            embed = {
                "title": alert.title,
                "description": alert.message,
                "color": color,
                "timestamp": alert.created_at.isoformat(),
                "fields": []
            }
            
            # Add fields
            for key, value in alert.data.items():
                if key not in ["domains", "raw_data"]:
                    embed["fields"].append({
                        "name": key.replace("_", " ").title(),
                        "value": str(value)[:1024],
                        "inline": True
                    })
            
            # Add domains as a field
            if "domains" in alert.data:
                domains = alert.data["domains"][:10]
                embed["fields"].append({
                    "name": "Top Domains",
                    "value": "\n".join([f"• {d}" for d in domains]),
                    "inline": False
                })
            
            payload = {
                "embeds": [embed],
                "username": "Domain Radar",
                "avatar_url": "https://cdn-icons-png.flaticon.com/512/1680/1680012.png"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.webhook_url, json=payload) as resp:
                    if resp.status in [200, 204]:
                        logger.info(f"Sent Discord alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send Discord alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Discord alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "discord"


class NtfyChannel(AlertChannel):
    """ntfy.sh - FREE push notifications"""
    
    def __init__(self, topic: str, server: str = "https://ntfy.sh"):
        self.topic = topic
        self.server = server
        self.url = f"{server}/{topic}"
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via ntfy"""
        try:
            # Format message
            priority_map = {
                "critical": "urgent",
                "high": "high",
                "medium": "default",
                "low": "low"
            }
            
            # Create tags
            tags = [alert.priority]
            if alert.type:
                tags.append(str(alert.type).split('.')[-1])
            
            # Format message body
            message = f"{alert.message}\n\n"
            
            for key, value in alert.data.items():
                if key not in ["domains", "raw_data"]:
                    message += f"{key}: {value}\n"
            
            if "domains" in alert.data:
                domains = alert.data["domains"][:5]
                message += f"\nTop domains: {', '.join(domains)}"
            
            headers = {
                "Title": alert.title,
                "Priority": priority_map.get(alert.priority, "default"),
                "Tags": ",".join(tags)
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.url, data=message.encode('utf-8'), headers=headers) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent ntfy alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send ntfy alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending ntfy alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "ntfy"


class GotifyChannel(AlertChannel):
    """Gotify - Self-hosted FREE push notifications"""
    
    def __init__(self, server_url: str, app_token: str):
        self.server_url = server_url.rstrip('/')
        self.app_token = app_token
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via Gotify"""
        try:
            priority_map = {
                "critical": 10,
                "high": 7,
                "medium": 5,
                "low": 2
            }
            
            # Format message
            message = f"{alert.message}\n\n"
            
            for key, value in alert.data.items():
                if key not in ["domains", "raw_data"]:
                    formatted_key = key.replace("_", " ").title()
                    message += f"**{formatted_key}:** {value}\n"
            
            if "domains" in alert.data:
                domains = alert.data["domains"][:10]
                message += "\n**Top Domains:**\n"
                for domain in domains:
                    message += f"- {domain}\n"
            
            payload = {
                "title": alert.title,
                "message": message,
                "priority": priority_map.get(alert.priority, 5)
            }
            
            headers = {
                "X-Gotify-Key": self.app_token
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.server_url}/message"
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent Gotify alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send Gotify alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Gotify alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "gotify"


class IFTTTWebhookChannel(AlertChannel):
    """IFTTT Webhooks - FREE tier available"""
    
    def __init__(self, webhook_key: str, event_name: str = "domain_alert"):
        self.webhook_key = webhook_key
        self.event_name = event_name
        self.url = f"https://maker.ifttt.com/trigger/{event_name}/with/key/{webhook_key}"
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via IFTTT"""
        try:
            # IFTTT allows 3 values
            value1 = alert.title
            value2 = alert.message[:500]  # Limit length
            
            # Create value3 with key data
            value3_parts = []
            if "domains" in alert.data and alert.data["domains"]:
                value3_parts.append(f"Domain: {alert.data['domains'][0]}")
            if "score" in alert.data:
                value3_parts.append(f"Score: {alert.data['score']}")
            if "value" in alert.data:
                value3_parts.append(f"Value: {alert.data['value']}")
            
            value3 = " | ".join(value3_parts) if value3_parts else str(alert.priority).upper()
            
            payload = {
                "value1": value1,
                "value2": value2,
                "value3": value3
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.url, json=payload) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent IFTTT alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send IFTTT alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending IFTTT alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "ifttt"


class PushoverFreeChannel(AlertChannel):
    """Pushover - FREE tier (7,500 messages/month)"""
    
    def __init__(self, app_token: str, user_key: str):
        self.app_token = app_token
        self.user_key = user_key
        self.api_url = "https://api.pushover.net/1/messages.json"
    
    async def send(self, alert: Alert) -> bool:
        """Send alert via Pushover"""
        try:
            priority_map = {
                "critical": 2,   # Requires acknowledgment
                "high": 1,       # High priority
                "medium": 0,     # Normal
                "low": -1        # Low priority
            }
            
            # Format message
            message = f"{alert.message}\n\n"
            
            # Add key metrics
            if "score" in alert.data:
                message += f"Score: {alert.data['score']}\n"
            if "value" in alert.data:
                message += f"Value: {alert.data['value']}\n"
            if "domains" in alert.data and alert.data["domains"]:
                message += f"\nTop domain: {alert.data['domains'][0]}"
            
            payload = {
                "token": self.app_token,
                "user": self.user_key,
                "title": alert.title,
                "message": message[:1024],  # Pushover limit
                "priority": priority_map.get(alert.priority, 0),
                "timestamp": int(alert.created_at.timestamp())
            }
            
            # Add sound for high priority
            if alert.priority in ["critical", "high"]:
                payload["sound"] = "persistent"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.api_url, data=payload) as resp:
                    if resp.status == 200:
                        logger.info(f"Sent Pushover alert: {alert.title}")
                        return True
                    else:
                        logger.error(f"Failed to send Pushover alert: {resp.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Pushover alert: {e}")
            return False
    
    def get_name(self) -> str:
        return "pushover"


def setup_free_alerts(config: Dict) -> Dict[str, AlertChannel]:
    """Setup all free alert channels"""
    channels = {}
    
    # Telegram (recommended - completely free)
    if config.get("telegram_bot_token") and config.get("telegram_chat_id"):
        channels["telegram"] = TelegramFreeChannel(
            config["telegram_bot_token"],
            config["telegram_chat_id"]
        )
    
    # Discord webhook
    if config.get("discord_webhook_url"):
        channels["discord"] = DiscordWebhookChannel(config["discord_webhook_url"])
    
    # ntfy.sh
    if config.get("ntfy_topic"):
        channels["ntfy"] = NtfyChannel(config["ntfy_topic"])
    
    # Gotify (self-hosted)
    if config.get("gotify_server") and config.get("gotify_token"):
        channels["gotify"] = GotifyChannel(
            config["gotify_server"],
            config["gotify_token"]
        )
    
    # IFTTT
    if config.get("ifttt_webhook_key"):
        channels["ifttt"] = IFTTTWebhookChannel(config["ifttt_webhook_key"])
    
    # Pushover (free tier)
    if config.get("pushover_app_token") and config.get("pushover_user_key"):
        channels["pushover"] = PushoverFreeChannel(
            config["pushover_app_token"],
            config["pushover_user_key"]
        )
    
    logger.info(f"Configured {len(channels)} free alert channels: {list(channels.keys())}")
    
    return channels