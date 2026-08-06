"""
FastAPI route definitions for all REST endpoints.
"""

import os
import uuid
import logging
import asyncio
from typing import List, Optional
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse, JSONResponse

from ..models.schemas import (
    CompanyQuery,
    ChatRequest,
    ChatResponse,
    DocumentUploadResponse,
    CompanyAnalysisResponse,
    ReportRequest,
    ReportResponse,
    CompanyProfile,
    FinancialMetrics,
    CompetitorInfo,
    SentimentAnalysis,
    SWOTAnalysis,
)
from ..graph.intelligence_graph import IntelligenceOrchestrator
from ..rag.document_processor import DocumentProcessor
from ..rag.vector_store import vector_store
from ..config import settings

logger = logging.getLogger(__name__)
router = APIRouter()
orchestrator = IntelligenceOrchestrator()
doc_processor = DocumentProcessor(
    chunk_size=settings.CHUNK_SIZE,
    chunk_overlap=settings.CHUNK_OVERLAP,
)


# ── Health ──────────────────────────────────────────────────────────────────

@router.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "vector_store": settings.VECTOR_STORE_TYPE,
        "llm_provider": settings.LLM_PROVIDER,
        "documents_indexed": vector_store.get_document_count(),
    }


# ── Analysis ────────────────────────────────────────────────────────────────

@router.post("/analyze", tags=["Analysis"])
async def analyze_company(query: CompanyQuery):
    """
    Run the full multi-agent intelligence pipeline on a company.
    This is the main analysis endpoint that orchestrates all agents.
    """
    logger.info(f"Analysis request: {query.company_name}")

    try:
        result = await orchestrator.run(
            company_name=query.company_name,
            analysis_types=[t.value for t in query.analysis_types],
            include_competitors=query.include_competitors,
        )

        return {
            "company_name": query.company_name,
            "status": "completed",
            "completed_steps": result.get("completed_steps", []),
            "errors": result.get("errors", []),
            "research": result.get("research_data"),
            "financial": result.get("financial_data"),
            "competitor": result.get("competitor_data"),
            "sentiment": result.get("sentiment_data"),
            "report": result.get("report"),
        }

    except Exception as e:
        logger.error(f"Analysis failed for {query.company_name}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analyze/quick/{company_name}", tags=["Analysis"])
async def quick_analyze(
    company_name: str,
    include_competitors: bool = Query(default=True),
):
    """Quick analysis endpoint for a single company (GET method for convenience)."""
    query = CompanyQuery(
        company_name=company_name,
        include_competitors=include_competitors,
    )
    return await analyze_company(query)


# ── Chat ────────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Chat with the AI agent about any company.
    Supports context-aware Q&A using RAG over uploaded documents.
    """
    session_id = request.session_id or str(uuid.uuid4())

    try:
        history = [{"role": m.role, "content": m.content} for m in (request.history or [])]

        response_text = await orchestrator.run_chat(
            message=request.message,
            company_context=request.company_context,
            chat_history=history,
        )

        return ChatResponse(
            response=response_text,
            session_id=session_id,
            sources=[],
            metadata={"company_context": request.company_context},
        )

    except Exception as e:
        logger.error(f"Chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ── Document Upload ──────────────────────────────────────────────────────────

@router.post("/documents/upload", response_model=DocumentUploadResponse, tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    company_name: Optional[str] = Form(default=None),
    document_type: Optional[str] = Form(default=None),
):
    """
    Upload a company document (PDF, DOCX, TXT, CSV, XLSX).
    The document is processed, chunked, embedded, and stored in the vector database.
    """
    # Validate extension
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {settings.ALLOWED_EXTENSIONS}",
        )

    # Check file size
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > settings.MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large: {size_mb:.1f}MB. Maximum: {settings.MAX_FILE_SIZE_MB}MB",
        )

    # Save to disk
    doc_id = str(uuid.uuid4())
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = upload_dir / f"{doc_id}{ext}"

    with open(save_path, "wb") as f:
        f.write(contents)

    # Process into chunks
    try:
        chunks = doc_processor.process_file(
            str(save_path),
            company_name=company_name,
            document_type=document_type,
        )

        if not chunks:
            raise HTTPException(status_code=422, detail="No text could be extracted from the document.")

        # Store in vector DB
        count = vector_store.add_chunks(chunks)

        return DocumentUploadResponse(
            document_id=doc_id,
            filename=file.filename,
            status="processed",
            chunks_created=count,
            message=f"Successfully processed {count} chunks and indexed in {settings.VECTOR_STORE_TYPE}",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document processing failed: {e}", exc_info=True)
        # Clean up
        if save_path.exists():
            os.remove(save_path)
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/documents/search", tags=["Documents"])
async def search_documents(
    query: str = Query(..., description="Search query"),
    company_name: Optional[str] = Query(default=None),
    k: int = Query(default=5, ge=1, le=20),
):
    """Search the indexed documents using semantic similarity."""
    try:
        results = vector_store.similarity_search(
            query=query,
            k=k,
            company_filter=company_name,
        )
        return {
            "query": query,
            "results": results,
            "count": len(results),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/stats", tags=["Documents"])
async def get_document_stats():
    """Get statistics about indexed documents."""
    return {
        "total_chunks": vector_store.get_document_count(),
        "vector_store_type": settings.VECTOR_STORE_TYPE,
    }


# ── Reports ──────────────────────────────────────────────────────────────────

@router.post("/reports/generate", tags=["Reports"])
async def generate_report(request: ReportRequest):
    """Generate a formatted business intelligence report from analysis data."""
    from ..agents.report_agent import ReportAgent

    try:
        agent = ReportAgent()
        report = await agent.generate_report(
            company_name=request.company_name,
            research_data=request.analysis_data.get("research"),
            financial_data=request.analysis_data.get("financial"),
            competitor_data=request.analysis_data.get("competitor"),
            sentiment_data=request.analysis_data.get("sentiment"),
        )

        return {
            "report_id": str(uuid.uuid4()),
            "company_name": request.company_name,
            "format": request.report_format,
            "content": report.get("full_report_markdown"),
            "sections": {
                "executive_summary": report.get("executive_summary"),
                "swot": report.get("swot_analysis"),
                "market_opportunity": report.get("market_opportunity"),
                "risk_assessment": report.get("risk_assessment"),
                "recommendations": report.get("recommendations"),
            },
        }
    except Exception as e:
        logger.error(f"Report generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ── Company Suggestions ──────────────────────────────────────────────────────

@router.get("/companies/suggestions", tags=["Companies"])
async def get_company_suggestions(q: str = Query(..., min_length=2)):
    """Return company name suggestions for autocomplete."""
    # Static list for demo – in production, integrate with a company database
    well_known = [
        "Apple", "Microsoft", "Google", "Amazon", "Meta", "Tesla", "Netflix",
        "Nvidia", "OpenAI", "Anthropic", "Salesforce", "Adobe", "Spotify",
        "Uber", "Airbnb", "Twitter", "LinkedIn", "Oracle", "IBM", "Intel",
        "Samsung", "Sony", "Toyota", "BMW", "Volkswagen", "JPMorgan",
        "Goldman Sachs", "Berkshire Hathaway", "Walmart", "Target",
    ]
    q_lower = q.lower()
    matches = [c for c in well_known if q_lower in c.lower()][:8]
    return {"suggestions": matches, "query": q}
