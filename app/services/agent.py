import time
import uuid
from typing import TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.models import AgentRun
from app.services.cache import cache
from app.services.evaluation import calculate_quality_score
from app.services.langfuse_bridge import optional_langfuse_observation
from app.services.observability import observed_step
from app.services.tools import choose_tool, execute_tool


class AgentState(TypedDict):
    run_id: str
    prompt: str
    selected_tool: str
    response: str


def route_node(state: AgentState) -> AgentState:
    state["selected_tool"] = choose_tool(state["prompt"])
    return state


def execute_node(state: AgentState) -> AgentState:
    state["response"] = execute_tool(state["selected_tool"], state["prompt"])
    return state


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("route_request", route_node)
    graph.add_node("execute_tool", execute_node)
    graph.set_entry_point("route_request")
    graph.add_edge("route_request", "execute_tool")
    graph.add_edge("execute_tool", END)
    return graph.compile()


agent_graph = build_graph()


def run_agent(db: Session, prompt: str, session_id: str | None = None) -> AgentRun:
    run_id = str(uuid.uuid4())
    db_run = AgentRun(id=run_id, prompt=prompt, session_id=session_id, status="running")
    db.add(db_run)
    db.commit()

    started = time.perf_counter()
    cache_key = f"agent-response:{prompt.strip().lower()}"

    try:
        with optional_langfuse_observation("agent-run", {"run_id": run_id, "prompt": prompt}) as lf_observation:
            cached = cache.get(cache_key)
            if cached:
                db_run.selected_tool = cached["selected_tool"]
                db_run.response_text = cached["response"]
                with observed_step(db, run_id, "cache-hit", "cache", {"backend": cache.backend}):
                    pass
            else:
                state: AgentState = {
                    "run_id": run_id,
                    "prompt": prompt,
                    "selected_tool": "",
                    "response": "",
                }

                with observed_step(
                    db,
                    run_id,
                    "langgraph-workflow",
                    "agent-workflow",
                    {"prompt_length": len(prompt)},
                ) as workflow_detail:
                    state = agent_graph.invoke(state)
                    workflow_detail["selected_tool"] = state["selected_tool"]
                    workflow_detail["response_length"] = len(state["response"])

                db_run.selected_tool = state["selected_tool"]
                db_run.response_text = state["response"]
                cache.set(
                    cache_key,
                    {"selected_tool": state["selected_tool"], "response": state["response"]},
                )

            db_run.status = "completed"
            db_run.latency_ms = round((time.perf_counter() - started) * 1000, 3)
            db_run.quality_score = calculate_quality_score(
                db_run.response_text,
                db_run.status,
                db_run.latency_ms,
            )
            if lf_observation is not None:
                lf_observation.update(
                    output={
                        "response": db_run.response_text,
                        "quality_score": db_run.quality_score,
                    }
                )

    except Exception as exc:
        db_run.status = "failed"
        db_run.error_message = str(exc)
        db_run.latency_ms = round((time.perf_counter() - started) * 1000, 3)
        db_run.quality_score = 0.0

    db.commit()
    db.refresh(db_run)
    return db_run
