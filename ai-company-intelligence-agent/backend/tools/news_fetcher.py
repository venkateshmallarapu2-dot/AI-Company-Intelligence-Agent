"""
News fetching tool using NewsAPI and web scraping.
"""

import httpx
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from langchain_core.tools import tool
import json
from ..config import settings

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Fetch and aggregate news articles about companies."""

    def __init__(self):
        self.newsapi_key = settings.NEWSAPI_KEY
        self.newsapi_url = "https://newsapi.org/v2/everything"

    async def fetch_company_news(
        self,
        company_name: str,
        days_back: int = 30,
        max_articles: int = 20,
    ) -> List[Dict[str, Any]]:
        """Fetch recent news articles about a company."""
        if self.newsapi_key:
            articles = await self._fetch_newsapi(company_name, days_back, max_articles)
            if articles:
                return articles

        # Fallback: GNews free API
        return await self._fetch_gnews(company_name, max_articles)

    async def _fetch_newsapi(
        self, company: str, days_back: int, max_articles: int
    ) -> List[Dict[str, Any]]:
        """Fetch news from NewsAPI.org."""
        from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        params = {
            "q": f'"{company}"',
            "from": from_date,
            "sortBy": "publishedAt",
            "pageSize": min(max_articles, 100),
            "apiKey": self.newsapi_key,
            "language": "en",
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(self.newsapi_url, params=params)
                response.raise_for_status()
                data = response.json()

            articles = []
            for article in data.get("articles", []):
                articles.append({
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "content": article.get("content", ""),
                    "url": article.get("url", ""),
                    "published_at": article.get("publishedAt", ""),
                    "source": article.get("source", {}).get("name", ""),
                    "author": article.get("author", ""),
                })
            return articles

        except Exception as e:
            logger.warning(f"NewsAPI fetch failed: {e}")
            return []

    async def _fetch_gnews(self, company: str, max_articles: int) -> List[Dict[str, Any]]:
        """Fallback: fetch from GNews free tier."""
        url = "https://gnews.io/api/v4/search"
        params = {
            "q": company,
            "lang": "en",
            "max": min(max_articles, 10),
            "token": "free",  # GNews free tier (limited)
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    data = response.json()
                    articles = []
                    for article in data.get("articles", []):
                        articles.append({
                            "title": article.get("title", ""),
                            "description": article.get("description", ""),
                            "content": article.get("content", ""),
                            "url": article.get("url", ""),
                            "published_at": article.get("publishedAt", ""),
                            "source": article.get("source", {}).get("name", ""),
                        })
                    return articles
        except Exception as e:
            logger.warning(f"GNews fetch failed: {e}")

        return []

    def summarize_articles(self, articles: List[Dict[str, Any]]) -> str:
        """Create a text summary from articles list."""
        if not articles:
            return "No news articles found."

        lines = []
        for i, article in enumerate(articles[:10], 1):
            lines.append(
                f"{i}. [{article.get('source', 'Unknown')}] "
                f"{article.get('title', 'No title')} "
                f"({article.get('published_at', '')[:10]})\n"
                f"   {article.get('description', '')}"
            )
        return "\n\n".join(lines)


_news_fetcher = NewsFetcher()


@tool
async def fetch_company_news(company_name: str) -> str:
    """Fetch the latest news articles about a company.

    Args:
        company_name: Name of the company to fetch news for.

    Returns:
        Formatted string of recent news articles with titles, descriptions, and sources.
    """
    articles = await _news_fetcher.fetch_company_news(company_name)
    summary = _news_fetcher.summarize_articles(articles)
    return summary
