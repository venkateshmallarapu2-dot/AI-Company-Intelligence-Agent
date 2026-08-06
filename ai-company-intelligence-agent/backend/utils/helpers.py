"""
Utility helpers: LLM factory, caching, and common utilities.
"""

import hashlib
import json
import logging
from functools import lru_cache
from typing import Any, Dict, Optional

from ..config import settings

logger = logging.getLogger(__name__)


def get_llm(temperature: float = 0.1):
    """
    Factory function that returns the configured LLM.
    Supports OpenAI, Anthropic, and Ollama (local).
    """
    provider = settings.LLM_PROVIDER.lower()

    if provider == "openai" and settings.OPENAI_API_KEY:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=temperature,
            openai_api_key=settings.OPENAI_API_KEY,
            max_retries=3,
        )

    elif provider == "anthropic" and settings.ANTHROPIC_API_KEY:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=settings.ANTHROPIC_MODEL,
            temperature=temperature,
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            max_retries=3,
        )

    elif provider == "ollama":
        from langchain_community.chat_models import ChatOllama
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=temperature,
        )

    else:
        # Default fallback attempt
        if settings.OPENAI_API_KEY:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=settings.OPENAI_MODEL,
                temperature=temperature,
                openai_api_key=settings.OPENAI_API_KEY,
            )
        elif settings.ANTHROPIC_API_KEY:
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(
                model=settings.ANTHROPIC_MODEL,
                temperature=temperature,
                anthropic_api_key=settings.ANTHROPIC_API_KEY,
            )
        else:
            raise ValueError(
                "No LLM API key configured. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, "
                "or configure OLLAMA_BASE_URL in your .env file."
            )


def cache_key(*args: Any) -> str:
    """Generate a deterministic cache key from arguments."""
    raw = json.dumps(args, sort_keys=True, default=str)
    return hashlib.md5(raw.encode()).hexdigest()


def truncate_text(text: str, max_chars: int = 4000) -> str:
    """Truncate text to a maximum character count."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "... [truncated]"


def safe_json_parse(text: str, default: Any = None) -> Any:
    """Safely parse JSON, returning default on failure."""
    try:
        # Try to extract JSON from markdown code blocks
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            text = text[start:end].strip()
        elif "```" in text:
            start = text.find("```") + 3
            end = text.find("```", start)
            text = text[start:end].strip()

        # Find JSON object or array
        for start_char, end_char in [("{", "}"), ("[", "]")]:
            start = text.find(start_char)
            end = text.rfind(end_char) + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])

    except (json.JSONDecodeError, ValueError) as e:
        logger.debug(f"JSON parse failed: {e}")

    return default


def format_number(value: Any, prefix: str = "", suffix: str = "") -> str:
    """Format a number with appropriate scale suffix (K, M, B, T)."""
    try:
        num = float(str(value).replace(",", ""))
    except (ValueError, TypeError):
        return str(value) if value is not None else "N/A"

    if abs(num) >= 1e12:
        return f"{prefix}{num / 1e12:.2f}T{suffix}"
    elif abs(num) >= 1e9:
        return f"{prefix}{num / 1e9:.2f}B{suffix}"
    elif abs(num) >= 1e6:
        return f"{prefix}{num / 1e6:.2f}M{suffix}"
    elif abs(num) >= 1e3:
        return f"{prefix}{num / 1e3:.2f}K{suffix}"
    else:
        return f"{prefix}{num:.2f}{suffix}"


def setup_logging(level: str = "INFO") -> None:
    """Configure application logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    # Silence noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.WARNING)
