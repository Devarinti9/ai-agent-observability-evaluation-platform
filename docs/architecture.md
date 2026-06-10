# Architecture

```mermaid
flowchart LR
    Client[API Client] --> FastAPI[FastAPI Service]
    FastAPI --> Graph[LangGraph Agent Workflow]
    Graph --> Router[Request Router]
    Router --> Tool[Local Tool Execution]
    Tool --> Eval[Quality Evaluation]
    FastAPI --> SQL[(SQLite or PostgreSQL)]
    FastAPI --> Redis[(Redis Cache or Memory Fallback)]
    FastAPI --> OTel[OpenTelemetry Traces]
    OTel --> Jaeger[Jaeger UI]
    FastAPI -. optional .-> Langfuse[Langfuse Export]
    FastAPI --> Metrics[Prometheus Metrics Endpoint]
```

## Main design decisions

- The API remains runnable without paid AI keys.
- SQLite and memory caching are local defaults for frictionless development.
- Docker Compose switches the same code to PostgreSQL, Redis, and Jaeger.
- Langfuse export is optional so the demo remains portable.
