"""Run each sample from start to finish against scripted replies."""

import importlib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx2
import pytest
from conftest import FakeFoundry, message
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from test_observe import run_body
from test_responses import delta, serve_events
from test_tools import approval_request, function_call, serve_vector_store

import common

SAMPLES = sorted(
    path.stem for path in Path(common.__file__).parent.glob("*.py") if path.stem != "common"
)
TICKET = '{"order_number": "1042", "category": "damaged", "summary": "Cracked base"}'
OUTPUTS: dict[str, list[list[dict[str, Any]]]] = {
    "first_response": [[message("ok")]],
    "structured_output": [[message(TICKET)]],
    "prompt_agent": [[message("ok")], [message("ok")]],
    "function_tool": [[function_call('{"order_number": "1042"}')], [message("ok")]],
    "web_search": [[message("ok")]],
    "file_search": [[message("ok")], [message("ok")]],
    "mcp_tool": [[approval_request()], [message("ok")]],
    "tracing": [[message("ok")]],
}


class FakeProject:
    """Hands out agents and OpenAI clients, and remembers which agents still exist."""

    def __init__(self, foundry: FakeFoundry) -> None:
        self.foundry = foundry
        self.agents = self
        self.live: set[str] = set()
        self.created = 0

    def create_version(self, *, agent_name: str, definition: Any) -> SimpleNamespace:
        assert definition.model == "gpt-5-mini"
        self.live.add(agent_name)
        self.created += 1
        return SimpleNamespace(name=agent_name, version="1")

    def delete(self, *, agent_name: str) -> None:
        self.live.remove(agent_name)

    def get_openai_client(self, *, agent_name: str | None = None) -> Any:
        assert agent_name is None or agent_name in self.live
        return self.foundry.new_client()


@pytest.mark.parametrize("name", SAMPLES)
def test_sample_runs_and_leaves_no_agent_behind(
    name: str,
    foundry: FakeFoundry,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:

    foundry.outputs = list(OUTPUTS.get(name, []))
    if name == "streaming":
        serve_events(foundry, [delta("ok")])
    if name == "file_search":
        serve_vector_store(foundry, "completed")
    if name == "evaluate_agent":
        run = httpx2.Response(200, json=run_body("completed"))
        foundry.routes |= {
            ("POST", "/evals"): lambda: httpx2.Response(200, json={"id": "eval_1"}),
            ("POST", "/evals/eval_1/runs"): lambda: run,
            ("GET", "/evals/eval_1/runs/run_1"): lambda: run,
        }

    project = FakeProject(foundry)

    @contextmanager
    def open_project(_: common.Settings) -> Iterator[FakeProject]:
        yield project

    sample = importlib.import_module(name)
    monkeypatch.setattr(sample, "load_settings", lambda: common.Settings("unused", "gpt-5-mini"))
    monkeypatch.setattr(sample, "open_project", open_project)
    monkeypatch.setattr("builtins.input", lambda _: "y")
    exporter = InMemorySpanExporter()
    if name == "tracing":
        monkeypatch.setattr(sample, "ConsoleSpanExporter", lambda: exporter)

    sample.main()

    assert capsys.readouterr().out.strip()
    assert not foundry.outputs, "The sample did not use every scripted reply."
    assert project.live == set()
    uses_agent = name not in ("first_response", "streaming", "structured_output")
    assert project.created == (1 if uses_agent else 0)
    if name == "tracing":
        trace = " ".join(span.to_json() for span in exporter.get_finished_spans())
        assert "gen_ai.operation.name" in trace, "The SDK produced no spans of its own."
        assert "What does a trace show?" not in trace, "The trace must not record the prompt."
