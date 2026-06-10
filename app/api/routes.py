import json

from fastapi import APIRouter, Depends, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.models import AgentRun, Feedback
from app.schemas import (
    AgentRunRequest,
    AgentRunResponse,
    FeedbackRequest,
    ObservationResponse,
    RunDetailResponse,
)
from app.services.agent import run_agent
from app.services.cache import cache
from app.services.evaluation import evaluation_summary

router = APIRouter()
run_counter = Counter("agent_runs_total", "Total number of AI agent runs", ["status", "tool"])
latency_histogram = Histogram("agent_run_latency_ms", "AI agent run latency in milliseconds")


def to_response(run: AgentRun) -> AgentRunResponse:
    return AgentRunResponse(
        run_id=run.id,
        status=run.status,
        selected_tool=run.selected_tool,
        response=run.response_text,
        latency_ms=run.latency_ms,
        quality_score=run.quality_score,
    )


@router.get("/health")
def health():
    return {"status": "ok", "service": "ai-agent-observability-platform"}


@router.get("/api/v1/cache/status")
def cache_status():
    return cache.status()


@router.post("/api/v1/agent/runs", response_model=AgentRunResponse)
def create_agent_run(request: AgentRunRequest, db: Session = Depends(get_db)):
    run = run_agent(db, request.prompt, request.session_id)
    run_counter.labels(status=run.status, tool=run.selected_tool or "none").inc()
    latency_histogram.observe(run.latency_ms or 0)
    return to_response(run)


@router.get("/api/v1/agent/runs", response_model=list[AgentRunResponse])
def list_agent_runs(limit: int = 20, db: Session = Depends(get_db)):
    safe_limit = min(max(limit, 1), 100)
    runs = db.scalars(
        select(AgentRun).order_by(AgentRun.created_at.desc()).limit(safe_limit)
    ).all()
    return [to_response(run) for run in runs]


@router.get("/api/v1/agent/runs/{run_id}", response_model=RunDetailResponse)
def get_agent_run(run_id: str, db: Session = Depends(get_db)):
    run = db.scalar(
        select(AgentRun)
        .options(selectinload(AgentRun.observations), selectinload(AgentRun.feedback))
        .where(AgentRun.id == run_id)
    )
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")

    observations = [
        ObservationResponse(
            span_name=o.span_name,
            event_type=o.event_type,
            status=o.status,
            duration_ms=o.duration_ms,
            detail=json.loads(o.detail_json),
            created_at=o.created_at,
        )
        for o in run.observations
    ]

    return RunDetailResponse(
        **to_response(run).model_dump(),
        prompt=run.prompt,
        session_id=run.session_id,
        created_at=run.created_at,
        error_message=run.error_message,
        observations=observations,
        feedback_count=len(run.feedback),
    )


@router.post("/api/v1/agent/runs/{run_id}/feedback")
def add_feedback(run_id: str, request: FeedbackRequest, db: Session = Depends(get_db)):
    run = db.get(AgentRun, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    feedback = Feedback(run_id=run_id, rating=request.rating, comment=request.comment)
    db.add(feedback)
    db.commit()
    return {"status": "saved", "run_id": run_id, "rating": request.rating}


@router.get("/api/v1/evaluations/summary")
def get_evaluation_summary(db: Session = Depends(get_db)):
    return evaluation_summary(db)


@router.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
