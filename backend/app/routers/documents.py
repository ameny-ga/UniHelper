"""
UniHelp — Documents Router

Handles document management:
  - Upload new documents
  - List indexed documents
  - Re-index all documents
  - Delete a document

Flow:
  Upload → Parse → Chunk → Embed → Store in FAISS
"""

import os
import shutil
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List

from app.config import settings
from app.document_loader import load_document, load_all_documents, SUPPORTED_EXTENSIONS
from app.chunker import chunk_document
from app.vector_store import vector_store

router = APIRouter(prefix="/api/documents", tags=["Documents"])


class DocumentInfo(BaseModel):
    """Basic info about an uploaded document."""

    filename: str
    size_bytes: int


class StatsResponse(BaseModel):
    """Vector store statistics."""

    total_chunks: int
    total_documents: int
    documents: List[str]


class UploadResponse(BaseModel):
    """Response after document upload."""

    filename: str
    chunks_created: int
    message: str


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and index a document.

    Accepts PDF, DOCX, or TXT files. The document is:
      1. Saved to the uploads directory
      2. Parsed into text
      3. Split into token-based chunks
      4. Embedded via OpenAI API
      5. Added to the FAISS vector store

    This triggers real API calls for embedding — costs apply.
    A typical 20-page PDF costs ~$0.0002 to embed.
    """
    # Validate file extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: {', '.join(SUPPORTED_EXTENSIONS)}",
        )

    # Save the uploaded file
    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, file.filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        # Parse the document
        doc = load_document(file_path)

        # Chunk the document
        chunks = chunk_document(doc)

        # Embed and store
        vector_store.add_chunks(chunks)

        return UploadResponse(
            filename=file.filename,
            chunks_created=len(chunks),
            message=f"Document '{file.filename}' indexed successfully with {len(chunks)} chunks.",
        )
    except Exception as e:
        # Clean up the file if processing fails
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process document: {str(e)}",
        )


@router.get("/list", response_model=List[DocumentInfo])
async def list_documents():
    """
    List all uploaded document files.

    Returns file name and size for each document in the uploads directory.
    """
    upload_dir = settings.upload_dir
    if not os.path.exists(upload_dir):
        return []

    docs = []
    for filename in os.listdir(upload_dir):
        filepath = os.path.join(upload_dir, filename)
        if os.path.isfile(filepath):
            docs.append(
                DocumentInfo(
                    filename=filename,
                    size_bytes=os.path.getsize(filepath),
                )
            )
    return docs


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    Get vector store statistics.

    Shows total chunks, total documents, and list of indexed document names.
    Useful for the frontend to display indexing status.
    """
    stats = vector_store.get_stats()
    return StatsResponse(**stats)


@router.post("/reindex")
async def reindex_all():
    """
    Clear the vector store and re-index all uploaded documents.

    Use this when:
      - Chunking parameters change
      - Embedding model is updated
      - Index seems corrupted

    WARNING: This re-embeds ALL documents — costs apply for large collections.
    """
    upload_dir = settings.upload_dir
    if not os.path.exists(upload_dir):
        raise HTTPException(status_code=404, detail="No upload directory found.")

    # Clear existing index
    vector_store.clear()

    # Reload and re-index everything
    docs = load_all_documents(upload_dir)
    if not docs:
        return {"message": "No documents found to index.", "total_chunks": 0}

    total_chunks = 0
    for doc in docs:
        chunks = chunk_document(doc)
        vector_store.add_chunks(chunks)
        total_chunks += len(chunks)

    return {
        "message": f"Re-indexed {len(docs)} documents with {total_chunks} total chunks.",
        "total_documents": len(docs),
        "total_chunks": total_chunks,
    }


@router.delete("/{filename}")
async def delete_document(filename: str):
    """
    Delete an uploaded document and re-index the remaining documents.

    WHY re-index after delete?
      FAISS doesn't support removing individual vectors efficiently.
      The cleanest approach is to remove the file and rebuild the index.
      For an MVP with <100 documents, this is fast and reliable.
    """
    file_path = os.path.join(settings.upload_dir, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found.")

    os.remove(file_path)

    # Re-index remaining documents
    vector_store.clear()
    docs = load_all_documents(settings.upload_dir)
    total_chunks = 0
    for doc in docs:
        chunks = chunk_document(doc)
        vector_store.add_chunks(chunks)
        total_chunks += len(chunks)

    return {
        "message": f"Deleted '{filename}' and re-indexed {len(docs)} remaining documents.",
        "total_chunks": total_chunks,
    }
