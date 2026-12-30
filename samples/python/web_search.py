"""Answer from the public web and list the sources.

Web search can cost extra and can send data outside the Azure compliance boundary.
Do not put private data in the question.

Course: docs/06-tools.md
"""

from azure.ai.projects.models import PromptAgentDefinition, WebSearchTool
from openai.types.responses import Response

from common import load_settings, open_project, temporary_agent


def sources(response: Response) -> list[tuple[str, str]]:
    """Return (title, url) for every page the answer cites, once each, in order."""
    found: dict[str, str] = {}
    for item in response.output:
        if item.type != "message":
            continue
        for part in item.content:
            if part.type != "output_text":
                continue
            for note in part.annotations:
                if note.type == "url_citation":
                    found.setdefault(note.url, note.title)
    return [(title, url) for url, title in found.items()]


def main() -> None:
    settings = load_settings()
    definition = PromptAgentDefinition(
        model=settings.model,
        instructions="Search the web, answer in three sentences, and cite your sources.",
        tools=[WebSearchTool(search_context_size="low")],
    )
    with (
        open_project(settings) as project,
        temporary_agent(project, "web-researcher", definition) as agent,
        project.get_openai_client(agent_name=agent.name) as openai,
    ):
        response = openai.responses.create(input="What is new in Microsoft Foundry this month?")
        print(response.output_text)
        for title, url in sources(response):
            print(f"- {title}: {url}")


if __name__ == "__main__":
    main()
