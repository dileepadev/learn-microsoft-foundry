# The course

Ten short modules that take you from "what is Foundry?" to an agent you can test, protect, and pay for with open eyes.

Every page was checked against Microsoft Learn on 30 December 2026. Foundry changes quickly, so each module shows its own date and links to the official pages.

## Before you start

You need:

- An Azure subscription with pay-as-you-go billing. The free tier has no quota for the model used here.
- Python 3.11 or later and [uv](https://docs.astral.sh/uv/) for the samples.
- Basic Python. You do not need to know machine learning.

You can read every module without an Azure account.

## Modules

| Module | You will be able to | Sample |
| --- | --- | --- |
| [1. What Microsoft Foundry is](01-what-is-foundry.md) | Name the parts and the current terms | |
| [2. Set up a project and access](02-setup-and-access.md) | Create a project, deploy a model, and fix access errors | |
| [3. Choose and deploy a model](03-models.md) | Pick a model and deployment type, and plan for retirement | |
| [4. Call a model with the Responses API](04-responses-api.md) | Call, stream, get typed data, and keep a conversation | [first_response](../samples/python/first_response.py), [streaming](../samples/python/streaming.py), [structured_output](../samples/python/structured_output.py) |
| [5. Build an agent](05-agents.md) | Create an agent and manage its versions | [prompt_agent](../samples/python/prompt_agent.py) |
| [6. Give an agent tools](06-tools.md) | Add functions, web search, and MCP servers safely | [function_tool](../samples/python/function_tool.py), [web_search](../samples/python/web_search.py), [mcp_tool](../samples/python/mcp_tool.py) |
| [7. Ground answers in your data](07-knowledge.md) | Make an agent answer from your documents | [file_search](../samples/python/file_search.py) |
| [8. Trace and evaluate](08-trace-and-evaluate.md) | See what happened, and measure quality | [tracing](../samples/python/tracing.py), [evaluate_agent](../samples/python/evaluate_agent.py) |
| [9. Guardrails and security](09-guardrails-and-security.md) | Limit the damage from hostile prompts | |
| [10. Cost, limits, and clean-up](10-cost-and-cleanup.md) | Spend less, handle 429 errors, and delete everything | |

## Which modules do you need?

- **New to Foundry:** go in order.
- **You only want to call a model:** 2, 3, 4, and 10.
- **You already use Foundry and want better agents:** 6, 7, 8, and 9.
- **You know the classic portal or the Assistants API:** start with [Coming from the classic portal](coming-from-classic.md).

## Also here

- [Glossary](glossary.md)
- [Coming from the classic portal](coming-from-classic.md)
- [How to run the samples](../samples/python/README.md)

## About previews

Some features are marked **(preview)**. A preview has no service agreement, and it can change or disappear. It is fine for learning, but Microsoft does not recommend it for production.
