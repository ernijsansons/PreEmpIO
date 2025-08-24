"""Web scrapers for public trend data"""

from .twitter_scraper import TwitterTrendScraper
from .linkedin_scraper import LinkedInJobScraper
from .news_scraper import NewsRSSScraper
from .wikipedia_scraper import WikipediaChangeScraper
from .google_scraper import GoogleAutocompleteScraper

__all__ = [
    "TwitterTrendScraper",
    "LinkedInJobScraper",
    "NewsRSSScraper",
    "WikipediaChangeScraper",
    "GoogleAutocompleteScraper"
]