"""A stand-in for Foundry: the real OpenAI client, talking to scripted replies."""

import json
from collections.abc import Callable
from typing import Any

import httpx2
import pytest
from openai import OpenAI


class FakeFoundry:
    """Replies to each POST /responses with the next scripted output, and records every call."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any]]] = []
        self.outputs: list[list[dict[str, Any]]] = []
        self.routes: dict[tuple[str, str], Callable[[], httpx2.Response]] = {}
        self.client = self.new_client()

    def new_client(self) -> OpenAI:
        return OpenAI(
            api_key="test",
            base_url="https://foundry.test/v1",
            max_retries=0,
            http_client=httpx2.Client(transport=httpx2.MockTransport(self._handle)),
        )

    def _handle(self, request: httpx2.Request) -> httpx2.Response:
        path = request.url.path.removeprefix("/v1")
        is_json = request.headers.get("content-type", "").startswith("application/json")
        body = json.loads(request.content) if is_json and request.content else {}
        self.calls.append((request.method, path, body))

        if route := self.routes.get((request.method, path)):
            return route()
        if (request.method, path) == ("POST", "/conversations"):
            return httpx2.Response(200, json={"id": "conv_1", "object": "conversation"})
        if (request.method, path) == ("POST", "/responses"):
            return httpx2.Response(200, json=response_body(self.outputs.pop(0)))
        if request.method == "DELETE":
            return httpx2.Response(200, json={"id": path.rsplit("/", 1)[-1], "deleted": True})
        raise AssertionError(f"Unexpected call: {request.method} {path}")

    def sent(self, method: str, path: str) -> list[dict[str, Any]]:
        return [body for m, p, body in self.calls if (m, p) == (method, path)]


def response_body(output: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "id": "resp_1",
        "object": "response",
        "created_at": 0,
        "model": "test-model",
        "status": "completed",
        "output": output,
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def message(text: str, annotations: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    part = {"type": "output_text", "text": text, "annotations": annotations or []}
    return {
        "id": "msg_1",
        "type": "message",
        "role": "assistant",
        "status": "completed",
        "content": [part],
    }


@pytest.fixture
def foundry() -> FakeFoundry:
    return FakeFoundry()
