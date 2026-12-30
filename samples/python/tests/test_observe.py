from types import SimpleNamespace
from typing import cast

import httpx2
import pytest
from azure.ai.projects.models import AgentVersionDetails
from conftest import FakeFoundry

import evaluate_agent


def run_body(status: str) -> dict:
    return {
        "id": "run_1",
        "object": "eval.run",
        "eval_id": "eval_1",
        "status": status,
        "report_url": "https://ai.azure.com/report",
        "error": {"code": "bad", "message": "No quota"},
        "per_testing_criteria_results": [
            {"testing_criteria": "coherence", "passed": 3, "failed": 0}
        ],
    }


def serve_run(foundry: FakeFoundry, *statuses: str) -> None:
    remaining = list(statuses)
    foundry.routes[("GET", "/evals/eval_1/runs/run_1")] = lambda: httpx2.Response(
        200, json=run_body(remaining.pop(0) if len(remaining) > 1 else remaining[0])
    )


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(evaluate_agent.time, "sleep", lambda _: None)


def test_run_targets_the_agent_version_with_every_question(foundry: FakeFoundry) -> None:
    foundry.routes |= {
        ("POST", "/evals"): lambda: httpx2.Response(200, json={"id": "eval_1"}),
        ("POST", "/evals/eval_1/runs"): lambda: httpx2.Response(200, json=run_body("queued")),
    }
    agent = cast(AgentVersionDetails, SimpleNamespace(name="demo", version="3"))
    ids = evaluate_agent.start_run(foundry.client, agent, "gpt-5-mini", ["a", "b"])
    assert ids == ("eval_1", "run_1")

    [created] = foundry.sent("POST", "/evals")
    evaluators = [c["evaluator_name"] for c in created["testing_criteria"]]
    assert evaluators == ["builtin.coherence", "builtin.violence"]
    [run] = foundry.sent("POST", "/evals/eval_1/runs")
    source = run["data_source"]
    assert source["target"] == {"type": "azure_ai_agent", "name": "demo", "version": "3"}
    assert [row["item"]["query"] for row in source["source"]["content"]] == ["a", "b"]


def test_wait_returns_the_finished_run(foundry: FakeFoundry) -> None:
    serve_run(foundry, "queued", "in_progress", "completed")
    run = evaluate_agent.wait_for_run(foundry.client, "eval_1", "run_1")
    assert run.per_testing_criteria_results[0].passed == 3


def test_failed_run_raises_with_the_reason(foundry: FakeFoundry) -> None:
    serve_run(foundry, "failed")
    with pytest.raises(RuntimeError, match="No quota"):
        evaluate_agent.wait_for_run(foundry.client, "eval_1", "run_1")


def test_stuck_run_times_out(foundry: FakeFoundry, monkeypatch: pytest.MonkeyPatch) -> None:
    serve_run(foundry, "in_progress")
    monkeypatch.setattr(evaluate_agent, "TIMEOUT_SECONDS", -1)
    with pytest.raises(TimeoutError, match="still in_progress"):
        evaluate_agent.wait_for_run(foundry.client, "eval_1", "run_1")
