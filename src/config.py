"""Configuration management with hot TLD support and comprehensive API settings"""

from typing import Dict, List, Optional, Set
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Define all hot TLDs categorized by use case
HOT_TLDS = {
    "premium": [".com", ".net", ".org"],
    "tech": [".ai", ".io", ".dev", ".tech", ".app", ".cloud", ".digital", ".online", ".software", ".systems", ".network", ".computer", ".technology"],
    "business": [".co", ".biz", ".company", ".ventures", ".capital", ".holdings", ".group", ".llc", ".inc", ".corp", ".limited", ".partners", ".solutions"],
    "creative": [".xyz", ".me", ".cc", ".tv", ".fm", ".am", ".gg", ".so", ".sh", ".run", ".codes", ".ninja", ".guru"],
    "finance": [".finance", ".money", ".cash", ".fund", ".investments", ".trading", ".crypto", ".bank", ".credit", ".insurance"],
    "web3": [".eth", ".dao", ".nft", ".crypto", ".bitcoin", ".blockchain", ".defi", ".web3"],
    "regional": [".us", ".uk", ".eu", ".asia", ".global", ".world", ".international"],
    "specialized": [".health", ".bio", ".life", ".energy", ".eco", ".green", ".solar", ".space", ".games", ".education", ".academy"],
    "new_wave": [".club", ".today", ".live", ".one", ".top", ".pro", ".vip", ".plus", ".now", ".new", ".best"],
}

# Flatten all TLDs for easy access
ALL_HOT_TLDS = [tld for category in HOT_TLDS.values() for tld in category]

# TLD pricing tiers (approximate)
TLD_PRICING_TIERS = {
    "premium": [".com", ".net", ".org", ".ai", ".io"],  # $10-50/year
    "standard": [".dev", ".app", ".tech", ".co", ".me"],  # $15-40/year
    "specialty": [".cloud", ".digital", ".finance", ".crypto"],  # $20-100/year
    "budget": [".xyz", ".online", ".club", ".top"],  # $1-15/year
}

