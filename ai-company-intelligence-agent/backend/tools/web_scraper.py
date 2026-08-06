"""
Web scraping tool to extract company information from websites.
"""

import httpx
import logging
import re
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


class WebScraper:
    """Scrape company information from web pages."""

    async def scrape_url(self, url: str) -> Dict[str, Any]:
        """Scrape text content from a URL."""
        try:
            async with httpx.AsyncClient(
                headers=HEADERS, timeout=20, follow_redirects=True
            ) as client:
                response = await client.get(url)
                response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            # Remove noise elements
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()

            # Extract title
            title = soup.title.string.strip() if soup.title else ""

            # Extract meta description
            meta_desc = ""
            meta = soup.find("meta", attrs={"name": "description"})
            if meta:
                meta_desc = meta.get("content", "")

            # Extract main text (prioritize article/main content)
            content_tags = soup.find_all(["article", "main", "section", "div"])
            text_blocks = []
            for tag in content_tags[:5]:
                text = tag.get_text(separator=" ", strip=True)
                if len(text) > 200:
                    text_blocks.append(text)

            full_text = " ".join(text_blocks) if text_blocks else soup.get_text(separator=" ", strip=True)
            full_text = re.sub(r"\s+", " ", full_text).strip()

            # Truncate to 5000 chars to stay within context limits
            if len(full_text) > 5000:
                full_text = full_text[:5000] + "..."

            return {
                "url": url,
                "title": title,
                "description": meta_desc,
                "content": full_text,
                "success": True,
            }

        except Exception as e:
            logger.warning(f"Failed to scrape {url}: {e}")
            return {"url": url, "error": str(e), "success": False}

    async def scrape_company_website(self, url: str) -> Dict[str, Any]:
        """Scrape company homepage for about/overview info."""
        result = await self.scrape_url(url)
        if not result.get("success"):
            return result

        # Try to also scrape /about page
        about_url = url.rstrip("/") + "/about"
        about_result = await self.scrape_url(about_url)

        if about_result.get("success"):
            result["about_content"] = about_result.get("content", "")

        return result

    async def extract_company_info_from_wikipedia(self, company_name: str) -> Dict[str, Any]:
        """Get company info from Wikipedia."""
        search_url = f"https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": f"{company_name} company",
            "format": "json",
            "srlimit": 1,
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(search_url, params=params)
                data = response.json()

            search_results = data.get("query", {}).get("search", [])
            if not search_results:
                return {"error": "No Wikipedia article found"}

            page_title = search_results[0]["title"]

            # Fetch the actual summary
            summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{page_title.replace(' ', '_')}"
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(summary_url)
                summary_data = resp.json()

            return {
                "title": summary_data.get("title"),
                "description": summary_data.get("description"),
                "extract": summary_data.get("extract"),
                "url": summary_data.get("content_urls", {}).get("desktop", {}).get("page"),
            }

        except Exception as e:
            logger.error(f"Wikipedia fetch failed for {company_name}: {e}")
            return {"error": str(e)}


_scraper = WebScraper()


@tool
async def scrape_webpage(url: str) -> str:
    """Scrape and extract text content from a web page.

    Args:
        url: The URL to scrape.

    Returns:
        Extracted text content from the page.
    """
    result = await _scraper.scrape_url(url)
    if result.get("success"):
        return f"Title: {result['title']}\n\nContent:\n{result['content']}"
    return f"Failed to scrape {url}: {result.get('error', 'Unknown error')}"


@tool
async def get_wikipedia_info(company_name: str) -> str:
    """Fetch company information from Wikipedia.

    Args:
        company_name: The name of the company.

    Returns:
        Wikipedia summary and description of the company.
    """
    result = await _scraper.extract_company_info_from_wikipedia(company_name)
    if "error" in result:
        return f"No Wikipedia info found for {company_name}"
    return (
        f"Company: {result.get('title')}\n"
        f"Description: {result.get('description')}\n\n"
        f"Overview:\n{result.get('extract')}\n\n"
        f"Source: {result.get('url')}"
    )
