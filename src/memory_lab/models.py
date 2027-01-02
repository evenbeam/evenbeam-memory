"""Request and response models of the memory-lab API."""

from typing import Literal

from evenbeam_sdk.limits import Name, Text
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: Name
    message: Text
    history: list[dict[Name, Text]] = Field(default=[], max_length=200)
    # A model name of the gateway; default OLLAMA_DEFAULT_MODEL.
    model: Name | None = None


class ChatResponse(BaseModel):
    status: Literal["success"] = "success"
    response: str
    session_id: str
    # The fact saved to long-term memory this turn, or None.
    saved_fact: str | None = None
    recalled_facts: list[str] = []


class FeedbackRequest(BaseModel):
    session_id: Name
    user_message: Text
    ai_response: Text
    rating: Literal[1, -1] = Field(description="1: accurate, -1: wrong or forgotten.")


class FeedbackRecord(BaseModel):
    id: str
    session_id: str
    rating: int


class ForgetRequest(BaseModel):
    """What to delete: everything of some owners, and everything old."""

    # "<project>/<owner>", as in MemorySpace.name.
    owners: list[Name] = Field(default=[], max_length=10_000)
    older_than_days: int | None = Field(default=None, ge=1, le=3650)


class ConsistencyRequest(BaseModel):
    model: Name | None = None
