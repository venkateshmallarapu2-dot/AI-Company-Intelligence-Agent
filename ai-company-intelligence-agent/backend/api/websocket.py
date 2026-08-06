"""
WebSocket endpoint for real-time streaming of analysis progress updates.
"""

import asyncio
import json
import logging
import uuid
from typing import Dict, Set

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages active WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected: {session_id}")

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)
        logger.info(f"WebSocket disconnected: {session_id}")

    async def send_json(self, session_id: str, data: dict):
        ws = self.active_connections.get(session_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception as e:
                logger.warning(f"Failed to send to {session_id}: {e}")
                self.disconnect(session_id)

    async def broadcast(self, data: dict):
        for session_id in list(self.active_connections):
            await self.send_json(session_id, data)


manager = ConnectionManager()


async def websocket_analysis_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint that streams analysis progress updates.

    Message protocol:
    - Client sends: {"company_name": "Tesla", "analysis_types": ["general"]}
    - Server sends: {"event": "progress", "step": "research", "status": "running"}
    - Server sends: {"event": "result", "step": "research", "data": {...}}
    - Server sends: {"event": "complete", "data": {...}}
    - Server sends: {"event": "error", "message": "..."}
    """
    await manager.connect(websocket, session_id)

    try:
        while True:
            raw = await websocket.receive_text()
            request = json.loads(raw)

            company_name = request.get("company_name", "")
            if not company_name:
                await manager.send_json(session_id, {
                    "event": "error",
                    "message": "company_name is required",
                })
                continue

            # Stream analysis progress
            await stream_analysis(session_id, company_name, request)

    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        logger.error(f"WebSocket error for {session_id}: {e}")
        await manager.send_json(session_id, {"event": "error", "message": str(e)})
        manager.disconnect(session_id)


async def stream_analysis(session_id: str, company_name: str, request: dict):
    """Stream the multi-agent analysis with progress updates."""
    from ..agents.research_agent import ResearchAgent
    from ..agents.financial_agent import FinancialAgent
    from ..agents.competitor_agent import CompetitorAgent
    from ..agents.sentiment_agent import SentimentAgent
    from ..agents.report_agent import ReportAgent
    from ..rag.vector_store import vector_store

    analysis_results = {}

    steps = [
        ("research", "Gathering company information...", ResearchAgent, "research_company", [company_name]),
        ("financial", "Analyzing financial data...", FinancialAgent, "analyze_company", [company_name]),
        ("competitor", "Researching competitors...", CompetitorAgent, "analyze_competitors", [company_name]),
        ("sentiment", "Analyzing sentiment & reputation...", SentimentAgent, "analyze_sentiment", [company_name]),
    ]

    for step_id, message, agent_class, method, args in steps:
        # Notify start
        await manager.send_json(session_id, {
            "event": "progress",
            "step": step_id,
            "status": "running",
            "message": message,
        })

        try:
            agent = agent_class()
            method_fn = getattr(agent, method)
            result = await method_fn(*args)
            analysis_results[step_id] = result

            await manager.send_json(session_id, {
                "event": "result",
                "step": step_id,
                "status": "completed",
                "data": result,
            })

        except Exception as e:
            logger.error(f"Step {step_id} failed: {e}")
            await manager.send_json(session_id, {
                "event": "result",
                "step": step_id,
                "status": "error",
                "error": str(e),
            })

    # Generate final report
    await manager.send_json(session_id, {
        "event": "progress",
        "step": "report",
        "status": "running",
        "message": "Generating intelligence report...",
    })

    try:
        # RAG context
        rag_results = vector_store.similarity_search(
            f"information about {company_name}", k=3
        )
        rag_context = "\n\n".join([r["content"] for r in rag_results]) if rag_results else ""

        report_agent = ReportAgent()
        report = await report_agent.generate_report(
            company_name=company_name,
            research_data=analysis_results.get("research"),
            financial_data=analysis_results.get("financial"),
            competitor_data=analysis_results.get("competitor"),
            sentiment_data=analysis_results.get("sentiment"),
            rag_context=rag_context,
        )

        await manager.send_json(session_id, {
            "event": "complete",
            "step": "report",
            "status": "completed",
            "data": {**analysis_results, "report": report},
        })

    except Exception as e:
        await manager.send_json(session_id, {
            "event": "error",
            "message": f"Report generation failed: {str(e)}",
        })
