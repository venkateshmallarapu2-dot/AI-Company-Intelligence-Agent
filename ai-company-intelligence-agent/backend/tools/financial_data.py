"""
Financial data tool using Alpha Vantage and Finnhub APIs.
"""

import httpx
import logging
import json
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from ..config import settings

logger = logging.getLogger(__name__)


class FinancialDataTool:
    """Fetch financial data for publicly traded companies."""

    def __init__(self):
        self.alpha_vantage_key = settings.ALPHA_VANTAGE_KEY
        self.finnhub_key = settings.FINNHUB_API_KEY
        self.av_base = "https://www.alphavantage.co/query"
        self.fh_base = "https://finnhub.io/api/v1"

    async def get_company_overview(self, symbol: str) -> Dict[str, Any]:
        """Get company fundamentals from Alpha Vantage."""
        if not self.alpha_vantage_key:
            return {"error": "Alpha Vantage API key not configured"}

        params = {
            "function": "OVERVIEW",
            "symbol": symbol.upper(),
            "apikey": self.alpha_vantage_key,
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(self.av_base, params=params)
                response.raise_for_status()
                data = response.json()

            if "Symbol" not in data:
                return {"error": f"No data found for symbol {symbol}"}

            return {
                "symbol": data.get("Symbol"),
                "name": data.get("Name"),
                "description": data.get("Description"),
                "sector": data.get("Sector"),
                "industry": data.get("Industry"),
                "market_cap": data.get("MarketCapitalization"),
                "pe_ratio": data.get("PERatio"),
                "eps": data.get("EPS"),
                "revenue_ttm": data.get("RevenueTTM"),
                "profit_margin": data.get("ProfitMargin"),
                "operating_margin": data.get("OperatingMarginTTM"),
                "return_on_equity": data.get("ReturnOnEquityTTM"),
                "revenue_per_share": data.get("RevenuePerShareTTM"),
                "quarterly_revenue_growth": data.get("QuarterlyRevenueGrowthYOY"),
                "gross_profit_ttm": data.get("GrossProfitTTM"),
                "diluted_eps_ttm": data.get("DilutedEPSTTM"),
                "debt_to_equity": data.get("DebtToEquityRatio"),
                "current_ratio": data.get("CurrentRatio"),
                "book_value": data.get("BookValue"),
                "dividend_yield": data.get("DividendYield"),
                "52_week_high": data.get("52WeekHigh"),
                "52_week_low": data.get("52WeekLow"),
                "analyst_target_price": data.get("AnalystTargetPrice"),
            }

        except Exception as e:
            logger.error(f"Alpha Vantage overview failed for {symbol}: {e}")
            return {"error": str(e)}

    async def get_stock_quote(self, symbol: str) -> Dict[str, Any]:
        """Get real-time stock quote."""
        if self.finnhub_key:
            return await self._finnhub_quote(symbol)
        elif self.alpha_vantage_key:
            return await self._av_quote(symbol)
        return {"error": "No financial API keys configured"}

    async def _finnhub_quote(self, symbol: str) -> Dict[str, Any]:
        """Get quote from Finnhub."""
        params = {"symbol": symbol.upper(), "token": self.finnhub_key}

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(f"{self.fh_base}/quote", params=params)
                response.raise_for_status()
                data = response.json()

            return {
                "symbol": symbol.upper(),
                "current_price": data.get("c"),
                "change": data.get("d"),
                "change_percent": data.get("dp"),
                "high": data.get("h"),
                "low": data.get("l"),
                "open": data.get("o"),
                "previous_close": data.get("pc"),
            }
        except Exception as e:
            logger.error(f"Finnhub quote failed: {e}")
            return {"error": str(e)}

    async def _av_quote(self, symbol: str) -> Dict[str, Any]:
        """Get quote from Alpha Vantage."""
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol.upper(),
            "apikey": self.alpha_vantage_key,
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(self.av_base, params=params)
                response.raise_for_status()
                data = response.json().get("Global Quote", {})

            return {
                "symbol": data.get("01. symbol"),
                "current_price": data.get("05. price"),
                "change": data.get("09. change"),
                "change_percent": data.get("10. change percent"),
                "high": data.get("03. high"),
                "low": data.get("04. low"),
                "open": data.get("02. open"),
                "previous_close": data.get("08. previous close"),
                "volume": data.get("06. volume"),
            }
        except Exception as e:
            logger.error(f"Alpha Vantage quote failed: {e}")
            return {"error": str(e)}

    async def get_income_statement(self, symbol: str) -> Dict[str, Any]:
        """Get income statement data."""
        if not self.alpha_vantage_key:
            return {"error": "Alpha Vantage API key not configured"}

        params = {
            "function": "INCOME_STATEMENT",
            "symbol": symbol.upper(),
            "apikey": self.alpha_vantage_key,
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(self.av_base, params=params)
                response.raise_for_status()
                data = response.json()

            annual_reports = data.get("annualReports", [])
            if not annual_reports:
                return {"error": "No income statement data found"}

            latest = annual_reports[0]
            return {
                "fiscal_year": latest.get("fiscalDateEnding"),
                "total_revenue": latest.get("totalRevenue"),
                "gross_profit": latest.get("grossProfit"),
                "operating_income": latest.get("operatingIncome"),
                "net_income": latest.get("netIncome"),
                "ebitda": latest.get("ebitda"),
                "research_and_development": latest.get("researchAndDevelopment"),
            }
        except Exception as e:
            logger.error(f"Income statement fetch failed: {e}")
            return {"error": str(e)}


_financial_tool = FinancialDataTool()


@tool
async def get_financial_data(ticker_symbol: str) -> str:
    """Fetch comprehensive financial data for a publicly traded company.

    Args:
        ticker_symbol: Stock ticker symbol (e.g., AAPL, MSFT, TSLA).

    Returns:
        JSON string with financial metrics including revenue, market cap, PE ratio, etc.
    """
    overview = await _financial_tool.get_company_overview(ticker_symbol)
    quote = await _financial_tool.get_stock_quote(ticker_symbol)
    income = await _financial_tool.get_income_statement(ticker_symbol)

    result = {
        "overview": overview,
        "quote": quote,
        "income_statement": income,
    }
    return json.dumps(result, indent=2)


@tool
async def get_stock_price(ticker_symbol: str) -> str:
    """Get current stock price and basic market data.

    Args:
        ticker_symbol: Stock ticker symbol.

    Returns:
        JSON string with current price, change, and volume.
    """
    quote = await _financial_tool.get_stock_quote(ticker_symbol)
    return json.dumps(quote, indent=2)
