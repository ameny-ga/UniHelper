"""
UniHelp — Email Generator

Generates formal administrative emails using Groq or HuggingFace.
"""

from typing import Dict
import requests

from app.config import settings
from app.prompt_templates import EMAIL_SYSTEM_PROMPT, build_email_prompt


def _call_groq(prompt: str) -> str:
    """
    Call the configured Groq model using direct REST API.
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
            {"role": "system", "content": EMAIL_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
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
    
    formatted_prompt = f"<s>[INST] {EMAIL_SYSTEM_PROMPT}\n\n{prompt} [/INST]"
    
    response = requests.post(
        API_URL, 
        headers=headers, 
        json={
            "inputs": formatted_prompt,
            "parameters": {"max_new_tokens": 1024, "temperature": 0.3, "return_full_text": False}
        }
    )
    
    if response.status_code != 200:
        raise ValueError(f"HuggingFace API Error: {response.text}")
        
    return response.json()[0]["generated_text"].strip()


def generate_email(
    student_name: str,
    student_id: str,
    program: str,
    subject: str,
    request_type: str,
    additional_details: str = "",
) -> Dict:
    """
    Generate a formal administrative email.
    """
    prompt = build_email_prompt(
        student_name=student_name,
        student_id=student_id,
        program=program,
        subject=subject,
        request_type=request_type,
        additional_details=additional_details,
    )

    if settings.primary_llm_provider.lower() == "huggingface":
        email_text = _call_huggingface(prompt)
    else:
        email_text = _call_groq(prompt)

    return {
        "email": email_text,
        "request_type": request_type,
        "subject": subject,
    }
