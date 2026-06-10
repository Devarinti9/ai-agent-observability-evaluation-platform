from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_fetch_agent_run():
    created = client.post("/api/v1/agent/runs", json={"prompt": "summarize this observability platform"})
    assert created.status_code == 200
    body = created.json()
    assert body["status"] == "completed"
    assert body["selected_tool"] == "summarizer"

    fetched = client.get(f"/api/v1/agent/runs/{body['run_id']}")
    assert fetched.status_code == 200
    detail = fetched.json()
    assert detail["run_id"] == body["run_id"]
    assert len(detail["observations"]) >= 1


def test_calculator_and_feedback():
    created = client.post("/api/v1/agent/runs", json={"prompt": "calculate: 8 * (4 + 1)"})
    assert created.status_code == 200
    body = created.json()
    assert body["selected_tool"] == "calculator"
    assert "40" in body["response"]

    feedback = client.post(
        f"/api/v1/agent/runs/{body['run_id']}/feedback",
        json={"rating": 5, "comment": "Useful"},
    )
    assert feedback.status_code == 200
    assert feedback.json()["status"] == "saved"


def test_summary_and_metrics():
    summary = client.get("/api/v1/evaluations/summary")
    assert summary.status_code == 200
    assert "total_runs" in summary.json()

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "agent_runs_total" in metrics.text
