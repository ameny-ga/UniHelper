"""
UniHelp — Chat Router

Handles the /api/chat endpoint for student Q&A.

Flow:
  POST /api/chat  →  RAG pipeline  →  grounded answer + sources
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag_pipeline import ask

router = APIRouter(prefix="/api/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    """Request body for chat endpoint."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The student's question in natural language.",
        examples=["Comment demander un certificat de scolarité ?"],
    )
    top_k: int = Field(
        default=None,
        ge=1,
        le=20,
        description="Number of document chunks to retrieve (optional).",
    )


class SourceItem(BaseModel):
    """A single source citation."""

    filename: str
    chunk_id: int
    score: float
    text_preview: str


class ChatResponse(BaseModel):
    """Response body for chat endpoint."""

    answer: str
    sources: list[SourceItem]
    query: str


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Ask a question to UniHelp.

    The system retrieves relevant document chunks and generates
    a grounded answer using the LLM. Sources are always cited.

    Prompt injection mitigation:
      - Input length is capped at 2000 characters
      - System prompt is hardcoded (not user-controllable)
      - Retrieved context is sandwiched between system instructions
    """
    try:
        result = ask(query=request.query, top_k=request.top_k)
        return ChatResponse(**result)
    except ValueError as e:
        # API key not configured
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(e)}",
        )
