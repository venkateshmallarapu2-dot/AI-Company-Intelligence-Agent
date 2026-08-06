"""
Report Generation Agent: synthesizes all analysis data into professional
business intelligence reports with insights and recommendations.
"""

import logging
import json
from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.prompts import ChatPromptTemplate

from ..utils.helpers import get_llm

logger = logging.getLogger(__name__)


REPORT_SYSTEM_PROMPT = """You are a senior business intelligence analyst at a top-tier consulting firm.
You produce professional, executive-level company intelligence reports that are:
- Concise yet comprehensive
- Data-driven with specific evidence
- Actionable with clear recommendations
- Well-structured with logical flow
- Written for C-suite executives and investors

Your reports follow McKinsey/BCG-style structure and quality standards."""


class ReportAgent:
    """Agent for generating comprehensive business intelligence reports."""

    def __init__(self):
        self.llm = get_llm()

    async def generate_report(
        self,
        company_name: str,
        research_data: Optional[Dict[str, Any]] = None,
        financial_data: Optional[Dict[str, Any]] = None,
        competitor_data: Optional[Dict[str, Any]] = None,
        sentiment_data: Optional[Dict[str, Any]] = None,
        rag_context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate a full business intelligence report."""
        logger.info(f"Generating intelligence report for: {company_name}")

        # Generate individual sections
        executive_summary = await self._generate_executive_summary(
            company_name, research_data, financial_data
        )
        swot_analysis = await self._generate_swot(
            company_name, research_data, financial_data, competitor_data, sentiment_data
        )
        market_opportunity = await self._generate_market_opportunity(
            company_name, competitor_data, research_data
        )
        risk_assessment = await self._generate_risk_assessment(
            company_name, financial_data, sentiment_data, competitor_data
        )
        recommendations = await self._generate_recommendations(
            company_name, research_data, financial_data, competitor_data, sentiment_data
        )

        # Assemble full report
        full_report = self._assemble_markdown_report(
            company_name=company_name,
            executive_summary=executive_summary,
            research_data=research_data,
            financial_data=financial_data,
            competitor_data=competitor_data,
            sentiment_data=sentiment_data,
            swot_analysis=swot_analysis,
            market_opportunity=market_opportunity,
            risk_assessment=risk_assessment,
            recommendations=recommendations,
            rag_context=rag_context,
        )

        return {
            "company_name": company_name,
            "generated_at": datetime.utcnow().isoformat(),
            "executive_summary": executive_summary,
            "swot_analysis": swot_analysis,
            "market_opportunity": market_opportunity,
            "risk_assessment": risk_assessment,
            "recommendations": recommendations,
            "full_report_markdown": full_report,
        }

    async def _generate_executive_summary(
        self,
        company_name: str,
        research: Optional[Dict],
        financial: Optional[Dict],
    ) -> str:
        prompt = (
            f"Write a concise executive summary (150-200 words) for a business intelligence "
            f"report on **{company_name}**.\n\n"
            f"Company Research:\n{json.dumps(research, indent=2)[:3000] if research else 'Not available'}\n\n"
            f"Financial Data:\n{json.dumps(financial.get('metrics', {}), indent=2) if financial else 'Not available'}\n\n"
            f"Cover: what the company does, its current market position, financial standing, "
            f"and the key finding of this report."
        )
        response = await self.llm.ainvoke(prompt)
        return response.content

    async def _generate_swot(
        self,
        company_name: str,
        research: Optional[Dict],
        financial: Optional[Dict],
        competitor: Optional[Dict],
        sentiment: Optional[Dict],
    ) -> Dict[str, List[str]]:
        """Generate SWOT analysis."""
        context = self._build_combined_context(research, financial, competitor, sentiment)

        prompt = (
            f"Perform a SWOT analysis for **{company_name}** based on:\n\n{context[:6000]}\n\n"
            f"Return valid JSON with keys: strengths (list), weaknesses (list), "
            f"opportunities (list), threats (list). "
            f"Each list should contain 4-5 specific, evidence-based items."
        )

        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.warning(f"SWOT JSON parsing failed: {e}")

        return {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []}

    async def _generate_market_opportunity(
        self,
        company_name: str,
        competitor: Optional[Dict],
        research: Optional[Dict],
    ) -> str:
        context = json.dumps(competitor or {}, indent=2)[:3000]
        prompt = (
            f"Analyze market opportunities for **{company_name}** based on:\n\n"
            f"Market Context:\n{context}\n\n"
            f"Cover: TAM/SAM assessment, underserved segments, geographic expansion, "
            f"product gaps, partnership opportunities, and emerging trends (200-300 words)."
        )
        response = await self.llm.ainvoke(prompt)
        return response.content

    async def _generate_risk_assessment(
        self,
        company_name: str,
        financial: Optional[Dict],
        sentiment: Optional[Dict],
        competitor: Optional[Dict],
    ) -> str:
        risks_data = {
            "financial_risks": financial.get("analysis", "")[:500] if financial else "",
            "reputation_risks": sentiment.get("reputation_risks", []) if sentiment else [],
            "competitive_risks": competitor.get("insights", "")[:500] if competitor else "",
        }
        prompt = (
            f"Assess risks for **{company_name}** based on:\n{json.dumps(risks_data, indent=2)}\n\n"
            f"Cover: financial risks, market/competitive risks, regulatory risks, "
            f"operational risks, and reputational risks. Rate each as High/Medium/Low (200-250 words)."
        )
        response = await self.llm.ainvoke(prompt)
        return response.content

    async def _generate_recommendations(
        self,
        company_name: str,
        research: Optional[Dict],
        financial: Optional[Dict],
        competitor: Optional[Dict],
        sentiment: Optional[Dict],
    ) -> List[str]:
        context = self._build_combined_context(research, financial, competitor, sentiment)
        prompt = (
            f"Based on the full intelligence analysis for **{company_name}**:\n\n{context[:5000]}\n\n"
            f"Provide 6 specific, prioritized strategic recommendations.\n"
            f"Return as a JSON array of strings. Each recommendation should be action-oriented "
            f"and include a brief rationale."
        )
        try:
            response = await self.llm.ainvoke(prompt)
            content = response.content.strip()
            start = content.find("[")
            end = content.rfind("]") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except Exception as e:
            logger.warning(f"Recommendations parsing failed: {e}")
        return []

    def _build_combined_context(
        self,
        research: Optional[Dict],
        financial: Optional[Dict],
        competitor: Optional[Dict],
        sentiment: Optional[Dict],
    ) -> str:
        parts = []
        if research:
            parts.append(f"Research Summary:\n{research.get('summary', '')[:1000]}")
        if financial:
            parts.append(f"Financial Metrics:\n{json.dumps(financial.get('metrics', {}), indent=2)}")
        if competitor:
            parts.append(f"Competitive Insights:\n{competitor.get('insights', '')[:800]}")
        if sentiment:
            parts.append(
                f"Sentiment: {sentiment.get('overall_sentiment')} (score: {sentiment.get('sentiment_score')})\n"
                f"Positive: {', '.join(sentiment.get('positive_themes', [])[:3])}\n"
                f"Negative: {', '.join(sentiment.get('negative_themes', [])[:3])}"
            )
        return "\n\n".join(parts)

    def _assemble_markdown_report(
        self,
        company_name: str,
        executive_summary: str,
        research_data: Optional[Dict],
        financial_data: Optional[Dict],
        competitor_data: Optional[Dict],
        sentiment_data: Optional[Dict],
        swot_analysis: Dict,
        market_opportunity: str,
        risk_assessment: str,
        recommendations: List[str],
        rag_context: Optional[str],
    ) -> str:
        """Assemble all sections into a Markdown report."""
        now = datetime.utcnow().strftime("%B %d, %Y")
        ticker = financial_data.get("ticker", "N/A") if financial_data else "N/A"
        metrics = financial_data.get("metrics", {}) if financial_data else {}

        report = f"""# Business Intelligence Report: {company_name}
**Generated:** {now} | **Ticker:** {ticker}

---

## Executive Summary

{executive_summary}

---

## Company Overview
"""
        if research_data and research_data.get("summary"):
            report += f"\n{research_data['summary'][:1500]}\n"

        report += f"""
---

## Financial Analysis
"""
        if metrics:
            report += "\n| Metric | Value |\n|--------|-------|\n"
            for key, value in metrics.items():
                if value:
                    report += f"| {key.replace('_', ' ').title()} | {value} |\n"

        if financial_data and financial_data.get("analysis"):
            report += f"\n{financial_data['analysis'][:1500]}\n"

        report += f"""
---

## Competitive Intelligence
"""
        if competitor_data:
            if competitor_data.get("competitors"):
                report += "\n**Key Competitors:**\n"
                for comp in competitor_data["competitors"][:5]:
                    name = comp.get("name", "Unknown")
                    position = comp.get("market_position", "")
                    report += f"- **{name}**: {position}\n"

            if competitor_data.get("market_landscape"):
                report += f"\n**Market Landscape:**\n{competitor_data['market_landscape'][:800]}\n"

        report += f"""
---

## Sentiment & Reputation Analysis

"""
        if sentiment_data:
            score = sentiment_data.get("sentiment_score", 0)
            overall = sentiment_data.get("overall_sentiment", "neutral")
            report += f"**Overall Sentiment:** {overall.title()} (Score: {score:.2f})\n\n"

            if sentiment_data.get("positive_themes"):
                report += "**Positive Themes:**\n"
                for t in sentiment_data["positive_themes"]:
                    report += f"- {t}\n"

            if sentiment_data.get("negative_themes"):
                report += "\n**Negative Themes:**\n"
                for t in sentiment_data["negative_themes"]:
                    report += f"- {t}\n"

            if sentiment_data.get("summary"):
                report += f"\n{sentiment_data['summary']}\n"

        report += f"""
---

## SWOT Analysis

| **Strengths** | **Weaknesses** |
|---|---|
"""
        strengths = swot_analysis.get("strengths", [])
        weaknesses = swot_analysis.get("weaknesses", [])
        opportunities = swot_analysis.get("opportunities", [])
        threats = swot_analysis.get("threats", [])

        max_len = max(len(strengths), len(weaknesses), 1)
        for i in range(max_len):
            s = f"✅ {strengths[i]}" if i < len(strengths) else ""
            w = f"⚠️ {weaknesses[i]}" if i < len(weaknesses) else ""
            report += f"| {s} | {w} |\n"

        report += "\n| **Opportunities** | **Threats** |\n|---|---|\n"
        max_len = max(len(opportunities), len(threats), 1)
        for i in range(max_len):
            o = f"🚀 {opportunities[i]}" if i < len(opportunities) else ""
            t = f"🔴 {threats[i]}" if i < len(threats) else ""
            report += f"| {o} | {t} |\n"

        report += f"""
---

## Market Opportunity Analysis

{market_opportunity}

---

## Risk Assessment

{risk_assessment}

---

## Strategic Recommendations

"""
        for i, rec in enumerate(recommendations, 1):
            report += f"{i}. {rec}\n\n"

        if rag_context:
            report += f"""
---

## Document Intelligence
*Based on uploaded company documents:*

{rag_context[:1000]}
"""

        report += f"""
---

*This report was generated by the AI Company Intelligence Agent. Data is sourced from public web sources, financial APIs, and uploaded documents. Always verify critical information with primary sources before making business decisions.*
"""
        return report
