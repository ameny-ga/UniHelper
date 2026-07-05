"""
UniHelp — Application Configuration

Loads environment variables using pydantic-settings.
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Central configuration — every tunable parameter lives here."""

    # ── API Keys ────────────────────────────────────────────────
    groq_api_key: str = ""
    hf_api_key: str = ""

    # ── LLM Configuration ───────────────────────────────────────
    groq_llm_model: str = "openai/gpt-oss-120b"
    hf_llm_model: str = "mistralai/Mistral-7B-Instruct-v0.3"
    
    # "groq" or "huggingface"
    primary_llm_provider: str = "groq"

    # ── Embeddings (HuggingFace) ────────────────────────────────
    # Groq doesn't offer embedding models, so we use HuggingFace inference API
    hf_embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimensions: int = 384

    # ── RAG tuning ──────────────────────────────────────────────
    chunk_size: int = 500
    chunk_overlap: int = 50
    retrieval_top_k: int = 5

    # ── Server ──────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000

    # ── CORS ────────────────────────────────────────────────────
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    def get_cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    # ── Data paths ──────────────────────────────────────────────
    upload_dir: str = "data/uploads"
    vector_store_dir: str = "data/vector_store"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
