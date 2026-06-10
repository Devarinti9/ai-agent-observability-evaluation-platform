from app.db import Base, SessionLocal, engine
from app.services.agent import run_agent

PROMPTS = [
    "summarize why distributed tracing helps debug AI workflows",
    "calculate: 12 * (5 + 3)",
    "keywords: OpenTelemetry LangGraph FastAPI traces evaluation metrics feedback",
]

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        for prompt in PROMPTS:
            run = run_agent(db, prompt, session_id="demo-session")
            print({"run_id": run.id, "tool": run.selected_tool, "status": run.status, "score": run.quality_score})
