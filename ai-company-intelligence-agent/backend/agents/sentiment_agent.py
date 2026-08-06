"""
Sentiment Analysis Agent: analyzes news and public opinions to determine
company reputation and brand perception.
"""

import logging
import json
import re
from typing import Any, Dict, List, Optional, Tuple

from langchain_core.prompts import ChatPromptTemplate

from ..utils.helpers import get_llm
from ..tools.news_fetcher import NewsFetcher
from ..tools.web_search import WebSearchTool

logger = logging.getLogger(__name__)


SENTIMENT_SYSTEM_PROMPT = """You are an expert in brand analysis and sentiment assessment.
You analyze news coverage, public discourse, and market perception to evaluate company reputation.

Provide:
- Overall sentiment score and classification (positive/negative/neutral)
- Specific positive and negative themes
- Reputation trends over time
- Key reputation drivers
- Risk areas from a PR/reputation perspective

Be balanced, data-driven, and specific. Provide evidence for your assessments."""


class SentimentAgent:
    """Agent for sentiment and reputation analysis."""

    def __init__(self):
        self.llm = get_llm()
        self.news_fetcher = NewsFetcher()
        self.web_search = WebSearchTool()

    async def analyze_sentiment(self, company_name: str) -> Dict[str, Any]:
        """Run complete sentiment analysis pipeline."""
        logger.info(f"Starting sentiment analysis for: {company_name}")

        # Gather news articles
        news_articles = await self.news_fetcher.fetch_company_news(
            company_name, days_back=90, max_articles=30
        )

        # Customer reviews search
        customer_reviews = await self._get_customer_sentiment(company_name)

        # Social/PR search
        pr_results = await self.web_search.search(
            f"{company_name} reputation controversy praise criticism 2024", num_results=8
        )

        # Calculate basic sentiment from article titles
        basic_scores = self._calculate_basic_sentiment(news_articles)

        # LLM-powered deep analysis
        sentiment_analysis = await self._deep_sentiment_analysis(
            company_name, news_articles, customer_reviews, pr_results
        )

        return {
            "company_name": company_name,
            "overall_sentiment": sentiment_analysis.get("overall_sentiment", "neutral"),
            "sentiment_score": sentiment_analysis.get("sentiment_score", 0.0),
            "positive_themes": sentiment_analysis.get("positive_themes", []),
            "negative_themes": sentiment_analysis.get("negative_themes", []),
            "news_sentiment": sentiment_analysis.get("news_sentiment", "neutral"),
            "customer_sentiment": sentiment_analysis.get("customer_sentiment", "neutral"),
            "reputation_risks": sentiment_analysis.get("reputation_risks", []),
            "reputation_drivers": sentiment_analysis.get("reputation_drivers", []),
            "summary": sentiment_analysis.get("summary", ""),
            "articles_analyzed": len(news_articles),
            "basic_scores": basic_scores,
        }

    async def _get_customer_sentiment(self, company_name: str) -> List[Dict[str, str]]:
        """Search for customer reviews and feedback."""
        results = await self.web_search.search(
            f"{company_name} customer reviews feedback Glassdoor G2 Trustpilot 2024",
            num_results=6,
        )
        return [
            {"title": r.get("title", ""), "snippet": r.get("snippet", ""), "url": r.get("url", "")}
            for r in results
        ]

    def _calculate_basic_sentiment(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Keyword-based sentiment scoring as a quick estimate."""
        positive_words = {
            "record", "profit", "growth", "strong", "success", "innovative",
            "breakthrough", "expand", "milestone", "partnership", "award",
            "gain", "revenue", "surge", "best", "launch", "wins",
        }
        negative_words = {
            "loss", "decline", "crisis", "lawsuit", "scandal", "layoff",
            "fail", "drop", "controversy", "investigation", "miss", "cut",
            "resign", "fraud", "hack", "breach", "penalty", "fine",
        }

        pos_count = 0
        neg_count = 0

        for article in articles:
            text = (
                (article.get("title", "") + " " + article.get("description", "")).lower()
            )
            pos_count += sum(1 for w in positive_words if w in text)
            neg_count += sum(1 for w in negative_words if w in text)

        total = pos_count + neg_count
        score = (pos_count - neg_count) / max(total, 1)

        return {
            "positive_count": pos_count,
            "negative_count": neg_count,
            "score": round(score, 3),
            "articles_analyzed": len(articles),
        }

    async def _deep_sentiment_analysis(
        self,
        company_name: str,
        news_articles: List[Dict[str, Any]],
        customer_reviews: List[Dict[str, str]],
        pr_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Use LLM for deep, nuanced sentiment analysis."""
        # Prepare content summaries
        news_summaries = self.news_fetcher.summarize_articles(news_articles[:10])
        review_snippets = "\n".join([
            f"- {r['title']}: {r['snippet']}" for r in customer_reviews[:5]
        ])
        pr_snippets = "\n".join([
            f"- {r.get('title', '')}: {r.get('snippet', '')}" for r in pr_results[:5]
        ])

        prompt = ChatPromptTemplate.from_messages([
            ("system", SENTIMENT_SYSTEM_PROMPT),
            (
                "human",
                "Perform a comprehensive sentiment and reputation analysis for **{company}**.\n\n"
                "### Recent News Coverage:\n{news}\n\n"
                "### Customer & Employee Reviews:\n{reviews}\n\n"
                "### PR & Public Perception:\n{pr}\n\n"
                "Return a JSON object with these keys:\n"
                "- overall_sentiment: 'positive', 'negative', or 'neutral'\n"
                "- sentiment_score: float between -1 (very negative) and 1 (very positive)\n"
                "- positive_themes: list of positive aspects (max 5)\n"
                "- negative_themes: list of negative aspects (max 5)\n"
                "- news_sentiment: 'positive', 'negative', or 'neutral'\n"
                "- customer_sentiment: 'positive', 'negative', or 'neutral'\n"
                "- reputation_risks: list of key reputation risks\n"
                "- reputation_drivers: list of main reputation drivers\n"
                "- summary: 2-3 sentence overview",
            ),
        ])

        chain = prompt | self.llm
        response = await chain.ainvoke({
            "company": company_name,
            "news": news_summaries[:3000],
            "reviews": review_snippets[:2000],
            "pr": pr_snippets[:2000],
        })

        try:
            content = response.content.strip()
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.warning(f"Sentiment JSON parsing failed: {e}")

        return {
            "overall_sentiment": "neutral",
            "sentiment_score": 0.0,
            "positive_themes": [],
            "negative_themes": [],
            "news_sentiment": "neutral",
            "customer_sentiment": "neutral",
            "reputation_risks": [],
            "reputation_drivers": [],
            "summary": response.content[:500],
        }
