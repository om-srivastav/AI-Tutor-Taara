"""
routers/chatbot.py
-------------------
POST /api/chat -> send a student's message to Gemini and return its reply.

This router is intentionally isolated from auth/db so it cannot affect any
existing endpoint. It does not touch models.py, security.py, or database.py.
"""

from fastapi import APIRouter, HTTPException, status

from app.schemas import ChatRequest, ChatResponse
from app.services.gemini_service import ask_gemini, GeminiServiceError

router = APIRouter(prefix="/api/chat", tags=["AI Chatbot"])


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def chat_with_ai(payload: ChatRequest):
    """
    Accepts { "message": "..." } and returns { "response": "..." } generated
    by Gemini 2.5 Flash. No auth required, consistent with the public-facing
    student chat widget on the frontend.
    """
    try:
        reply = ask_gemini(payload.message)
        return ChatResponse(response=reply)
    except GeminiServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error while contacting AI tutor: {exc}",
        )
