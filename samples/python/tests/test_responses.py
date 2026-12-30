import json

import httpx2
import pytest
from conftest import FakeFoundry, message, response_body

import first_response
import prompt_agent
import streaming
import structured_output


def test_first_response_sends_the_model_and_question(foundry: FakeFoundry) -> None:
    foundry.outputs = [[message("Hello")]]
    assert first_response.ask(foundry.client, "gpt-5-mini", "Hi?").output_text == "Hello"
    [body] = foundry.sent("POST", "/responses")
    assert (body["model"], body["input"]) == ("gpt-5-mini", "Hi?")


def serve_events(foundry: FakeFoundry, events: list[dict]) -> None:
    text = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
    foundry.routes[("POST", "/responses")] = lambda: httpx2.Response(
        200, text=text, headers={"content-type": "text/event-stream"}
    )


def delta(text: str) -> dict:
    return {
        "type": "response.output_text.delta",
        "delta": text,
        "item_id": "msg_1",
        "output_index": 0,
        "content_index": 0,
        "sequence_number": 0,
        "logprobs": [],
    }


def test_streaming_yields_each_piece(foundry: FakeFoundry) -> None:
    done = {
        "type": "response.completed",
        "sequence_number": 2,
        "response": response_body([message("Hello")]),
    }
    serve_events(foundry, [delta("Hel"), delta("lo"), done])
    assert list(streaming.stream_text(foundry.client, "gpt-5-mini", "Hi?")) == ["Hel", "lo"]
    assert foundry.sent("POST", "/responses")[0]["stream"] is True


@pytest.mark.parametrize(
    ("event_type", "extra", "expected"),
    [
        ("response.failed", {"error": {"code": "server_error", "message": "Broken"}}, "Broken"),
        (
            "response.incomplete",
            {"incomplete_details": {"reason": "max_output_tokens"}},
            "max_output_tokens",
        ),
    ],
)
def test_streaming_does_not_hide_a_broken_response(
    foundry: FakeFoundry, event_type: str, extra: dict, expected: str
) -> None:
    end = {"type": event_type, "sequence_number": 1, "response": response_body([]) | extra}
    serve_events(foundry, [delta("Hel"), end])
    with pytest.raises(RuntimeError, match=expected):
        list(streaming.stream_text(foundry.client, "gpt-5-mini", "Hi?"))


def test_structured_output_returns_a_typed_ticket(foundry: FakeFoundry) -> None:
    ticket = {"order_number": "1042", "category": "damaged", "summary": "Cracked base"}
    foundry.outputs = [[message(json.dumps(ticket))]]
    result = structured_output.read_ticket(foundry.client, "gpt-5-mini", "...")
    assert result == structured_output.SupportTicket.model_validate(ticket)
    [body] = foundry.sent("POST", "/responses")
    assert body["text"]["format"]["type"] == "json_schema"


def test_chat_keeps_one_conversation_and_deletes_it(foundry: FakeFoundry) -> None:
    foundry.outputs = [[message("One")], [message("Two")]]
    assert prompt_agent.chat(foundry.client, ["a", "b"]) == ["One", "Two"]
    assert [b["conversation"] for b in foundry.sent("POST", "/responses")] == ["conv_1", "conv_1"]
    assert foundry.calls[-1][:2] == ("DELETE", "/conversations/conv_1")
