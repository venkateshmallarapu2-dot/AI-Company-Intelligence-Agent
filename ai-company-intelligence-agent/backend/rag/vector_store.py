"""
Vector store manager supporting FAISS and ChromaDB.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from .document_processor import DocumentChunk
from .embeddings import embedding_manager
from ..config import settings

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Unified interface for FAISS and ChromaDB vector stores."""

    def __init__(self):
        self.store_type = settings.VECTOR_STORE_TYPE
        self._store = None

    def _get_store(self):
        if self._store is None:
            self._initialize_store()
        return self._store

    def _initialize_store(self):
        if self.store_type == "chroma":
            self._init_chroma()
        else:
            self._init_faiss()

    def _init_faiss(self):
        """Initialize FAISS vector store."""
        from langchain_community.vectorstores import FAISS  # noqa
        from langchain_core.documents import Document

        try:
            faiss_path = settings.FAISS_INDEX_PATH
            embedder = embedding_manager.get_embedder()

            if os.path.exists(faiss_path) and os.path.exists(os.path.join(faiss_path, "index.faiss")):
                self._store = FAISS.load_local(
                    faiss_path,
                    embedder,
                    allow_dangerous_deserialization=True,
                )
                logger.info(f"Loaded existing FAISS index from {faiss_path}")
            else:
                placeholder = Document(
                    page_content="AI Company Intelligence Agent initialized.",
                    metadata={"source": "system"},
                )
                self._store = FAISS.from_documents([placeholder], embedder)
                os.makedirs(faiss_path, exist_ok=True)
                self._store.save_local(faiss_path)
                logger.info("Created new FAISS index")

        except Exception as e:
            logger.error(f"FAISS initialization failed: {e}")
            raise

    def _init_chroma(self):
        """Initialize ChromaDB vector store."""
        from langchain_community.vectorstores import Chroma  # noqa

        try:
            os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
            embedder = embedding_manager.get_embedder()

            self._store = Chroma(
                collection_name=settings.CHROMA_COLLECTION,
                embedding_function=embedder,
                persist_directory=settings.CHROMA_PERSIST_DIR,
            )
            logger.info(f"ChromaDB initialized at {settings.CHROMA_PERSIST_DIR}")

        except Exception as e:
            logger.error(f"ChromaDB initialization failed: {e}")
            raise

    # ── Public API ──────────────────────────────────────────────────

    def add_chunks(self, chunks: List[DocumentChunk]) -> int:
        """Add document chunks to the vector store."""
        if not chunks:
            return 0

        from langchain_core.documents import Document

        docs = [
            Document(page_content=chunk.content, metadata=chunk.metadata)
            for chunk in chunks
        ]

        store = self._get_store()

        if self.store_type == "faiss":
            store.add_documents(docs)
            store.save_local(settings.FAISS_INDEX_PATH)
        else:
            store.add_documents(docs)

        logger.info(f"Added {len(docs)} chunks to {self.store_type} store")
        return len(docs)

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        company_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve top-k most similar documents for a query."""
        store = self._get_store()

        try:
            if company_filter and self.store_type == "chroma":
                results = store.similarity_search_with_score(
                    query,
                    k=k,
                    filter={"company_name": company_filter},
                )
            else:
                results = store.similarity_search_with_score(query, k=k)

            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": float(score),
                }
                for doc, score in results
            ]

        except Exception as e:
            logger.error(f"Similarity search failed: {e}")
            return []

    def get_retriever(self, k: int = 5, company_filter: Optional[str] = None):
        store = self._get_store()
        search_kwargs: Dict[str, Any] = {"k": k}
        if company_filter and self.store_type == "chroma":
            search_kwargs["filter"] = {"company_name": company_filter}
        return store.as_retriever(search_kwargs=search_kwargs)

    def get_document_count(self) -> int:
        try:
            store = self._get_store()
            if self.store_type == "chroma":
                return store._collection.count()
            elif self.store_type == "faiss":
                return store.index.ntotal
        except Exception:
            return 0
        return 0


# Singleton instance
vector_store = VectorStoreManager()
