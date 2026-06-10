# API Reference

## `GET /health`
Service health check.

## `POST /api/v1/agent/runs`
Executes an agent workflow.

Example body:
```json
{"prompt": "calculate: 8 * (4 + 1)", "session_id": "demo"}
```

## `GET /api/v1/agent/runs`
Lists recent runs. Supports the `limit` query parameter.

## `GET /api/v1/agent/runs/{run_id}`
Returns a run with stored observations.

## `POST /api/v1/agent/runs/{run_id}/feedback`
Stores a 1-5 rating and optional comment.

## `GET /api/v1/evaluations/summary`
Returns success-rate, quality-score, latency, and feedback summary.

## `GET /api/v1/cache/status`
Returns Redis or in-memory fallback status.

## `GET /metrics`
Returns Prometheus-format metrics.
