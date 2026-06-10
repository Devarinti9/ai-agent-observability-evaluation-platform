# AI Agent Observability and Evaluation Platform

Production-style portfolio project for executing deterministic AI-agent workflows while capturing traces, metrics, evaluations, feedback, and cache behavior. The project runs without paid API keys and includes optional Langfuse export for teams that want a hosted AI-engineering dashboard.

## Highlights

- FastAPI REST API with interactive Swagger documentation
- LangGraph workflow for request routing and tool execution
- Stored run history, observations, latency, and quality scores
- Feedback API and evaluation summary endpoint
- OpenTelemetry traces with optional Jaeger visualization
- Prometheus-format `/metrics` endpoint
- Redis cache with safe in-memory fallback
- SQLite quick start and PostgreSQL Docker deployment
- Optional Langfuse SDK integration
- Automated tests and GitHub Actions CI

## Architecture

```mermaid
flowchart LR
    Client[Client] --> API[FastAPI API]
    API --> Agent[LangGraph Agent]
    Agent --> Tools[Calculator / Summary / Keywords]
    API --> DB[(SQLite or PostgreSQL)]
    API --> Cache[(Redis or Memory)]
    API --> Telemetry[OpenTelemetry]
    Telemetry --> Jaeger[Jaeger]
    API -. optional .-> Langfuse[Langfuse]
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs`.

## Docker Compose

```bash
docker compose up --build
```

This starts the API, PostgreSQL, Redis, and Jaeger. Open:
- API docs: `http://localhost:8000/docs`
- Jaeger UI: `http://localhost:16686`

## Example Requests

```bash
curl -X POST http://localhost:8000/api/v1/agent/runs \
  -H "Content-Type: application/json" \
  -d '{"prompt":"calculate: 8 * (4 + 1)","session_id":"demo"}'

curl http://localhost:8000/api/v1/evaluations/summary
curl http://localhost:8000/metrics
```

## Documentation

- [Architecture](docs/architecture.md)
- [Setup and Run Guide](docs/setup.md)
- [API Reference](docs/api-reference.md)

## Repository Structure

```text
app/
  api/routes.py
  services/
    agent.py
    cache.py
    evaluation.py
    langfuse_bridge.py
    observability.py
    tools.py
  config.py
  db.py
  main.py
  models.py
  schemas.py
docs/
scripts/
tests/
.github/workflows/ci.yml
Dockerfile
docker-compose.yml
```

## Notes

This repository is an educational portfolio implementation. Before production use, add authentication, authorization, migrations, secrets management, rate limiting, and load testing.
