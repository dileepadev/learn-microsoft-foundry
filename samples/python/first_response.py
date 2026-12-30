"""Ask a model one question with the Responses API. No agent is involved.

Course: docs/04-responses-api.md
"""

from openai import OpenAI
from openai.types.responses import Response

from common import load_settings, open_project


def ask(openai: OpenAI, model: str, question: str) -> Response:
    return openai.responses.create(
        model=model,
        instructions="Answer in two sentences, for someone new to Azure.",
        input=question,
    )


def main() -> None:
    settings = load_settings()
    with open_project(settings) as project, project.get_openai_client() as openai:
        response = ask(openai, settings.model, "What is a model deployment?")
        print(response.output_text)
        if response.usage:
            print(f"\nTokens: {response.usage.input_tokens} in, {response.usage.output_tokens} out")


if __name__ == "__main__":
    main()
