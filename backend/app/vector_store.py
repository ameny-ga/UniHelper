"""
UniHelp — Vector Store (NumPy-based)

Manages the vector index: building, saving, loading, and querying.

WHY NumPy instead of FAISS?
  - Pure Python + NumPy = no binary compilation issues on Windows
  - For <10,000 vectors (typical university docs), NumPy cosine similarity  
    is fast enough (< 10ms per query)
  - Simple to understand: just matrix multiplication
  - Persistent: saves/loads from disk as .npy + JSON

HOW IT WORKS:
  1. Documents are embedded → vectors (via embedder.py)
  2. Vectors are stored in a NumPy array + metadata JSON
  3. On query: embed the query → cosine similarity → return top-k matches
  4. Data persisted to disk and reloaded on server restart

WHY Cosine Similarity?
  Cosine similarity measures the angle between two vectors.
  It's the standard metric for text embeddings because:
  - Scale-invariant (vector magnitude doesn't matter)
  - Range [0, 1] for normalized vectors (easy to interpret)
  - Semantically similar texts → high cosine similarity
"""

import os
import json
import numpy as np
from typing import List, Dict, Optional

from app.config import settings
from app.embedder import embed_texts, embed_query


class VectorStore:
    """
    NumPy-backed vector store with metadata tracking.

    Stores both the vectors (as .npy) and a metadata file (JSON)
    so that search results can include the original chunk text and citation info.
    """

    def __init__(self, store_dir: str = None):
        """
        Initialize the vector store.

        Args:
            store_dir: Directory to persist vectors and metadata.
                       Defaults to settings.vector_store_dir.
        """
        self.store_dir = store_dir or settings.vector_store_dir
        self.vectors_path = os.path.join(self.store_dir, "vectors.npy")
        self.metadata_path = os.path.join(self.store_dir, "metadata.json")

        self.vectors: Optional[np.ndarray] = None  # shape: (n_vectors, dimensions)
        self.metadata: List[Dict] = []  # parallel list: metadata[i] ↔ vectors[i]

        # Try to load existing data from disk
        self._load()

    def _load(self):
        """
        Load persisted vectors and metadata from disk.
        If files don't exist, initializes empty store.
        """
        if os.path.exists(self.vectors_path) and os.path.exists(self.metadata_path):
            self.vectors = np.load(self.vectors_path)
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            print(f"[VectorStore] Loaded {len(self.metadata)} vectors from disk.")
        else:
            self.vectors = None
            self.metadata = []
            print("[VectorStore] Initialized empty vector store.")

    def _save(self):
        """
        Persist vectors and metadata to disk.

        WHY persist?
          So we don't re-embed all documents every time the server restarts.
          Embedding is cheap but not free — persisting saves time and API calls.
        """
        os.makedirs(self.store_dir, exist_ok=True)
        if self.vectors is not None and len(self.metadata) > 0:
            np.save(self.vectors_path, self.vectors)
        elif os.path.exists(self.vectors_path):
            os.remove(self.vectors_path)
        with open(self.metadata_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        n = len(self.metadata)
        print(f"[VectorStore] Saved {n} vectors to disk.")

    def add_chunks(self, chunks: List[Dict]):
        """
        Embed and add document chunks to the vector store.

        Args:
            chunks: List of dicts from chunker.chunk_document(), each with:
                    "text", "filename", "source", "chunk_id"

        This calls the real Google AI Embeddings API — API calls are made.
        """
        if not chunks:
            return

        texts = [chunk["text"] for chunk in chunks]

        # Real API call — generates actual embeddings
        embedding_vectors = embed_texts(texts)
        new_vectors = np.array(embedding_vectors, dtype="float32")

        # Normalize vectors for cosine similarity
        norms = np.linalg.norm(new_vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1  # avoid division by zero
        new_vectors = new_vectors / norms

        # Append to existing vectors
        if self.vectors is not None and len(self.vectors) > 0:
            self.vectors = np.vstack([self.vectors, new_vectors])
        else:
            self.vectors = new_vectors

        self.metadata.extend(chunks)
        self._save()

        print(f"[VectorStore] Added {len(chunks)} chunks. Total: {len(self.metadata)}")

    def search(self, query: str, top_k: int = None) -> List[Dict]:
        """
        Search for chunks most similar to the query.

        Uses cosine similarity (dot product of normalized vectors).

        Args:
            query: Natural language question from the user.
            top_k: Number of results to return (default from config).

        Returns:
            List of dicts, each with:
              - "text":     chunk content
              - "filename": source document name
              - "source":   source document path
              - "chunk_id": chunk index in the document
              - "score":    cosine similarity score (0 to 1)
        """
        if top_k is None:
            top_k = settings.retrieval_top_k

        if self.vectors is None or len(self.metadata) == 0:
            return []

        # Embed the query using the same model as documents
        query_vector = np.array(embed_query(query), dtype="float32")

        # Normalize query vector
        norm = np.linalg.norm(query_vector)
        if norm > 0:
            query_vector = query_vector / norm

        # Cosine similarity = dot product of normalized vectors
        # This is efficient with NumPy broadcasting: (1, d) @ (d, n) = (1, n)
        similarities = self.vectors @ query_vector  # shape: (n_vectors,)

        # Get top-k indices (highest similarity first)
        k = min(top_k, len(self.metadata))
        top_indices = np.argsort(similarities)[::-1][:k]

        results = []
        for idx in top_indices:
            result = {**self.metadata[idx], "score": float(similarities[idx])}
            results.append(result)

        return results

    def clear(self):
        """
        Remove all vectors and metadata. Used when re-indexing.
        """
        self.vectors = None
        self.metadata = []
        self._save()
        print("[VectorStore] Cleared all vectors.")

    def get_stats(self) -> Dict:
        """
        Return statistics about the current vector store.

        Useful for the frontend to display indexing status.
        """
        filenames = list(set(m["filename"] for m in self.metadata))
        return {
            "total_chunks": len(self.metadata),
            "total_documents": len(filenames),
            "documents": filenames,
        }


# Singleton instance
vector_store = VectorStore()
