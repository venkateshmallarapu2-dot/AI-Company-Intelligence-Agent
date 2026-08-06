"""
Embedding manager: generates vector embeddings using OpenAI or HuggingFace.
"""

import logging
from typing import List, Optional
from ..config import settings

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """Manage text embeddings with provider fallback."""

    def __init__(self):
        self._embedder = None
        self._initialize()

    def _initialize(self):
        """Initialize the embedding model based on config."""
        if settings.OPENAI_API_KEY:
            self._init_openai()
        else:
            self._init_huggingface()

    def _init_openai(self):
        """Use OpenAI embeddings."""
        try:
            from langchain_openai import OpenAIEmbeddings
            self._embedder = OpenAIEmbeddings(
                model=settings.EMBEDDING_MODEL,
                openai_api_key=settings.OPENAI_API_KEY,
            )
            logger.info(f"Using OpenAI embeddings: {settings.EMBEDDING_MODEL}")
        except Exception as e:
            logger.error(f"OpenAI embeddings init failed: {e}")
            self._init_huggingface()

    def _init_huggingface(self):
        """Fallback to HuggingFace sentence-transformers."""
        try:
            from langchain_community.embeddings import HuggingFaceEmbeddings
            self._embedder = HuggingFaceEmbeddings(
                model_name="all-MiniLM-L6-v2",
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True},
            )
            logger.info("Using HuggingFace embeddings: all-MiniLM-L6-v2")
        except Exception as e:
            logger.error(f"HuggingFace embeddings init failed: {e}")
            self._embedder = None

    def get_embedder(self):
        """Return the initialized embedding model."""
        if self._embedder is None:
            raise RuntimeError("No embedding model available. Check your API keys.")
        return self._embedder

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts."""
        embedder = self.get_embedder()
        return embedder.embed_documents(texts)

    def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a single query."""
        embedder = self.get_embedder()
        return embedder.embed_query(text)


# Singleton instance
embedding_manager = EmbeddingManager()
