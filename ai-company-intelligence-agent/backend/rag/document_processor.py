"""
Document processor: ingests PDFs, DOCX, TXT, CSV and splits them into chunks.
"""

import os
import logging
import uuid
from typing import List, Dict, Any, Optional
from pathlib import Path
import pdfplumber
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


class DocumentChunk:
    """Represents a chunk of a processed document."""

    def __init__(
        self,
        content: str,
        metadata: Dict[str, Any],
        chunk_id: Optional[str] = None,
    ):
        self.chunk_id = chunk_id or str(uuid.uuid4())
        self.content = content
        self.metadata = metadata

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "content": self.content,
            "metadata": self.metadata,
        }


class DocumentProcessor:
    """Process uploaded documents into text chunks for embedding."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    # ── Public API ──────────────────────────────────────────────────

    def process_file(
        self,
        file_path: str,
        company_name: Optional[str] = None,
        document_type: Optional[str] = None,
    ) -> List[DocumentChunk]:
        """Process any supported file and return a list of chunks."""
        path = Path(file_path)
        ext = path.suffix.lower()

        extractor_map = {
            ".pdf": self._extract_pdf,
            ".docx": self._extract_docx,
            ".txt": self._extract_txt,
            ".csv": self._extract_csv,
            ".xlsx": self._extract_xlsx,
        }

        extractor = extractor_map.get(ext)
        if not extractor:
            raise ValueError(f"Unsupported file type: {ext}")

        raw_text = extractor(file_path)
        if not raw_text.strip():
            logger.warning(f"No text extracted from {file_path}")
            return []

        base_metadata = {
            "source": path.name,
            "file_path": str(file_path),
            "company_name": company_name or "",
            "document_type": document_type or ext[1:],
        }

        chunks = self._split_text(raw_text, base_metadata)
        logger.info(f"Processed {path.name}: {len(chunks)} chunks created")
        return chunks

    # ── Extractors ──────────────────────────────────────────────────

    def _extract_pdf(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber."""
        text_parts = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"[Page {page_num}]\n{page_text}")
        except Exception as e:
            logger.error(f"PDF extraction failed for {file_path}: {e}")
        return "\n\n".join(text_parts)

    def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX."""
        try:
            doc = DocxDocument(file_path)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs)
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            return ""

    def _extract_txt(self, file_path: str) -> str:
        """Read plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            logger.error(f"TXT read failed: {e}")
            return ""

    def _extract_csv(self, file_path: str) -> str:
        """Convert CSV to text representation."""
        try:
            import pandas as pd
            df = pd.read_csv(file_path)
            return df.to_string(index=False)
        except Exception as e:
            logger.error(f"CSV extraction failed: {e}")
            return ""

    def _extract_xlsx(self, file_path: str) -> str:
        """Convert Excel to text representation."""
        try:
            import pandas as pd
            dfs = pd.read_excel(file_path, sheet_name=None)
            parts = []
            for sheet_name, df in dfs.items():
                parts.append(f"Sheet: {sheet_name}\n{df.to_string(index=False)}")
            return "\n\n".join(parts)
        except Exception as e:
            logger.error(f"XLSX extraction failed: {e}")
            return ""

    # ── Text Splitter ───────────────────────────────────────────────

    def _split_text(
        self, text: str, base_metadata: Dict[str, Any]
    ) -> List[DocumentChunk]:
        """Split text into overlapping chunks."""
        chunks = []
        start = 0
        total_len = len(text)
        chunk_index = 0

        while start < total_len:
            end = start + self.chunk_size

            # Try to break on sentence boundary
            if end < total_len:
                break_pos = text.rfind(". ", start, end)
                if break_pos > start + self.chunk_size // 2:
                    end = break_pos + 1

            chunk_text = text[start:end].strip()
            if chunk_text:
                metadata = {
                    **base_metadata,
                    "chunk_index": chunk_index,
                    "char_start": start,
                    "char_end": end,
                }
                chunks.append(DocumentChunk(content=chunk_text, metadata=metadata))
                chunk_index += 1

            start = end - self.chunk_overlap
            if start >= total_len:
                break

        return chunks
