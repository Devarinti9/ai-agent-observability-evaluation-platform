from datetime import datetime
from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(default=None, max_length=100)


class AgentRunResponse(BaseModel):
    run_id: str
    status: str
    selected_tool: str | None
    response: str | None
    latency_ms: float | None
    quality_score: float | None


class FeedbackRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class ObservationResponse(BaseModel):
    span_name: str
    event_type: str
    status: str
    duration_ms: float
    detail: dict
    created_at: datetime


class RunDetailResponse(AgentRunResponse):
    prompt: str
    session_id: str | None
    created_at: datetime
    error_message: str | None
    observations: list[ObservationResponse]
    feedback_count: int
