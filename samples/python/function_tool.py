"""Let an agent call a Python function that runs on your machine.

Course: docs/06-tools.md
"""

import json

from azure.ai.projects.models import FunctionTool, PromptAgentDefinition
from openai import OpenAI
from openai.types.responses.response_input_param import FunctionCallOutput, ResponseInputParam

from common import load_settings, open_project, temporary_agent

ORDERS = {"1042": "shipped", "1043": "waiting for payment"}
MAX_ROUNDS = 5

ORDER_STATUS_TOOL = FunctionTool(
    name="get_order_status",
    description="Look up the delivery status of one order.",
    parameters={
        "type": "object",
        "properties": {
            "order_number": {"type": "string", "description": "Four digits, for example 1042."}
        },
        "required": ["order_number"],
        "additionalProperties": False,
    },
    strict=True,
)


def get_order_status(order_number: str) -> dict[str, str]:
    status = ORDERS.get(order_number)
    if status is None:
        return {"error": f"There is no order {order_number}."}
    return {"order_number": order_number, "status": status}


def run_tool(name: str, arguments: str) -> str:
    """Run the function the model asked for. Its arguments are untrusted input, so check them."""
    if name != ORDER_STATUS_TOOL.name:
        return json.dumps({"error": f"Unknown function: {name}"})
    try:
        order_number = json.loads(arguments)["order_number"]
    except (json.JSONDecodeError, KeyError, TypeError):
        return json.dumps({"error": "order_number is required."})
    return json.dumps(get_order_status(str(order_number)))


def answer(openai: OpenAI, question: str) -> str:
    """Ask the question, run any functions the model requests, and return the final text."""
    conversation = openai.conversations.create()
    try:
        response = openai.responses.create(conversation=conversation.id, input=question)
        for _ in range(MAX_ROUNDS):
            outputs: ResponseInputParam = [
                FunctionCallOutput(
                    type="function_call_output",
                    call_id=item.call_id,
                    output=run_tool(item.name, item.arguments),
                )
                for item in response.output
                if item.type == "function_call"
            ]
            if not outputs:
                return response.output_text
            response = openai.responses.create(conversation=conversation.id, input=outputs)
        raise RuntimeError(f"The agent was still calling functions after {MAX_ROUNDS} rounds.")
    finally:
        openai.conversations.delete(conversation_id=conversation.id)


def main() -> None:
    settings = load_settings()
    definition = PromptAgentDefinition(
        model=settings.model,
        instructions="Help customers with their orders. Look up the status, never guess it.",
        tools=[ORDER_STATUS_TOOL],
    )
    with (
        open_project(settings) as project,
        temporary_agent(project, "order-helper", definition) as agent,
        project.get_openai_client(agent_name=agent.name) as openai,
    ):
        print(answer(openai, "Where are my orders 1042 and 9999?"))


if __name__ == "__main__":
    main()
