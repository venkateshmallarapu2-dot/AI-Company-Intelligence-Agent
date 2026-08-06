"""
Financial Analysis Agent: analyzes revenue, market cap, growth, funding,
and financial performance using financial data APIs and LLM reasoning.
"""

import logging
import json
from typing import Any, Dict, List, Optional

from langchain_core.prompts import ChatPromptTemplate

from ..utils.helpers import get_llm
from ..tools.web_search import WebSearchTool
from ..tools.financial_data import FinancialDataTool

logger = logging.getLogger(__name__)


FINANCIAL_SYSTEM_PROMPT = """You are an expert financial analyst specializing in company valuation,
financial performance analysis, and investment research.

Analyze financial data objectively and provide:
- Revenue and profitability analysis
- Growth rate assessment
- Market position and valuation metrics
- Financial health indicators
- Investment risks and opportunities
- Comparison with industry benchmarks

Always present data in clear, professional language. Highlight key trends and anomalies.
For private companies or when data is limited, clearly note what could not be verified."""


class FinancialAgent:
    """Agent for deep financial analysis of companies."""

    def __init__(self):
        self.llm = get_llm()
        self.financial_tool = FinancialDataTool()
        self.web_search = WebSearchTool()

    async def analyze_company(
        self, company_name: str, ticker_symbol: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run full financial analysis."""
        logger.info(f"Starting financial analysis for: {company_name}")

        # Attempt to infer ticker if not provided
        if not ticker_symbol:
            ticker_symbol = await self._find_ticker(company_name)

        # Gather financial data
        financial_data = {}
        if ticker_symbol:
            overview = await self.financial_tool.get_company_overview(ticker_symbol)
            quote = await self.financial_tool.get_stock_quote(ticker_symbol)
            income = await self.financial_tool.get_income_statement(ticker_symbol)
            financial_data = {"overview": overview, "quote": quote, "income": income}

        # Web search for financial news
        search_results = await self.web_search.search_financials(company_name)

        # Generate analysis
        analysis = await self._generate_analysis(
            company_name, ticker_symbol, financial_data, search_results
        )

        return {
            "company_name": company_name,
            "ticker": ticker_symbol,
            "financial_data": financial_data,
            "analysis": analysis,
            "metrics": self._extract_key_metrics(financial_data),
        }

    async def _find_ticker(self, company_name: str) -> Optional[str]:
        """Try to find the stock ticker for a company via search."""
        try:
            results = await self.web_search.search(
                f"{company_name} stock ticker symbol NYSE NASDAQ", num_results=3
            )
            if not results:
                return None

            # Ask LLM to extract ticker from search snippets
            snippets = "\n".join(
                [f"- {r.get('title', '')} | {r.get('snippet', '')}" for r in results[:3]]
            )
            prompt = (
                f"From the following search results, what is the stock ticker symbol for "
                f"'{company_name}'? Reply with ONLY the ticker symbol (e.g., AAPL), "
                f"or 'UNKNOWN' if it cannot be determined.\n\n{snippets}"
            )
            response = await self.llm.ainvoke(prompt)
            ticker = response.content.strip().upper()
            return None if ticker in ("UNKNOWN", "N/A", "") else ticker
        except Exception as e:
            logger.warning(f"Ticker lookup failed for {company_name}: {e}")
            return None

    def _extract_key_metrics(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key metrics into a clean dictionary."""
        overview = financial_data.get("overview", {})
        quote = financial_data.get("quote", {})
        income = financial_data.get("income", {})

        if not overview or overview.get("error"):
            return {}

        return {
            "market_cap": overview.get("market_cap"),
            "pe_ratio": overview.get("pe_ratio"),
            "revenue_ttm": overview.get("revenue_ttm"),
            "profit_margin": overview.get("profit_margin"),
            "quarterly_revenue_growth": overview.get("quarterly_revenue_growth"),
            "debt_to_equity": overview.get("debt_to_equity"),
            "current_price": quote.get("current_price"),
            "change_percent": quote.get("change_percent"),
            "52_week_high": overview.get("52_week_high"),
            "52_week_low": overview.get("52_week_low"),
            "analyst_target_price": overview.get("analyst_target_price"),
            "latest_revenue": income.get("total_revenue"),
            "latest_net_income": income.get("net_income"),
            "latest_gross_profit": income.get("gross_profit"),
            "r_and_d_spend": income.get("research_and_development"),
        }

    async def _generate_analysis(
        self,
        company_name: str,
        ticker: Optional[str],
        financial_data: Dict[str, Any],
        search_results: List[Dict[str, Any]],
    ) -> str:
        """Generate LLM-powered financial analysis."""
        data_summary = json.dumps(financial_data, indent=2) if financial_data else "No API data available"
        search_context = "\n".join(
            [f"- {r.get('title', '')} | {r.get('snippet', '')}" for r in search_results[:5]]
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", FINANCIAL_SYSTEM_PROMPT),
            (
                "human",
                "Conduct a comprehensive financial analysis for **{company}** (Ticker: {ticker}).\n\n"
                "Financial Data:\n```json\n{data}\n```\n\n"
                "Additional Context (Web):\n{context}\n\n"
                "Provide:\n"
                "1. Revenue and profitability assessment\n"
                "2. Growth trajectory and trends\n"
                "3. Financial health (debt, liquidity, margins)\n"
                "4. Valuation assessment (P/E, market cap relative to revenue)\n"
                "5. Key financial risks\n"
                "6. Investment outlook summary",
            ),
        ])

        chain = prompt | self.llm
        response = await chain.ainvoke({
            "company": company_name,
            "ticker": ticker or "N/A",
            "data": data_summary[:5000],
            "context": search_context,
        })
        return response.content
