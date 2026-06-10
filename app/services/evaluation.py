from statistics import mean
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import AgentRun, Feedback


def calculate_quality_score(response: str | None, status: str, latency_ms: float) -> float:
    if status != "completed" or not response:
        return 0.0

    completeness = min(len(response.strip()) / 120, 1.0)
    latency_component = max(0.0, 1.0 - (latency_ms / 5000))
    score = (0.75 * completeness) + (0.25 * latency_component)
    return round(score * 100, 2)


def evaluation_summary(db: Session) -> dict:
    runs = db.scalars(select(AgentRun)).all()
    completed = [run for run in runs if run.status == "completed"]
    failed = [run for run in runs if run.status == "failed"]
    feedback = db.scalars(select(Feedback)).all()

    return {
        "total_runs": len(runs),
        "completed_runs": len(completed),
        "failed_runs": len(failed),
        "success_rate_percent": round((len(completed) / len(runs) * 100), 2) if runs else 0.0,
        "average_latency_ms": round(mean([r.latency_ms or 0 for r in completed]), 2) if completed else 0.0,
        "average_quality_score": round(mean([r.quality_score or 0 for r in completed]), 2) if completed else 0.0,
        "average_feedback_rating": round(mean([f.rating for f in feedback]), 2) if feedback else None,
    }
