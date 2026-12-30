"""Connect an agent to an MCP server and approve each tool call yourself.

The server is Microsoft Learn's own. It is public and needs no key.

Course: docs/06-tools.md
"""

from collections.abc import Callable

from azure.ai.projects.models import MCPTool, PromptAgentDefinition
from openai import OpenAI
from openai.types.responses.response_input_param import McpApprovalResponse, ResponseInputParam

from common import load_settings, open_project, temporary_agent

LEARN_SERVER = "https://learn.microsoft.com/api/mcp"
MAX_ROUNDS = 8

# Given the server, the tool and its arguments, decide whether the call may go ahead.
Approver = Callable[[str, str, str], bool]


def ask_in_terminal(server: str, tool: str, arguments: str) -> bool:
    print(f"\nThe agent wants to call {tool} on {server} with:\n{arguments}")
    return input("Allow this call? [y/N] ").strip().lower() == "y"


def answer(openai: OpenAI, question: str, approve: Approver) -> str:
    """Ask the question and put every tool call to `approve` before it runs."""
    conversation = openai.conversations.create()
    try:
        response = openai.responses.create(conversation=conversation.id, input=question)
        for _ in range(MAX_ROUNDS):
            decisions: ResponseInputParam = [
                McpApprovalResponse(
                    type="mcp_approval_response",
                    approval_request_id=item.id,
                    approve=approve(item.server_label, item.name, item.arguments),
                )
                for item in response.output
                if item.type == "mcp_approval_request"
            ]
            if not decisions:
                return response.output_text
            response = openai.responses.create(conversation=conversation.id, input=decisions)
        raise RuntimeError(f"The agent was still asking for approval after {MAX_ROUNDS} rounds.")
    finally:
        openai.conversations.delete(conversation_id=conversation.id)


def main() -> None:
    settings = load_settings()
    definition = PromptAgentDefinition(
        model=settings.model,
        instructions="Answer from Microsoft Learn and link the pages you used.",
        tools=[
            MCPTool(
                server_label="microsoft-learn",
                server_url=LEARN_SERVER,
                require_approval="always",
            )
        ],
    )
    with (
        open_project(settings) as project,
        temporary_agent(project, "learn-helper", definition) as agent,
        project.get_openai_client(agent_name=agent.name) as openai,
    ):
        print(answer(openai, "What is a toolbox in Microsoft Foundry?", ask_in_terminal))


if __name__ == "__main__":
    main()
