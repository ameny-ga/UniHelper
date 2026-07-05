"""
UniHelp — RAG Pipeline

Orchestrates the full Retrieval-Augmented Generation flow.
Supports switching between Groq and HuggingFace for LLM inference.
"""

from typing import Dict, List
import requests

from app.config import settings
from app.vector_store import vector_store
from app.prompt_templates import (
    RAG_SYSTEM_PROMPT,
    build_rag_prompt,
)


def _call_groq(prompt: str) -> str:
    """
    Call the configured Groq LLM model using direct REST API to avoid 
    any httpx/proxy dependency conflicts with the groq python client.
    """
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is not set in .env")
        
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": settings.groq_llm_model,
        "messages": [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 1024
    }
    
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code != 200:
        raise ValueError(f"Groq API Error: {response.text}")
        
    return response.json()["choices"][0]["message"]["content"]


def _call_huggingface(prompt: str) -> str:
    """Fallback/Alternative: Call the configure HF model."""
    if not settings.hf_api_key:
        raise ValueError("HF_API_KEY is not set in .env")

    API_URL = f"https://api-inference.huggingface.co/models/{settings.hf_llm_model}"
    headers = {"Authorization": f"Bearer {settings.hf_api_key}"}
    
    # Simple format for mistral models.
    formatted_prompt = f"<s>[INST] {RAG_SYSTEM_PROMPT}\n\n{prompt} [/INST]"
    
    response = requests.post(
        API_URL, 
        headers=headers, 
        json={
            "inputs": formatted_prompt,
            "parameters": {"max_new_tokens": 1024, "temperature": 0.2, "return_full_text": False}
        }
    )
    
    if response.status_code != 200:
        raise ValueError(f"HuggingFace API Error: {response.text}")
        
    return response.json()[0]["generated_text"].strip()


def ask(query: str, top_k: int = None) -> Dict:
    """
    Full RAG pipeline: retrieve context → generate grounded answer.
    """
    # Step 1: Retrieve context
    retrieved_chunks = vector_store.search(query, top_k=top_k)

    # Step 2: Build grounded prompt
    user_prompt = build_rag_prompt(query, retrieved_chunks)

    # Step 3: Call LLM
    if settings.primary_llm_provider.lower() == "huggingface":
        answer = _call_huggingface(user_prompt)
    else:
        answer = _call_groq(user_prompt)

    # Step 4: Format sources
    sources = [
        {
            "filename": chunk["filename"],
            "chunk_id": chunk["chunk_id"],
            "score": round(chunk["score"], 3),
            "text_preview": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
        }
        for chunk in retrieved_chunks
    ]

    return {
        "answer": answer,
        "sources": sources,
        "query": query,
    }
