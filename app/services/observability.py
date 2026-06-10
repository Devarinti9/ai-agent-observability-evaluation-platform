import json
import time
from contextlib import contextmanager
from typing import Any, Iterator

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Observation

_configured = False


def configure_telemetry(app) -> None:
    """Configure FastAPI OpenTelemetry instrumentation once per process."""
    global _configured
    if _configured:
        return

    resource = Resource.create(
        {
            "service.name": settings.otel_service_name,
            "deployment.environment": settings.app_env,
        }
    )
    provider = TracerProvider(resource=resource)

    if settings.otel_exporter_otlp_endpoint:
        exporter = OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)
        provider.add_span_processor(BatchSpanProcessor(exporter))
    elif settings.otel_console_exporter:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)
    _configured = True


def get_tracer():
    return trace.get_tracer(settings.otel_service_name)


def add_observation(
    db: Session,
    run_id: str,
    span_name: str,
    event_type: str,
    status: str,
    detail: dict[str, Any],
    duration_ms: float,
) -> None:
    db.add(
        Observation(
            run_id=run_id,
            span_name=span_name,
            event_type=event_type,
            status=status,
            detail_json=json.dumps(detail, default=str),
            duration_ms=round(duration_ms, 3),
        )
    )
    db.commit()


@contextmanager
def observed_step(
    db: Session,
    run_id: str,
    span_name: str,
    event_type: str,
    detail: dict[str, Any] | None = None,
) -> Iterator[dict[str, Any]]:
    """Capture an OpenTelemetry span and persist a matching run observation."""
    payload: dict[str, Any] = detail or {}
    tracer = get_tracer()
    started = time.perf_counter()
    status = "success"

    with tracer.start_as_current_span(span_name) as span:
        span.set_attribute("agent.run_id", run_id)
        span.set_attribute("agent.event_type", event_type)
        try:
            yield payload
            for key, value in payload.items():
                if isinstance(value, (str, bool, int, float)):
                    span.set_attribute(f"agent.{key}", value)
        except Exception as exc:
            status = "error"
            payload["error"] = str(exc)
            span.record_exception(exc)
            raise
        finally:
            duration_ms = (time.perf_counter() - started) * 1000
            add_observation(db, run_id, span_name, event_type, status, payload, duration_ms)
