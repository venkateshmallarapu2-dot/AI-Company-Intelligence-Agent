"""
FastAPI application entry point.
Configures the app, middleware, routes, and WebSocket endpoint.
"""

import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os

from .config import settings
from .api.routes import router
from .api.websocket import websocket_analysis_endpoint
from .utils.helpers import setup_logging

# Configure logging
setup_logging("DEBUG" if settings.DEBUG else "INFO")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    # Ensure directories exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.FAISS_INDEX_PATH, exist_ok=True)
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)

    # Pre-initialize vector store
    try:
        from .rag.vector_store import vector_store
        count = vector_store.get_document_count()
        logger.info(f"Vector store ready. Indexed documents: {count}")
    except Exception as e:
        logger.warning(f"Vector store initialization warning: {e}")

    logger.info(f"LLM Provider: {settings.LLM_PROVIDER}")
    logger.info(f"Vector Store: {settings.VECTOR_STORE_TYPE}")
    logger.info("Application startup complete.")

    yield

    # Shutdown
    logger.info("Application shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Autonomous AI agent for company research, financial analysis, "
        "competitive intelligence, and business report generation."
    ),
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API Routes ────────────────────────────────────────────────────────────────

app.include_router(router, prefix="/api/v1")


# ── WebSocket ────────────────────────────────────────────────────────────────

@app.websocket("/ws/analysis/{session_id}")
async def analysis_websocket(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time analysis streaming."""
    await websocket_analysis_endpoint(websocket, session_id)


@app.websocket("/ws/analysis")
async def analysis_websocket_new_session(websocket: WebSocket):
    """WebSocket endpoint that auto-generates a session ID."""
    session_id = str(uuid.uuid4())
    await websocket_analysis_endpoint(websocket, session_id)


# ── Root ─────────────────────────────────────────────────────────────────────

@app.get("/", tags=["System"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "api": "/api/v1",
        "websocket": "/ws/analysis/{session_id}",
    }


# ── Exception Handlers ───────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )
