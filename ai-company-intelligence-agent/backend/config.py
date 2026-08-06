"""
Configuration settings for the AI Company Intelligence Agent.
Loads environment variables and provides typed settings via Pydantic.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────────
    APP_NAME: str = "AI Company Intelligence Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # ── LLM Provider ─────────────────────────────────────────────────
    LLM_PROVIDER: str = Field(default="openai", env="LLM_PROVIDER")  # openai | anthropic | ollama
    OPENAI_API_KEY: str = Field(default="", env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4-turbo-preview", env="OPENAI_MODEL")
    ANTHROPIC_API_KEY: str = Field(default="", env="ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL: str = Field(default="claude-3-sonnet-20240229", env="ANTHROPIC_MODEL")
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    OLLAMA_MODEL: str = Field(default="llama3", env="OLLAMA_MODEL")

    # ── Embeddings ───────────────────────────────────────────────────
    EMBEDDING_MODEL: str = Field(
        default="text-embedding-3-small", env="EMBEDDING_MODEL"
    )
    EMBEDDING_DIMENSION: int = Field(default=1536, env="EMBEDDING_DIMENSION")

    # ── Vector Store ─────────────────────────────────────────────────
    VECTOR_STORE_TYPE: str = Field(default="faiss", env="VECTOR_STORE_TYPE")  # faiss | chroma
    FAISS_INDEX_PATH: str = Field(default="./data/faiss_index", env="FAISS_INDEX_PATH")
    CHROMA_PERSIST_DIR: str = Field(default="./data/chroma", env="CHROMA_PERSIST_DIR")
    CHROMA_COLLECTION: str = Field(default="company_intelligence", env="CHROMA_COLLECTION")

    # ── Databases ────────────────────────────────────────────────────
    DATABASE_URL: str = Field(
        default="postgresql://user:password@localhost:5432/company_intel",
        env="DATABASE_URL",
    )
    MONGODB_URL: str = Field(default="mongodb://localhost:27017", env="MONGODB_URL")
    MONGODB_DB: str = Field(default="company_intelligence", env="MONGODB_DB")
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")

    # ── External APIs ────────────────────────────────────────────────
    SERPER_API_KEY: str = Field(default="", env="SERPER_API_KEY")       # Google Search
    NEWSAPI_KEY: str = Field(default="", env="NEWSAPI_KEY")             # News articles
    ALPHA_VANTAGE_KEY: str = Field(default="", env="ALPHA_VANTAGE_KEY") # Financial data
    FINNHUB_API_KEY: str = Field(default="", env="FINNHUB_API_KEY")     # Stock data
    CLEARBIT_API_KEY: str = Field(default="", env="CLEARBIT_API_KEY")   # Company data

    # ── RAG Settings ─────────────────────────────────────────────────
    CHUNK_SIZE: int = Field(default=1000, env="CHUNK_SIZE")
    CHUNK_OVERLAP: int = Field(default=200, env="CHUNK_OVERLAP")
    TOP_K_RETRIEVAL: int = Field(default=5, env="TOP_K_RETRIEVAL")

    # ── File Upload ──────────────────────────────────────────────────
    UPLOAD_DIR: str = Field(default="./uploads", env="UPLOAD_DIR")
    MAX_FILE_SIZE_MB: int = Field(default=50, env="MAX_FILE_SIZE_MB")
    ALLOWED_EXTENSIONS: list = [".pdf", ".docx", ".txt", ".csv", ".xlsx"]

    # ── CORS ─────────────────────────────────────────────────────────
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()
