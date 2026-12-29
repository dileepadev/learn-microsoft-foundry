from types import SimpleNamespace
from typing import Any, cast

import pytest
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition

import common

ENDPOINT = "https://res.services.ai.azure.com/api/projects/demo"


@pytest.fixture(autouse=True)
def no_dotenv(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the tests away from a real .env file and real settings."""
    monkeypatch.setattr(common, "load_dotenv", lambda *_: False)
    monkeypatch.delenv("FOUNDRY_PROJECT_ENDPOINT", raising=False)
    monkeypatch.delenv("FOUNDRY_MODEL_NAME", raising=False)


def test_settings_are_read_and_trimmed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FOUNDRY_PROJECT_ENDPOINT", f" {ENDPOINT}/ ")
    monkeypatch.setenv("FOUNDRY_MODEL_NAME", "gpt-5-mini")
    assert common.load_settings() == common.Settings(ENDPOINT, "gpt-5-mini")


def test_missing_settings_explain_what_to_do() -> None:
    with pytest.raises(SystemExit, match="Copy .env.example"):
        common.load_settings()


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://res.openai.azure.com",
        "https://<your-resource>.services.ai.azure.com/api/projects/<your-project>",
    ],
)
def test_wrong_endpoint_is_rejected(monkeypatch: pytest.MonkeyPatch, endpoint: str) -> None:
    monkeypatch.setenv("FOUNDRY_PROJECT_ENDPOINT", endpoint)
    monkeypatch.setenv("FOUNDRY_MODEL_NAME", "gpt-5-mini")
    with pytest.raises(SystemExit, match="project endpoint"):
        common.load_settings()


class FakeAgents:
    def __init__(self) -> None:
        self.live: set[str] = set()

    def create_version(self, *, agent_name: str, definition: Any) -> SimpleNamespace:
        self.live.add(agent_name)
        return SimpleNamespace(name=agent_name, version="1")

    def delete(self, *, agent_name: str) -> None:
        self.live.remove(agent_name)


def test_agent_is_unique_and_deleted_even_when_the_run_fails() -> None:
    agents = FakeAgents()
    project = cast(AIProjectClient, SimpleNamespace(agents=agents))
    definition = PromptAgentDefinition(model="gpt-5-mini")
    with (
        common.temporary_agent(project, "demo", definition) as first,
        common.temporary_agent(project, "demo", definition) as second,
    ):
        assert first.name != second.name
        assert agents.live == {first.name, second.name}

    with (
        pytest.raises(ValueError, match="boom"),
        common.temporary_agent(project, "demo", definition),
    ):
        raise ValueError("boom")
    assert agents.live == set()
