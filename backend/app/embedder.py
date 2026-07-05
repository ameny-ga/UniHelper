"""
UniHelp — Embedding Module

Generates real vector embeddings using the fastembed library (ONNX-based).

WHY FASTEMBED?
  - `sentence-transformers` requires PyTorch, which is a massive 160MB+ download.
  - `fastembed` uses ONNX runtime, is extremely lightweight, and produces the
    exact same quality of embeddings much faster on regular CPUs.
  - It completely bypasses any HuggingFace API permission issues.
"""

from typing import List
from fastembed import TextEmbedding

from app.config import settings

# Load model once at module import (Singleton pattern)
print("[Embedder] Loading fastembed model (BAAI/bge-small-en-v1.5)...")
try:
    # We use a fast, standard model from fastembed
    _model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    # Update config dimensions since BGE small is 384d
    settings.embedding_dimensions = 384
    print("[Embedder] Successfully loaded embedding model.")
except Exception as e:
    print(f"[Embedder] Failed to load model: {e}")
    _model = None


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of text strings locally using fastembed.
    """
    if not texts:
        return []

    if _model is None:
        raise RuntimeError("Embedding model failed to load. Check server logs.")

    # fastembed returns a generator of numpy arrays
    embeddings_generator = _model.embed(texts)
    
    # Convert generator to a list of lists of floats
    return [vec.tolist() for vec in embeddings_generator]


def embed_query(query: str) -> List[float]:
    """
    Embed a single query string for similarity search locally.
    """
    result = embed_texts([query])
    if result:
        return result[0]
    return []
