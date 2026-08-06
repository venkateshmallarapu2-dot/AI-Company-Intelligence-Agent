"""
Competitor Intelligence Agent: identifies and analyzes competitors,
comparing products, pricing, market position, and strategies.
"""

import logging
import json
from typing import Any, Dict, List, Optional

from langchain_core.prompts import ChatPromptTemplate

from ..utils.helpers import get_llm
from ..tools.web_search import WebSearchTool
from ..tools.web_scraper import WebScraper

logger = logging.getLogger(__name__)


COMPETITOR_SYSTEM_PROMPT = """You are a competitive intelligence expert with deep expertise in market
analysis, business strategy, and competitive positioning.

When analyzing competitors:
- Identify direct and indirect competitors
- Compare key dimensions: products, pricing, market share, technology, talent, brand
- Highlight competitive advantages and disadvantages
- Identify market gaps and differentiation opportunities
- Assess strategic positioning using frameworks like Porter's Five Forces

Be objective, data-driven, and specific. Provide actionable insights."""


class CompetitorAgent:
    """Agent for competitive intelligence and market positioning analysis."""

    def __init__(self):
        self.llm = get_llm()
        self.web_search = WebSearchTool()
        self.scraper = WebScraper()

    async def analyze_competitors(
        self, company_name: str, industry: str = ""
    ) -> Dict[str, Any]:
        """Run full competitor analysis."""
        logger.info(f"Starting competitor analysis for: {company_name}")

        # Search for competitors
        competitor_names = await self._identify_competitors(company_name, industry)

        # Gather data on each competitor
        competitor_profiles = []
        for name in competitor_names[:5]:  # Limit to top 5
            profile = await self._research_competitor(name, company_name)
            competitor_profiles.append(profile)

        # Build comparison matrix
        comparison = await self._build_comparison(
            company_name, competitor_profiles
        )

        # Generate insights
        insights = await self._generate_competitive_insights(
            company_name, competitor_profiles, comparison
        )

        return {
            "company_name": company_name,
            "competitors": competitor_profiles,
            "comparison_matrix": comparison,
            "insights": insights,
            "market_landscape": await self._analyze_market_landscape(company_name, industry),
        }

    async def _identify_competitors(
        self, company_name: str, industry: str
    ) -> List[str]:
        """Identify main competitors via web search + LLM extraction."""
        search_queries = [
            f"{company_name} main competitors alternatives 2024",
            f"companies competing with {company_name} {industry}",
        ]

        all_snippets = []
        for query in search_queries:
            results = await self.web_search.search(query, num_results=5)
            for r in results:
                all_snippets.append(f"{r.get('title', '')} | {r.get('snippet', '')}")

        context = "\n".join(all_snippets[:10])

        prompt = (
            f"From the following search results about '{company_name}', "
            f"extract the names of its TOP 5 main competitors.\n\n"
            f"Return ONLY a JSON array of company names, like:\n"
            f'["Company A", "Company B", "Company C"]\n\n'
            f"Search Results:\n{context}"
        )

        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            # Extract JSON array from response
            start = content.find("[")
            end = content.rfind("]") + 1
            if start >= 0 and end > start:
                competitors = json.loads(content[start:end])
                return [c for c in competitors if c and c != company_name]
        except Exception as e:
            logger.warning(f"Competitor extraction failed: {e}")

        return []

    async def _research_competitor(
        self, competitor_name: str, target_company: str
    ) -> Dict[str, Any]:
        """Gather quick profile of a competitor."""
        results = await self.web_search.search(
            f"{competitor_name} company overview products market position", num_results=4
        )
        wiki = await self.scraper.extract_company_info_from_wikipedia(competitor_name)

        snippets = "\n".join([r.get("snippet", "") for r in results[:3]])
        wiki_text = wiki.get("extract", "")[:500] if wiki and not wiki.get("error") else ""

        prompt = (
            f"Based on the following information, provide a brief competitor profile for "
            f"'{competitor_name}' compared to '{target_company}'.\n\n"
            f"Format as JSON with keys: name, description, key_products, market_position, "
            f"strengths, weaknesses, pricing_tier (budget/mid/premium).\n\n"
            f"Info:\n{wiki_text}\n{snippets}"
        )

        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.warning(f"Competitor profiling failed for {competitor_name}: {e}")

        return {
            "name": competitor_name,
            "description": snippets[:300],
            "key_products": [],
            "market_position": "Unknown",
            "strengths": [],
            "weaknesses": [],
            "pricing_tier": "Unknown",
        }

    async def _build_comparison(
        self, company_name: str, competitors: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Build a feature comparison matrix."""
        comp_list = json.dumps(competitors, indent=2)

        prompt = (
            f"Create a competitive comparison matrix for '{company_name}' vs its competitors.\n\n"
            f"Competitors Data:\n{comp_list[:4000]}\n\n"
            f"Return JSON with keys:\n"
            f"- dimensions: list of comparison dimensions\n"
            f"- matrix: dict where keys are company names and values are score objects (1-5) per dimension\n"
            f"- winner_per_dimension: dict of dimension to best company\n"
            f"- overall_leader: name of overall market leader"
        )

        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.warning(f"Comparison matrix creation failed: {e}")
        return {}

    async def _generate_competitive_insights(
        self,
        company_name: str,
        competitors: List[Dict[str, Any]],
        comparison: Dict[str, Any],
    ) -> str:
        """Generate strategic competitive insights."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", COMPETITOR_SYSTEM_PROMPT),
            (
                "human",
                "Analyze the competitive landscape for **{company}** based on:\n\n"
                "Competitor Profiles:\n```json\n{competitors}\n```\n\n"
                "Comparison Matrix:\n```json\n{comparison}\n```\n\n"
                "Provide:\n"
                "1. Competitive positioning summary\n"
                "2. Key competitive advantages of {company}\n"
                "3. Competitive threats and vulnerabilities\n"
                "4. Strategic differentiation opportunities\n"
                "5. Market share outlook\n"
                "6. Recommended strategic actions",
            ),
        ])

        chain = prompt | self.llm
        response = await chain.ainvoke({
            "company": company_name,
            "competitors": json.dumps(competitors, indent=2)[:4000],
            "comparison": json.dumps(comparison, indent=2)[:2000],
        })
        return response.content

    async def _analyze_market_landscape(
        self, company_name: str, industry: str
    ) -> str:
        """Get high-level market landscape analysis."""
        results = await self.web_search.search(
            f"{company_name} {industry} market size growth trends 2024", num_results=5
        )
        snippets = "\n".join([r.get("snippet", "") for r in results[:5]])

        prompt = (
            f"Based on the following market data, provide a brief market landscape overview "
            f"for the industry where {company_name} operates:\n\n{snippets}\n\n"
            f"Include: market size, growth rate, key trends, and disruption factors."
        )
        response = await self.llm.ainvoke(prompt)
        return response.content
