from pydantic import BaseModel, Field
from typing import Optional


class MoodResponse(BaseModel):
    mood_summary: str = Field(..., description="A warm, empathetic reflection on how the user feels")
    suggestion: str = Field(..., description="A helpful self-care activity for the user's current mood")
    log_status: str = Field(..., description="Confirmation that the mood entry was logged")


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    session_id: str
    memories_used: Optional[int] = 0
    rag_context_used: Optional[bool] = False
