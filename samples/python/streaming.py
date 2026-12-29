"""Print a response while the model is still writing it.

Course: docs/04-responses-api.md
"""

from collections.abc import Iterator

from openai import OpenAI

from common import load_settings, open_project


def stream_text(openai: OpenAI, model: str, question: str) -> Iterator[str]:
    """Yield each piece of text as it arrives, and raise if the response does not finish."""
    with openai.responses.create(model=model, input=question, stream=True) as events:
        for event in events:
            if event.type == "response.output_text.delta":
                yield event.delta
            elif event.type == "response.failed":
                error = event.response.error
                raise RuntimeError(error.message if error else "The response failed.")
            elif event.type == "response.incomplete":
                details = event.response.incomplete_details
                raise RuntimeError(f"Incomplete: {details.reason if details else 'unknown'}")
            elif event.type == "error":
                raise RuntimeError(event.message)


def main() -> None:
    settings = load_settings()
    with open_project(settings) as project, project.get_openai_client() as openai:
        for text in stream_text(openai, settings.model, "Explain tokens in one paragraph."):
            print(text, end="", flush=True)
        print()


if __name__ == "__main__":
    main()
