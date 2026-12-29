import json
from pathlib import Path

import httpx2
import pytest
from conftest import FakeFoundry, message

import file_search
import function_tool
import mcp_tool
import web_search


def function_call(arguments: str, name: str = "get_order_status") -> dict:
    return {
        "id": "fc_1",
        "type": "function_call",
        "call_id": "call_1",
        "name": name,
        "arguments": arguments,
        "status": "completed",
    }


def approval_request() -> dict:
    return {
        "id": "mcpr_1",
        "type": "mcp_approval_request",
        "server_label": "microsoft-learn",
        "name": "microsoft_docs_search",
        "arguments": '{"query": "toolbox"}',
    }


@pytest.mark.parametrize(
    ("name", "arguments", "expected"),
    [
        ("get_order_status", '{"order_number": "1042"}', "shipped"),
        ("get_order_status", '{"order_number": "9999"}', "There is no order 9999."),
        ("get_order_status", "not json", "order_number is required."),
        ("get_order_status", "{}", "order_number is required."),
        ("get_order_status", "[]", "order_number is required."),
        ("delete_everything", "{}", "Unknown function: delete_everything"),
    ],
)
def test_run_tool_checks_what_the_model_sends(name: str, arguments: str, expected: str) -> None:
    assert expected in json.loads(function_tool.run_tool(name, arguments)).values()


def test_function_result_goes_back_on_the_same_conversation(foundry: FakeFoundry) -> None:
    foundry.outputs = [[function_call('{"order_number": "1042"}')], [message("It has shipped.")]]
    assert function_tool.answer(foundry.client, "Where is 1042?") == "It has shipped."
    _, second = foundry.sent("POST", "/responses")
    [item] = second["input"]
    assert second["conversation"] == "conv_1"
    assert (item["type"], item["call_id"]) == ("function_call_output", "call_1")
    assert json.loads(item["output"])["status"] == "shipped"
    assert foundry.calls[-1][:2] == ("DELETE", "/conversations/conv_1")


def test_function_loop_has_a_limit(foundry: FakeFoundry) -> None:
    foundry.outputs = [[function_call("{}")]] * (function_tool.MAX_ROUNDS + 1)
    with pytest.raises(RuntimeError, match="still calling functions"):
        function_tool.answer(foundry.client, "?")
    assert foundry.calls[-1][:2] == ("DELETE", "/conversations/conv_1")


@pytest.mark.parametrize("allowed", [True, False])
def test_mcp_call_waits_for_the_decision(foundry: FakeFoundry, allowed: bool) -> None:
    foundry.outputs = [[approval_request()], [message("Done.")]]
    asked: list[tuple[str, str, str]] = []

    def approve(server: str, tool: str, arguments: str) -> bool:
        asked.append((server, tool, arguments))
        return allowed

    assert mcp_tool.answer(foundry.client, "?", approve) == "Done."
    assert asked == [("microsoft-learn", "microsoft_docs_search", '{"query": "toolbox"}')]
    [item] = foundry.sent("POST", "/responses")[1]["input"]
    assert (item["approval_request_id"], item["approve"]) == ("mcpr_1", allowed)


@pytest.mark.parametrize(("typed", "allowed"), [("y", True), ("", False), ("no", False)])
def test_terminal_approval_defaults_to_no(
    monkeypatch: pytest.MonkeyPatch, typed: str, allowed: bool
) -> None:
    monkeypatch.setattr("builtins.input", lambda _: typed)
    assert mcp_tool.ask_in_terminal("server", "tool", "{}") is allowed


def test_web_sources_are_listed_once(foundry: FakeFoundry) -> None:
    def cite(url: str) -> dict:
        return {
            "type": "url_citation",
            "url": url,
            "title": url[-1].upper(),
            "start_index": 0,
            "end_index": 1,
        }

    notes = [cite("https://x.test/a"), cite("https://x.test/b"), cite("https://x.test/a")]
    foundry.outputs = [[message("Text", notes)]]
    response = foundry.client.responses.create(input="?")
    assert web_search.sources(response) == [("A", "https://x.test/a"), ("B", "https://x.test/b")]


def serve_vector_store(foundry: FakeFoundry, status: str) -> None:
    indexed = {
        "id": "file_1",
        "object": "vector_store.file",
        "created_at": 0,
        "status": status,
        "usage_bytes": 1,
        "vector_store_id": "vs_1",
        "last_error": {"code": "server_error", "message": "Bad file"}
        if status == "failed"
        else None,
    }
    foundry.routes |= {
        ("POST", "/vector_stores"): lambda: httpx2.Response(200, json={"id": "vs_1"}),
        ("POST", "/files"): lambda: httpx2.Response(200, json={"id": "file_1"}),
        ("POST", "/vector_stores/vs_1/files"): lambda: httpx2.Response(200, json=indexed),
        ("GET", "/vector_stores/vs_1/files/file_1"): lambda: httpx2.Response(200, json=indexed),
    }


def deleted(foundry: FakeFoundry) -> list[str]:
    return [path for method, path, _ in foundry.calls if method == "DELETE"]


def test_vector_store_and_file_are_deleted(foundry: FakeFoundry) -> None:
    serve_vector_store(foundry, "completed")
    with file_search.temporary_vector_store(foundry.client, file_search.DOCUMENT) as store_id:
        assert store_id == "vs_1"
        assert deleted(foundry) == []
    assert deleted(foundry) == ["/vector_stores/vs_1", "/files/file_1"]


def test_failed_indexing_is_reported_and_cleaned_up(foundry: FakeFoundry) -> None:
    serve_vector_store(foundry, "failed")
    with (
        pytest.raises(RuntimeError, match="Bad file"),
        file_search.temporary_vector_store(foundry.client, file_search.DOCUMENT),
    ):
        pass
    assert deleted(foundry) == ["/vector_stores/vs_1", "/files/file_1"]


def test_missing_document_still_removes_the_store(foundry: FakeFoundry) -> None:
    serve_vector_store(foundry, "completed")
    with (
        pytest.raises(FileNotFoundError),
        file_search.temporary_vector_store(foundry.client, Path("missing.md")),
    ):
        pass
    assert deleted(foundry) == ["/vector_stores/vs_1"]
