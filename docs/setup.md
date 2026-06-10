# Setup and Run Guide

## Quick start with Python

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:
- API docs: `http://localhost:8000/docs`
- Metrics: `http://localhost:8000/metrics`

The default configuration uses SQLite and an in-memory cache fallback. Redis is used automatically when reachable.

## Full stack with Docker Compose

```bash
docker compose up --build
```

Open:
- API docs: `http://localhost:8000/docs`
- Jaeger tracing UI: `http://localhost:16686`

Docker Compose starts the API, PostgreSQL, Redis, and Jaeger.

## Optional Langfuse export

```bash
python -m pip install -r requirements-langfuse.txt
```

Then set in `.env`:

```env
LANGFUSE_ENABLED=true
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_SECRET_KEY=your_secret_key
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```
