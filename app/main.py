from fastapi import FastAPI

from app.api.routes import router
from app.config import settings
from app.db import Base, engine
from app.services.observability import configure_telemetry

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="Production-style demo API for AI-agent execution, traces, evaluation, feedback, caching, and metrics.",
    version="1.0.0",
)

app.include_router(router)
configure_telemetry(app)
