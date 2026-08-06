"""
LangGraph orchestration: defines the multi-agent workflow as a directed state graph.
Compatible with LangGraph 1.x.
"""

import logging
from typing import Any, Dict, List, Optional, TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, END

from ..agents.research_agent import ResearchAgent
from ..agents.financial_agent import FinancialAgent
from ..agents.competitor_agent import CompetitorAgent
from ..agents.sentiment_agent import SentimentAgent
from ..agents.report_agent import ReportAgent
from ..rag.vector_store import vector_store
from ..utils.helpers import get_llm

logger = logging.getLogger(__name__)


# ── State ─────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    company_name: str
    analysis_types: List[str]
    include_competitors: bool

    research_data: Optional[Dict[str, Any]]
    financial_data: Optional[Dict[str, Any]]
    competitor_data: Optional[Dict[str, Any]]
    sentiment_data: Optional[Dict[str, Any]]
    rag_context: Optional[str]
    report: Optional[Dict[str, Any]]

    errors: Annotated[List[str], operator.add]
    completed_steps: Annotated[List[str], operator.add]


# ── Nodes ─────────────────────────────────────────────────────────────────────

async def research_node(state: AgentState) -> Dict[str, Any]:
    try:
        agent = ResearchAgent()
        data = await agent.research_company(state["company_name"])
        return {"research_data": data, "completed_steps": ["research"]}
    except Exception as e:
        logger.error(f"Research node failed: {e}")
        return {"research_data": None, "errors": [f"Research failed: {str(e)}"]}


async def financial_node(state: AgentState) -> Dict[str, Any]:
    try:
        agent = FinancialAgent()
        data = await agent.analyze_company(state["company_name"])
        return {"financial_data": data, "completed_steps": ["financial"]}
    except Exception as e:
        logger.error(f"Financial node failed: {e}")
        return {"financial_data": None, "errors": [f"Financial analysis failed: {str(e)}"]}


async def competitor_node(state: AgentState) -> Dict[str, Any]:
    if not state.get("include_competitors", True):
        return {"competitor_data": None, "completed_steps": ["competitor_skipped"]}
    try:
        agent = CompetitorAgent()
        data = await agent.analyze_competitors(state["company_name"])
        return {"competitor_data": data, "completed_steps": ["competitor"]}
    except Exception as e:
        logger.error(f"Competitor node failed: {e}")
        return {"competitor_data": None, "errors": [f"Competitor analysis failed: {str(e)}"]}


async def sentiment_node(state: AgentState) -> Dict[str, Any]:
    try:
        agent = SentimentAgent()
        data = await agent.analyze_sentiment(state["company_name"])
        return {"sentiment_data": data, "completed_steps": ["sentiment"]}
    except Exception as e:
        logger.error(f"Sentiment node failed: {e}")
        return {"sentiment_data": None, "errors": [f"Sentiment analysis failed: {str(e)}"]}


async def rag_retrieval_node(state: AgentState) -> Dict[str, Any]:
    try:
        query = f"Information about {state['company_name']} business strategy financials"
        results = vector_store.similarity_search(
            query, k=5, company_filter=state["company_name"]
        )
        if not results:
            results = vector_store.similarity_search(query, k=3)

        if results:
            context_parts = [
                f"[Source: {r['metadata'].get('source', 'Document')}]\n{r['content']}"
                for r in results
            ]
            rag_context = "\n\n---\n\n".join(context_parts)
        else:
            rag_context = ""

        return {"rag_context": rag_context, "completed_steps": ["rag_retrieval"]}
    except Exception as e:
        logger.error(f"RAG retrieval failed: {e}")
        return {"rag_context": "", "errors": [f"RAG retrieval failed: {str(e)}"]}


async def report_node(state: AgentState) -> Dict[str, Any]:
    try:
        agent = ReportAgent()
        report = await agent.generate_report(
            company_name=state["company_name"],
            research_data=state.get("research_data"),
            financial_data=state.get("financial_data"),
            competitor_data=state.get("competitor_data"),
            sentiment_data=state.get("sentiment_data"),
            rag_context=state.get("rag_context"),
        )
        return {"report": report, "completed_steps": ["report"]}
    except Exception as e:
        logger.error(f"Report node failed: {e}")
        return {"report": None, "errors": [f"Report generation failed: {str(e)}"]}


# ── Graph ─────────────────────────────────────────────────────────────────────

def build_intelligence_graph():
    """Build and compile the multi-agent LangGraph workflow."""
    builder = StateGraph(AgentState)

    builder.add_node("research", research_node)
    builder.add_node("financial", financial_node)
    builder.add_node("competitor", competitor_node)
    builder.add_node("sentiment", sentiment_node)
    builder.add_node("rag_retrieval", rag_retrieval_node)
    builder.add_node("report", report_node)

    builder.set_entry_point("research")
    builder.add_edge("research", "financial")
    builder.add_edge("financial", "competitor")
    builder.add_edge("competitor", "sentiment")
    builder.add_edge("sentiment", "rag_retrieval")
    builder.add_edge("rag_retrieval", "report")
    builder.add_edge("report", END)

    return builder.compile()


# ── Orchestrator ──────────────────────────────────────────────────────────────

class IntelligenceOrchestrator:
    """High-level interface to run the full intelligence pipeline."""

    def __init__(self):
        self.graph = build_intelligence_graph()

    async def run(
        self,
        company_name: str,
        analysis_types: Optional[List[str]] = None,
        include_competitors: bool = True,
    ) -> Dict[str, Any]:
        logger.info(f"Starting intelligence pipeline for: {company_name}")

        initial_state: AgentState = {
            "company_name": company_name,
            "analysis_types": analysis_types or ["general"],
            "include_competitors": include_competitors,
            "research_data": None,
            "financial_data": None,
            "competitor_data": None,
            "sentiment_data": None,
            "rag_context": None,
            "report": None,
            "errors": [],
            "completed_steps": [],
        }

        final_state = await self.graph.ainvoke(initial_state)
        logger.info(
            f"Pipeline complete for {company_name}. "
            f"Steps: {final_state.get('completed_steps', [])}"
        )
        return final_state

    async def run_chat(
        self,
        message: str,
        company_context: Optional[str] = None,
        chat_history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        """Answer a chat question using RAG + LLM."""
        llm = get_llm()

        query = f"{company_context or ''} {message}"
        rag_results = vector_store.similarity_search(query, k=5)
        rag_context = (
            "\n\n".join([r["content"] for r in rag_results])
            if rag_results
            else ""
        )

        history_str = ""
        if chat_history:
            for msg in chat_history[-6:]:
                history_str += f"{msg.get('role', 'user').title()}: {msg.get('content', '')}\n"

        system_prompt = (
            "You are an expert AI business intelligence analyst. "
            "Answer questions about companies accurately using the provided context. "
            "If context is insufficient, use your knowledge but note the limitation. "
            "Be concise, professional, and data-driven."
        )

        prompt = (
            f"{system_prompt}\n\n"
            f"Company Context: {company_context or 'General query'}\n\n"
            f"Relevant Documents:\n"
            f"{rag_context[:3000] if rag_context else 'No documents uploaded yet'}\n\n"
            f"Conversation History:\n{history_str}\n\n"
            f"User: {message}\n\nAssistant:"
        )

        response = await llm.ainvoke(prompt)
        return response.content
