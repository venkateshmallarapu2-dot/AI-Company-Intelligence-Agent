"""
Research Agent: gathers comprehensive company information from web sources,
Wikipedia, and news APIs. Returns structured company profiles.
"""

import logging
import json
from typing import Any, Dict, List, Optional

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from ..utils.helpers import get_llm
from ..tools.web_search import WebSearchTool
from ..tools.news_fetcher import NewsFetcher
from ..tools.web_scraper import WebScraper

logger = logging.getLogger(__name__)


RESEARCH_SYSTEM_PROMPT = """You are an expert business research analyst specializing in company intelligence.
Your job is to gather, verify, and synthesize information about companies from multiple sources.

When researching a company, focus on:
1. Company overview (founding, mission, business model)
2. Products and services offered
3. Key leadership and organizational structure
4. Recent news and developments
5. Market position and geographic presence
6. Business strategy and direction

Provide accurate, factual information. Cite your sources.
If you cannot find specific information, clearly state that.
Format your response in a structured, professional manner."""


class ResearchAgent:
    """Autonomous research agent that gathers company intelligence."""

    def __init__(self):
        self.llm = get_llm()
        self.web_search = WebSearchTool()
        self.news_fetcher = NewsFetcher()
        self.scraper = WebScraper()

    async def research_company(self, company_name: str) -> Dict[str, Any]:
        """Run full research pipeline on a company."""
        logger.info(f"Starting research for: {company_name}")

        # Gather data concurrently
        search_results = await self._gather_search_data(company_name)
        wiki_info = await self.scraper.extract_company_info_from_wikipedia(company_name)
        news_articles = await self.news_fetcher.fetch_company_news(company_name, days_back=30)

        # Build context for the LLM
        context = self._build_context(company_name, search_results, wiki_info, news_articles)

        # Generate structured summary via LLM
        summary = await self._generate_summary(company_name, context)

        return {
            "company_name": company_name,
            "summary": summary,
            "wiki_info": wiki_info,
            "recent_news": news_articles[:5],
            "search_results": search_results[:5],
            "sources": self._extract_sources(search_results, wiki_info, news_articles),
        }

    async def _gather_search_data(self, company_name: str) -> List[Dict[str, Any]]:
        """Run multiple targeted searches."""
        queries = [
            f"{company_name} company overview business model",
            f"{company_name} products services revenue 2024",
            f"{company_name} headquarters founded CEO leadership",
        ]

        all_results: List[Dict[str, Any]] = []
        for query in queries:
            results = await self.web_search.search(query, num_results=5)
            all_results.extend(results)

        # Deduplicate by URL
        seen_urls = set()
        unique_results = []
        for r in all_results:
            if r.get("url") not in seen_urls:
                seen_urls.add(r.get("url"))
                unique_results.append(r)

        return unique_results

    def _build_context(
        self,
        company_name: str,
        search_results: List[Dict[str, Any]],
        wiki_info: Dict[str, Any],
        news_articles: List[Dict[str, Any]],
    ) -> str:
        """Assemble gathered data into a context string."""
        parts = [f"## Research Data for: {company_name}\n"]

        if wiki_info and not wiki_info.get("error"):
            parts.append(
                f"### Wikipedia\n{wiki_info.get('extract', ''[:1500])}\n"
            )

        if search_results:
            parts.append("### Web Search Results")
            for r in search_results[:8]:
                parts.append(
                    f"- **{r.get('title', '')}**\n  {r.get('snippet', '')}\n  URL: {r.get('url', '')}"
                )

        if news_articles:
            parts.append("\n### Recent News")
            for article in news_articles[:5]:
                parts.append(
                    f"- [{article.get('source', '')}] {article.get('title', '')} "
                    f"({article.get('published_at', '')[:10]})\n"
                    f"  {article.get('description', '')}"
                )

        return "\n\n".join(parts)

    async def _generate_summary(self, company_name: str, context: str) -> str:
        """Use LLM to synthesize a professional company summary."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", RESEARCH_SYSTEM_PROMPT),
            (
                "human",
                "Based on the following research data, provide a comprehensive company profile "
                "for **{company_name}**.\n\nInclude:\n"
                "1. Company overview and history\n"
                "2. Core business and revenue streams\n"
                "3. Key products/services\n"
                "4. Market position\n"
                "5. Recent developments\n"
                "6. Key leadership\n\n"
                "Research Data:\n{context}",
            ),
        ])

        chain = prompt | self.llm
        response = await chain.ainvoke(
            {"company_name": company_name, "context": context[:8000]}
        )
        return response.content

    def _extract_sources(
        self,
        search_results: List[Dict[str, Any]],
        wiki_info: Dict[str, Any],
        news_articles: List[Dict[str, Any]],
    ) -> List[Dict[str, str]]:
        """Compile a list of sources used."""
        sources = []

        if wiki_info and wiki_info.get("url"):
            sources.append({"name": "Wikipedia", "url": wiki_info["url"]})

        for r in search_results[:5]:
            if r.get("url"):
                sources.append({"name": r.get("title", r["url"]), "url": r["url"]})

        for article in news_articles[:3]:
            if article.get("url"):
                sources.append(
                    {"name": f"[News] {article.get('title', '')}", "url": article["url"]}
                )

        return sources
