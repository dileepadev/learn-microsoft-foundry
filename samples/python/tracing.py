"""Print the trace of one agent run to the terminal.

Client-side tracing is experimental, so its span names and attributes can change.
Prompts and answers are left out of the trace unless you turn on content recording.

Course: docs/08-trace-and-evaluate.md
"""

import os

from azure.ai.projects.models import PromptAgentDefinition
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.core.settings import settings as azure_settings
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor, SpanExporter

from common import load_settings, open_project, temporary_agent


def enable_tracing(exporter: SpanExporter) -> None:
    # The instrumentor does nothing unless this is set before it runs.
    os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"
    # Without this line the Azure SDK creates no spans, and gives no error either.
    azure_settings.tracing_implementation = "opentelemetry"
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    AIProjectInstrumentor().instrument()


def main() -> None:
    settings = load_settings()
    enable_tracing(ConsoleSpanExporter())
    definition = PromptAgentDefinition(model=settings.model, instructions="Answer in one sentence.")
    with (
        trace.get_tracer(__name__).start_as_current_span("tracing-sample"),
        open_project(settings) as project,
        temporary_agent(project, "traced-agent", definition) as agent,
        project.get_openai_client(agent_name=agent.name) as openai,
    ):
        print(openai.responses.create(input="What does a trace show?").output_text)


if __name__ == "__main__":
    main()
