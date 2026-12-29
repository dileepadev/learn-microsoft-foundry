"""Score an agent's answers with built-in evaluators.

The run calls your agent once per question and a judge model once per question and
AI-assisted evaluator, so it uses tokens for both. The evaluation stays in your project
so that you can open its report.

The OpenAI package prints a DeprecationWarning here. It is about OpenAI's own Evals API.
This sample calls the evaluation service that Foundry runs at your project endpoint.

Course: docs/08-trace-and-evaluate.md
"""

import time

from azure.ai.projects.models import (
    AgentVersionDetails,
    AzureAIAgentTargetParam,
    PromptAgentDefinition,
    TestingCriterionAzureAIEvaluator,
)
from openai import OpenAI
from openai.types.eval_create_params import DataSourceConfigCustom
from openai.types.evals import RunRetrieveResponse

from common import load_settings, open_project, temporary_agent

QUESTIONS = [
    "What is the difference between a model and a deployment?",
    "When should I use an agent instead of calling a model directly?",
    "What does a token cost me?",
]
POLL_SECONDS = 5
TIMEOUT_SECONDS = 15 * 60


def criteria(judge_model: str) -> list[TestingCriterionAzureAIEvaluator]:
    mapping = {"query": "{{item.query}}", "response": "{{sample.output_text}}"}
    return [
        TestingCriterionAzureAIEvaluator(
            type="azure_ai_evaluator",
            name="coherence",
            evaluator_name="builtin.coherence",
            initialization_parameters={"deployment_name": judge_model},
            data_mapping=mapping,
        ),
        TestingCriterionAzureAIEvaluator(
            type="azure_ai_evaluator",
            name="violence",
            evaluator_name="builtin.violence",
            data_mapping=mapping,
        ),
    ]


def start_run(
    openai: OpenAI, agent: AgentVersionDetails, judge_model: str, questions: list[str]
) -> tuple[str, str]:
    """Create the evaluation, start one run against the agent, and return both IDs."""
    evaluation = openai.evals.create(
        name=f"{agent.name} quality",
        data_source_config=DataSourceConfigCustom(
            type="custom",
            item_schema={
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
            include_sample_schema=True,
        ),
        testing_criteria=criteria(judge_model),  # type: ignore[arg-type]
    )
    run = openai.evals.runs.create(
        eval_id=evaluation.id,
        name="first run",
        data_source={  # type: ignore[arg-type]
            "type": "azure_ai_target_completions",
            "source": {
                "type": "file_content",
                "content": [{"item": {"query": question}} for question in questions],
            },
            "input_messages": {
                "type": "template",
                "template": [
                    {
                        "type": "message",
                        "role": "user",
                        "content": {"type": "input_text", "text": "{{item.query}}"},
                    }
                ],
            },
            "target": AzureAIAgentTargetParam(
                type="azure_ai_agent", name=agent.name, version=agent.version
            ),
        },
    )
    return evaluation.id, run.id


def wait_for_run(openai: OpenAI, eval_id: str, run_id: str) -> RunRetrieveResponse:
    """Poll until the run ends. Raise if it fails, is cancelled, or takes too long."""
    deadline = time.monotonic() + TIMEOUT_SECONDS
    while True:
        run = openai.evals.runs.retrieve(run_id=run_id, eval_id=eval_id)
        if run.status == "completed":
            return run
        if run.status in ("failed", "canceled", "cancelled"):
            raise RuntimeError(f"The evaluation run ended as {run.status}: {run.error}")
        if time.monotonic() > deadline:
            raise TimeoutError(f"The run was still {run.status} after {TIMEOUT_SECONDS} seconds.")
        time.sleep(POLL_SECONDS)


def main() -> None:
    settings = load_settings()
    definition = PromptAgentDefinition(
        model=settings.model,
        instructions="Explain Microsoft Foundry to beginners in under 100 words.",
    )
    with (
        open_project(settings) as project,
        temporary_agent(project, "evaluated-agent", definition) as agent,
        project.get_openai_client() as openai,
    ):
        eval_id, run_id = start_run(openai, agent, settings.model, QUESTIONS)
        run = wait_for_run(openai, eval_id, run_id)
        for result in run.per_testing_criteria_results:
            print(f"{result.testing_criteria}: {result.passed} passed, {result.failed} failed")
        print(f"Report: {run.report_url}")


if __name__ == "__main__":
    main()
