"""Shared setup: settings, the project client, and agents that delete themselves."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import AgentVersionDetails, PromptAgentDefinition
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """The two values every sample needs."""

    endpoint: str
    model: str


def load_settings() -> Settings:
    """Read the settings from the environment, or from the .env file next to this one."""
    load_dotenv(Path(__file__).with_name(".env"))
    endpoint = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "").strip().rstrip("/")
    model = os.environ.get("FOUNDRY_MODEL_NAME", "").strip()

    if not endpoint or not model:
        raise SystemExit(
            "Set FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL_NAME. "
            "Copy .env.example to .env and fill in both values."
        )
    if "<" in endpoint or "/api/projects/" not in endpoint:
        raise SystemExit(
            "FOUNDRY_PROJECT_ENDPOINT must be your project endpoint, in the form "
            "https://<resource>.services.ai.azure.com/api/projects/<project>."
        )
    return Settings(endpoint=endpoint, model=model)


@contextmanager
def open_project(settings: Settings) -> Iterator[AIProjectClient]:
    """Open a project client that signs in with Microsoft Entra ID, for example `az login`."""
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=settings.endpoint, credential=credential) as project,
    ):
        yield project


@contextmanager
def temporary_agent(
    project: AIProjectClient, name: str, definition: PromptAgentDefinition
) -> Iterator[AgentVersionDetails]:
    """Create an agent for one run and delete it afterwards, even if the run fails.

    The random suffix keeps the sample away from any agent you already have.
    """
    agent = project.agents.create_version(
        agent_name=f"{name}-{uuid4().hex[:8]}", definition=definition
    )
    print(f"Created agent {agent.name}, version {agent.version}")
    try:
        yield agent
    finally:
        project.agents.delete(agent_name=agent.name)
        print(f"Deleted agent {agent.name}")
