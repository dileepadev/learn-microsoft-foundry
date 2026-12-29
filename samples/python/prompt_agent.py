"""Create a prompt agent and hold a two-turn conversation with it.

Course: docs/05-agents.md
"""

from azure.ai.projects.models import PromptAgentDefinition
from openai import OpenAI

from common import load_settings, open_project, temporary_agent

QUESTIONS = [
    "I have two free days in Kandy. What should I see first?",
    "Is that easy to reach by train?",  # Only makes sense with the first turn in view.
]


def chat(openai: OpenAI, questions: list[str]) -> list[str]:
    """Ask each question in one conversation, so later turns can refer to earlier ones."""
    conversation = openai.conversations.create()
    try:
        return [
            openai.responses.create(conversation=conversation.id, input=question).output_text
            for question in questions
        ]
    finally:
        openai.conversations.delete(conversation_id=conversation.id)


def main() -> None:
    settings = load_settings()
    definition = PromptAgentDefinition(
        model=settings.model,
        instructions="You are a travel guide for Sri Lanka. Keep answers under 80 words.",
    )
    with (
        open_project(settings) as project,
        temporary_agent(project, "travel-guide", definition) as agent,
        project.get_openai_client(agent_name=agent.name) as openai,
    ):
        for question, answer in zip(QUESTIONS, chat(openai, QUESTIONS), strict=True):
            print(f"\nYou:   {question}\nAgent: {answer}")


if __name__ == "__main__":
    main()
