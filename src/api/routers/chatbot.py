"""
Simple chatbot router. This is a stub implementation that returns
careful, medically-oriented responses.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str


@router.post("", response_model=ChatResponse, summary="Medical chatbot reply")
async def chatbot_reply(payload: ChatRequest) -> ChatResponse:
    """Return a cautious, medical-oriented reply.

    IMPORTANT: This is a stub. Replace with a model/service that is
    explicitly trained on verified medical datasets.
    """
    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Empty message")

    # Sanitize reflected input — strip HTML tags
    import re
    sanitized_msg = re.sub(r"<[^>]+>", "", user_msg[:500])

    safe_reply = (
        "Thank you. I understand you're describing: '" + sanitized_msg + "'. "
        "I can help summarize symptoms and suggest topics to discuss with your clinician. "
        "This chatbot provides informational medical guidance only and is not a substitute "
        "for professional medical advice. If you have severe or urgent symptoms, seek immediate care."
    )

    return ChatResponse(reply=safe_reply)
