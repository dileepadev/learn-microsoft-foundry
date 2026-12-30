"""Get typed data back instead of free text.

Course: docs/04-responses-api.md
"""

from typing import Literal

from openai import OpenAI
from pydantic import BaseModel

from common import load_settings, open_project

MESSAGE = """Hi, I ordered a desk lamp last week (order 1042) and it arrived with a cracked base.
Could you send a new one before Friday? Thanks, Sam"""


class SupportTicket(BaseModel):
    order_number: str | None
    category: Literal["damaged", "late", "refund", "other"]
    summary: str


def read_ticket(openai: OpenAI, model: str, message: str) -> SupportTicket:
    response = openai.responses.parse(
        model=model,
        instructions="Turn the customer's message into a support ticket.",
        input=message,
        text_format=SupportTicket,
    )
    if response.output_parsed is None:
        raise RuntimeError(f"The model did not return a ticket: {response.output_text}")
    return response.output_parsed


def main() -> None:
    settings = load_settings()
    with open_project(settings) as project, project.get_openai_client() as openai:
        print(read_ticket(openai, settings.model, MESSAGE).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
