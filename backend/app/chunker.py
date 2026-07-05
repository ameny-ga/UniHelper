"""
UniHelp — Text Chunking

Splits document text into overlapping chunks.

WHY chunking?
  LLMs and embedding models have context limits. Breaking a long document
  into smaller chunks allows us to:
  1. Embed each chunk independently for retrieval
  2. Send only relevant chunks as context to the LLM
  3. Keep each chunk small enough to carry one coherent idea

WHY overlap?
  When a sentence spans two chunks, overlap ensures the boundary
  doesn't cut mid-thought. An overlap of ~200 characters is ~1-2 sentences,
  which is enough to preserve continuity without excessive duplication.

We use character-based chunking for simplicity and portability.
Each chunk is approximately 500-2000 characters depending on configuration.
"""

from typing import List, Dict

from app.config import settings


def chunk_text(
    text: str,
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> List[str]:
    """
    Split text into overlapping chunks by character count.

    We split on paragraph boundaries when possible to keep chunks
    semantically coherent. If a single paragraph is longer than
    chunk_size, we split on sentence boundaries instead.

    Args:
        text:          The full document text to chunk.
        chunk_size:    Max characters per chunk (default from config).
        chunk_overlap: Character overlap between consecutive chunks.

    Returns:
        List of text chunks (strings).
    """
    if chunk_size is None:
        # Convert token-based config to approximate chars (1 token ≈ 4 chars)
        chunk_size = settings.chunk_size * 4
    if chunk_overlap is None:
        chunk_overlap = settings.chunk_overlap * 4

    if not text or not text.strip():
        return []

    text = text.strip()

    # If the entire text fits in one chunk, return it directly
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Try to break at a paragraph boundary
        if end < len(text):
            # Look for paragraph break in the last 20% of the chunk
            search_start = end - int(chunk_size * 0.2)
            para_break = text.rfind('\n\n', search_start, end)
            if para_break > start:
                end = para_break

            # If no paragraph break, look for sentence boundary
            elif text.rfind('. ', search_start, end) > start:
                end = text.rfind('. ', search_start, end) + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Move forward by (chunk_size - overlap) characters
        start = max(start + 1, end - chunk_overlap)

    return chunks


def chunk_document(document: Dict) -> List[Dict]:
    """
    Chunk a loaded document and preserve metadata for citation.

    Each chunk retains:
      - source filename (for "Source: regulations.pdf")
      - chunk index (for "Chunk 3 of 12")

    Args:
        document: Dict with keys "filename", "content", "source"
                  (output of document_loader.load_document).

    Returns:
        List of dicts, each with:
          - "text":     the chunk content
          - "filename": original file name
          - "source":   original file path
          - "chunk_id": integer index of this chunk
    """
    text_chunks = chunk_text(document["content"])
    result = []
    for i, chunk in enumerate(text_chunks):
        result.append({
            "text": chunk,
            "filename": document["filename"],
            "source": document["source"],
            "chunk_id": i,
        })
    return result
