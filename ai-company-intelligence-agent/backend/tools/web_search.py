"""
Web search tool using Serper API (Google Search) and DuckDuckGo as fallback.
"""

import httpx
import json
import logging
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool
from ..config import settings

logger = logging.getLogger(__name__)


class WebSearchTool:
    """Perform web searches for company intelligence gathering."""

    def __init__(self):
        self.serper_key = settings.SERPER_API_KEY
        self.serper_url = "https://google.serper.dev/search"

    async def search(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """Search the web using Serper API (Google Search)."""
        if self.serper_key:
            return await self._serper_search(query, num_results)
        return await self._duckduckgo_search(query, num_results)

    async def _serper_search(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search via Serper.dev (Google Search API)."""
        headers = {
            "X-API-KEY": self.serper_key,
            "Content-Type": "application/json",
        }
        payload = {"q": query, "num": num_results}

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(self.serper_url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()

            results = []
            for item in data.get("organic", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                    "source": "google",
                })
            return results

        except Exception as e:
            logger.warning(f"Serper search failed: {e}. Falling back to DuckDuckGo.")
            return await self._duckduckgo_search(query, num_results)

    async def _duckduckgo_search(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Fallback search via DuckDuckGo Instant Answer API."""
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_html": 1, "skip_disambig": 1}

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()

            results = []
            # Abstract (main result)
            if data.get("AbstractText"):
                results.append({
                    "title": data.get("Heading", query),
                    "url": data.get("AbstractURL", ""),
                    "snippet": data.get("AbstractText", ""),
                    "source": "duckduckgo",
                })

            # Related topics
            for topic in data.get("RelatedTopics", [])[:num_results - 1]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append({
                        "title": topic.get("Text", "")[:80],
                        "url": topic.get("FirstURL", ""),
                        "snippet": topic.get("Text", ""),
                        "source": "duckduckgo",
                    })
            return results

        except Exception as e:
            logger.error(f"DuckDuckGo search also failed: {e}")
            return []

    async def search_news(self, company: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """Search specifically for company news."""
        query = f"{company} company news latest developments"
        return await self.search(query, num_results)

    async def search_financials(self, company: str) -> List[Dict[str, Any]]:
        """Search for financial information."""
        query = f"{company} financial results revenue market cap 2024"
        return await self.search(query, 8)

    async def search_competitors(self, company: str, industry: str = "") -> List[Dict[str, Any]]:
        """Search for competitor information."""
        q = f"{company} main competitors {industry} market comparison"
        return await self.search(q, 8)


# LangChain-compatible tool wrappers

_search_tool = WebSearchTool()


@tool
async def web_search(query: str) -> str:
    """Search the web for information about a company or topic.

    Args:
        query: The search query string.

    Returns:
        JSON string of search results with title, url, and snippet.
    """
    results = await _search_tool.search(query)
    return json.dumps(results, indent=2)


@tool
async def search_company_news(company_name: str) -> str:
    """Search for the latest news about a specific company.

    Args:
        company_name: Name of the company to search news for.

    Returns:
        JSON string of news results.
    """
    results = await _search_tool.search_news(company_name)
    return json.dumps(results, indent=2)


@tool
async def search_company_financials(company_name: str) -> str:
    """Search for financial information about a company.

    Args:
        company_name: Name of the company.

    Returns:
        JSON string of financial search results.
    """
    results = await _search_tool.search_financials(company_name)
    return json.dumps(results, indent=2)
