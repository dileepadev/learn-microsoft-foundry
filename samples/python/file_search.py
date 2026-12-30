"""Answer questions from your own document.

File search charges for vector storage, so this sample deletes the store and the file.

Course: docs/07-knowledge.md
"""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from azure.ai.projects.models import FileSearchTool, PromptAgentDefinition
from openai import OpenAI

from common import load_settings, open_project, temporary_agent

DOCUMENT = Path(__file__).parent / "data" / "leave-policy.md"


@contextmanager
def temporary_vector_store(openai: OpenAI, document: Path) -> Iterator[str]:
    """Upload and index one document, yield the store's ID, then delete the store and the file."""
    store = openai.vector_stores.create(name="leave-policy")
    file_id = None
    try:
        with document.open("rb") as file:
            file_id = openai.files.create(file=file, purpose="assistants").id
        indexed = openai.vector_stores.files.create_and_poll(
            file_id=file_id, vector_store_id=store.id
        )
        if indexed.status != "completed":
            reason = indexed.last_error.message if indexed.last_error else indexed.status
            raise RuntimeError(f"Could not index {document.name}: {reason}")
        yield store.id
    finally:
        openai.vector_stores.delete(vector_store_id=store.id)
        if file_id:
            openai.files.delete(file_id=file_id)


def main() -> None:
    settings = load_settings()
    with (
        open_project(settings) as project,
        project.get_openai_client() as files_client,
        temporary_vector_store(files_client, DOCUMENT) as store_id,
    ):
        definition = PromptAgentDefinition(
            model=settings.model,
            instructions=(
                "Answer only from the leave policy. "
                "If the policy does not cover the question, say so."
            ),
            tools=[FileSearchTool(vector_store_ids=[store_id])],
        )
        with (
            temporary_agent(project, "policy-helper", definition) as agent,
            project.get_openai_client(agent_name=agent.name) as openai,
        ):
            for question in ("How many days carry over?", "Do I get a company car?"):
                response = openai.responses.create(input=question)
                print(f"\nYou:   {question}\nAgent: {response.output_text}")


if __name__ == "__main__":
    main()
