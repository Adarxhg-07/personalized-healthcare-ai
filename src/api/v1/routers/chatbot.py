"""
Simple chatbot router. This is a stub implementation that returns
careful, medically-oriented responses. Replace with a real medical-model
backed endpoint in production. The frontend calls POST /chatbot with
JSON {"message": "..."}.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str


@router.post("", response_model=ChatResponse, summary="Medical chatbot reply")
async def chatbot_reply(payload: ChatRequest) -> ChatResponse:
    """Return a cautious, medical-oriented reply.

    IMPORTANT: This is a stub. Replace with a model/service that is
    explicitly trained on verified medical datasets and constrained to
    provide medical-only responses.
    """
    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Empty message")

    # Very simple heuristic reply that echoes and provides safe guidance.
    # Production: forward the message to an LLM or medical QA model with
    # restricted training/data and appropriate guardrails.
    safe_reply = (
        "Thank you. I understand you're describing: '" + user_msg[:500] + "'. "
        "I can help summarize symptoms and suggest topics to discuss with your clinician. "
        "This chatbot provides informational medical guidance only and is not a substitute "
        "for professional medical advice. If you have severe or urgent symptoms, seek immediate care."
    )

    return ChatResponse(reply=safe_reply)
