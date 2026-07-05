"""
UniHelp — FastAPI Application Entry Point
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import chat, documents, email

# ── Create the FastAPI application ──────────────────────────────
app = FastAPI(
    title="UniHelp API",
    description=(
        "AI Assistant for University Administrative Services. "
        "Uses RAG (Retrieval-Augmented Generation) to answer student "
        "questions grounded in official university documents. "
        "Powered by Groq and HuggingFace."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(email.router)

os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.vector_store_dir, exist_ok=True)


@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint.
    """
    from app.vector_store import vector_store

    stats = vector_store.get_stats()
    
    primary_model = settings.groq_llm_model if settings.primary_llm_provider == "groq" else settings.hf_llm_model
    is_configured = bool(settings.groq_api_key) if settings.primary_llm_provider == "groq" else bool(settings.hf_api_key)
    
    return {
        "status": "healthy",
        "api_key_configured": is_configured,
        "llm_provider": settings.primary_llm_provider,
        "llm_model": primary_model,
        "embedding_model": settings.hf_embedding_model,
        "vector_store": stats,
    }


@app.get("/", tags=["System"])
async def root():
    return {
        "message": "UniHelp API is running. Visit /docs for API documentation.",
        "docs": "/docs",
    }