class Settings(BaseSettings):
    """Comprehensive configuration for Domain Radar system"""
    
    # Project paths
    project_root: Path = Path(__file__).parent.parent
    output_dir: Path = project_root / "output"
    cache_dir: Path = project_root / "cache"
    data_dir: Path = project_root / "data"
    logs_dir: Path = project_root / "logs"
    
    # AI APIs
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    cohere_api_key: Optional[str] = Field(None, env="COHERE_API_KEY")
    huggingface_api_key: Optional[str] = Field(None, env="HUGGINGFACE_API_KEY")
    
    # Trend data sources
    github_token: Optional[str] = Field(None, env="GITHUB_TOKEN")
    product_hunt_token: Optional[str] = Field(None, env="PRODUCT_HUNT_TOKEN")
    twitter_bearer_token: Optional[str] = Field(None, env="TWITTER_BEARER_TOKEN")
    reddit_client_id: Optional[str] = Field(None, env="REDDIT_CLIENT_ID")
    reddit_client_secret: Optional[str] = Field(None, env="REDDIT_CLIENT_SECRET")
    hacker_news_api_key: Optional[str] = Field(None, env="HACKER_NEWS_API_KEY")
    google_trends_proxy: Optional[str] = Field(None, env="GOOGLE_TRENDS_PROXY")
    
    # Domain registrar APIs
    namecheap_api_user: Optional[str] = Field(None, env="NAMECHEAP_API_USER")
    namecheap_api_key: Optional[str] = Field(None, env="NAMECHEAP_API_KEY")
    namecheap_client_ip: Optional[str] = Field(None, env="NAMECHEAP_CLIENT_IP")
    godaddy_api_key: Optional[str] = Field(None, env="GODADDY_API_KEY")
    godaddy_api_secret: Optional[str] = Field(None, env="GODADDY_API_SECRET")
    dynadot_api_key: Optional[str] = Field(None, env="DYNADOT_API_KEY")
    porkbun_api_key: Optional[str] = Field(None, env="PORKBUN_API_KEY")
    porkbun_api_secret: Optional[str] = Field(None, env="PORKBUN_API_SECRET")
    
    # Domain marketplace APIs
    sedo_api_key: Optional[str] = Field(None, env="SEDO_API_KEY")
    afternic_api_key: Optional[str] = Field(None, env="AFTERNIC_API_KEY")
    dan_api_key: Optional[str] = Field(None, env="DAN_API_KEY")
    
    # Social media APIs
    instagram_session_id: Optional[str] = Field(None, env="INSTAGRAM_SESSION_ID")
    twitter_api_key: Optional[str] = Field(None, env="TWITTER_API_KEY")
    twitter_api_secret: Optional[str] = Field(None, env="TWITTER_API_SECRET")
    facebook_access_token: Optional[str] = Field(None, env="FACEBOOK_ACCESS_TOKEN")
    tiktok_api_key: Optional[str] = Field(None, env="TIKTOK_API_KEY")
    
    # Trademark search
    uspto_api_key: Optional[str] = Field(None, env="USPTO_API_KEY")
    wipo_api_key: Optional[str] = Field(None, env="WIPO_API_KEY")
    euipo_api_key: Optional[str] = Field(None, env="EUIPO_API_KEY")
    
    # Company registration
    companies_house_api_key: Optional[str] = Field(None, env="COMPANIES_HOUSE_API_KEY")
    edgar_api_key: Optional[str] = Field(None, env="EDGAR_API_KEY")
    
    # Alerts & Notifications
    slack_webhook_url: Optional[str] = Field(None, env="SLACK_WEBHOOK_URL")
    telegram_bot_token: Optional[str] = Field(None, env="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: Optional[str] = Field(None, env="TELEGRAM_CHAT_ID")
    discord_webhook_url: Optional[str] = Field(None, env="DISCORD_WEBHOOK_URL")
    twilio_account_sid: Optional[str] = Field(None, env="TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = Field(None, env="TWILIO_AUTH_TOKEN")
    twilio_from_phone: Optional[str] = Field(None, env="TWILIO_FROM_PHONE")
    
    # Additional notification channels
    ntfy_topic: Optional[str] = Field(None, env="NTFY_TOPIC")
    gotify_server: Optional[str] = Field(None, env="GOTIFY_SERVER")
    gotify_token: Optional[str] = Field(None, env="GOTIFY_TOKEN")
    ifttt_webhook_key: Optional[str] = Field(None, env="IFTTT_WEBHOOK_KEY")
    pushover_app_token: Optional[str] = Field(None, env="PUSHOVER_APP_TOKEN")
    pushover_user_key: Optional[str] = Field(None, env="PUSHOVER_USER_KEY")
    
    # Email configuration
    email_username: Optional[str] = Field(None, env="EMAIL_USERNAME")
    email_password: Optional[str] = Field(None, env="EMAIL_PASSWORD")
    email_to_addresses: List[str] = Field(default_factory=lambda: ["admin@example.com"], env="EMAIL_TO_ADDRESSES")
    
    # Proxy configuration
    http_proxy: Optional[str] = Field(None, env="HTTP_PROXY")
    https_proxy: Optional[str] = Field(None, env="HTTPS_PROXY")
    proxy_username: Optional[str] = Field(None, env="PROXY_USERNAME")
    proxy_password: Optional[str] = Field(None, env="PROXY_PASSWORD")
    
    # Database configuration
    redis_url: str = Field("redis://localhost:6379", env="REDIS_URL")
    postgres_url: Optional[str] = Field(None, env="POSTGRES_URL")
    
    # System configuration
    use_free_apis_only: bool = Field(True, env="USE_FREE_APIS_ONLY")
    smart_checking_threshold: float = Field(0.8, env="SMART_CHECKING_THRESHOLD")
    enable_paid_domain_checking: bool = Field(False, env="ENABLE_PAID_DOMAIN_CHECKING")
    enable_auto_purchase: bool = Field(False, env="ENABLE_AUTO_PURCHASE")
    enable_ml_scoring: bool = Field(True, env="ENABLE_ML_SCORING")
    enable_trademark_check: bool = Field(True, env="ENABLE_TRADEMARK_CHECK")
    enable_social_check: bool = Field(True, env="ENABLE_SOCIAL_CHECK")
    enable_company_check: bool = Field(True, env="ENABLE_COMPANY_CHECK")
    
    # Email SMTP configuration
    email_smtp_host: Optional[str] = Field(None, env="EMAIL_SMTP_HOST")
    email_smtp_port: int = Field(587, env="EMAIL_SMTP_PORT")
    
    # Search engine
    elasticsearch_url: str = Field("http://localhost:9200", env="ELASTICSEARCH_URL")
    
    # Security & Monitoring
    sentry_dsn: Optional[str] = Field(None, env="SENTRY_DSN")
    vault_url: Optional[str] = Field(None, env="VAULT_URL")
    vault_token: Optional[str] = Field(None, env="VAULT_TOKEN")
    
    # Performance tuning
    max_concurrent_checks: int = Field(1000, env="MAX_CONCURRENT_CHECKS")
    rate_limit_per_second: int = Field(50, env="RATE_LIMIT_PER_SECOND")
    cache_ttl_seconds: int = Field(3600, env="CACHE_TTL_SECONDS")
    batch_size: int = Field(100, env="BATCH_SIZE")
    
    
    # Free Alert Options
    ntfy_topic: Optional[str] = Field("domain-radar", env="NTFY_TOPIC")
    gotify_server: Optional[str] = Field(None, env="GOTIFY_SERVER")
    gotify_token: Optional[str] = Field(None, env="GOTIFY_TOKEN")
    ifttt_webhook_key: Optional[str] = Field(None, env="IFTTT_WEBHOOK_KEY")
    pushover_app_token: Optional[str] = Field(None, env="PUSHOVER_APP_TOKEN")
    pushover_user_key: Optional[str] = Field(None, env="PUSHOVER_USER_KEY")
    
    # Purchase settings
    max_purchase_price_usd: float = Field(100.0, env="MAX_PURCHASE_PRICE_USD")
    daily_purchase_limit_usd: float = Field(1000.0, env="DAILY_PURCHASE_LIMIT_USD")
    auto_purchase_score_threshold: float = Field(0.85, env="AUTO_PURCHASE_SCORE_THRESHOLD")
    purchase_privacy_protection: bool = Field(True, env="PURCHASE_PRIVACY_PROTECTION")
    
    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field("json", env="LOG_FORMAT")
    log_file_path: str = Field("logs/domain_radar.log", env="LOG_FILE_PATH")
    
    # TLD Configuration
    default_tlds: List[str] = Field(
        default_factory=lambda: [".com", ".ai", ".io", ".dev", ".tech", ".app", ".cloud", ".xyz"],
        description="Default TLDs to check"
    )
    
    premium_tlds: List[str] = Field(
        default_factory=lambda: HOT_TLDS["premium"] + HOT_TLDS["tech"][:5],
        description="Premium TLDs for priority checking"
    )
    
    # Scoring weights
    trend_weight: float = Field(0.25, description="Weight for trend momentum in scoring")
    prediction_weight: float = Field(0.25, description="Weight for predicted growth")
    availability_weight: float = Field(0.20, description="Weight for availability score")
    brandability_weight: float = Field(0.15, description="Weight for brandability")
    pronounceability_weight: float = Field(0.10, description="Weight for pronounceability")
    length_weight: float = Field(0.05, description="Weight for domain length")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @validator("email_to_addresses", pre=True)
    def parse_email_list(cls, v):
        if isinstance(v, str):
            return [email.strip() for email in v.split(",") if email.strip()]
        return v
    
    @property
    def proxies(self) -> Optional[Dict[str, str]]:
        """Get proxy configuration for requests"""
        if self.http_proxy:
            return {
                "http": self.http_proxy,
                "https": self.https_proxy or self.http_proxy
            }
        return None
    
    @property
    def proxy_auth(self) -> Optional[tuple]:
        """Get proxy authentication if configured"""
        if self.proxy_username and self.proxy_password:
            return (self.proxy_username, self.proxy_password)
        return None
    
    @property
    def all_tlds(self) -> List[str]:
        """Get all configured TLDs"""
        return list(set(self.default_tlds + self.premium_tlds + ALL_HOT_TLDS))
    
    @property
    def tld_categories(self) -> Dict[str, List[str]]:
        """Get TLD categories"""
        return HOT_TLDS
    
    @property
    def has_ai_apis(self) -> bool:
        """Check if any AI APIs are configured"""
        return bool(self.anthropic_api_key or self.openai_api_key or self.cohere_api_key)
    
    @property
    def has_registrar_apis(self) -> bool:
        """Check if any registrar APIs are configured"""
        return bool(
            self.namecheap_api_key or 
            self.godaddy_api_key or 
            self.dynadot_api_key or 
            self.porkbun_api_key
        )
    
    def create_directories(self):
        """Create all necessary directories"""
        for directory in [self.output_dir, self.cache_dir, self.data_dir, self.logs_dir]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_tlds_by_budget(self, max_price_per_year: float) -> List[str]:
        """Get TLDs within a specific budget"""
        if max_price_per_year >= 50:
            return ALL_HOT_TLDS
        elif max_price_per_year >= 20:
            return [tld for tier in ["premium", "standard", "specialty"] 
                    for tld in TLD_PRICING_TIERS.get(tier, [])]
        elif max_price_per_year >= 15:
            return [tld for tier in ["standard", "budget"] 
                    for tld in TLD_PRICING_TIERS.get(tier, [])]
        else:
            return TLD_PRICING_TIERS.get("budget", [])

# Create global settings instance
settings = Settings()

# Create directories on import
settings.create_directories()