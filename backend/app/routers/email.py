"""
UniHelp — Email Router

Handles the /api/email endpoint for generating formal administrative emails.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.email_generator import generate_email

router = APIRouter(prefix="/api/email", tags=["Email"])


class EmailRequest(BaseModel):
    """Request body for email generation."""

    student_name: str = Field(
        ..., min_length=2, max_length=100, description="Full name of the student."
    )
    student_id: str = Field(
        ..., min_length=1, max_length=50, description="Student ID / matricule."
    )
    program: str = Field(
        ..., min_length=2, max_length=200, description="Academic program name."
    )
    subject: str = Field(
        ..., min_length=5, max_length=300, description="Email subject line."
    )
    request_type: str = Field(
        ...,
        description="Type of administrative request.",
        examples=[
            "Demande de certificat de scolarité",
            "Autorisation de stage",
            "Réclamation",
            "Justification d'absence",
            "Clarification de paiement",
        ],
    )
    additional_details: str = Field(
        default="",
        max_length=2000,
        description="Optional additional context or details.",
    )


class EmailResponse(BaseModel):
    """Response body for email generation."""

    email: str
    request_type: str
    subject: str


@router.post("/generate", response_model=EmailResponse)
async def generate_email_endpoint(request: EmailRequest):
    """
    Generate a formal administrative email.

    Uses the LLM to create a professionally structured email
    following French academic conventions. The student should
    review and edit before actually sending.

    Input validation:
      - All fields are length-limited to prevent abuse
      - request_type guides the tone and structure
    """
    try:
        result = generate_email(
            student_name=request.student_name,
            student_id=request.student_id,
            program=request.program,
            subject=request.subject,
            request_type=request.request_type,
            additional_details=request.additional_details,
        )
        return EmailResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating email: {str(e)}",
        )
