# Python samples

Ten small programs that go with the [course](../../docs/README.md). Each one shows a single idea and can run on its own.

## Before you start

You need:

- A Foundry project with a deployed chat model.
- The **Foundry User** role on that project.
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), signed in with `az login`.
- Python 3.11 or later and [uv](https://docs.astral.sh/uv/getting-started/installation/).

### Which model to deploy

Start with `gpt-5-mini`, the model in Microsoft's own quickstart. Two limits to know, both checked on 30 December 2026:

- **Free and student subscriptions:** Azure gives them no quota for `gpt-5-mini`. The free tier lists `gpt-4.1-mini`, but that model is closed to subscriptions that never used it. Plan on a [pay-as-you-go subscription](https://learn.microsoft.com/azure/foundry/openai/quotas-limits).
- **Function calling:** Microsoft's [tool support table](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#tool-support-by-region-and-model) does not list it for `gpt-5-mini` agents. If `function_tool.py` fails with a tool error, deploy `gpt-5.1`, which the table lists for every tool used here.

## Set up

From this folder, install the packages:

```bash
uv sync
```

Copy the settings file, then put your project endpoint and deployment name in it:

```bash
cp .env.example .env
```

Run the first sample:

```bash
uv run first_response.py
```

You should see a two-sentence answer and a token count.

## The samples

| File | What it shows | Extra cost or data to know about |
| --- | --- | --- |
| [first_response.py](first_response.py) | One question to a model with the Responses API | |
| [streaming.py](streaming.py) | Printing text as it arrives | |
| [structured_output.py](structured_output.py) | Typed data instead of free text | |
| [prompt_agent.py](prompt_agent.py) | A prompt agent and a two-turn conversation | |
| [function_tool.py](function_tool.py) | An agent that calls your own Python function | |
| [web_search.py](web_search.py) | Answers from the web, with sources | Search can be charged. Data can leave the Azure compliance boundary. |
| [mcp_tool.py](mcp_tool.py) | An MCP server, with you approving each call | Your question goes to the Microsoft Learn MCP server. |
| [file_search.py](file_search.py) | Answers from your own document | Vector storage is charged while the store exists. |
| [tracing.py](tracing.py) | The trace of one run, printed to the terminal | |
| [evaluate_agent.py](evaluate_agent.py) | Scoring an agent with built-in evaluators | Uses tokens for the agent and for the judge model. |

Every sample uses model tokens. `common.py` holds the setup they share.

## What gets cleaned up

The samples delete the agents, conversations, files, and vector stores they create, even when a run fails. If you stop a sample by force, check **Build** in the portal for leftovers.

Two things stay:

- `evaluate_agent.py` keeps its evaluation so that you can open the report.
- The service keeps stored responses for a while. In the basic agent setup, that is 60 days.

## If something goes wrong

| Message | Likely cause |
| --- | --- |
| `DefaultAzureCredential failed to retrieve a token` | You are not signed in. Run `az login`. |
| `401` or `403` | Your account has no Foundry role on the project. Owner and Contributor are not enough. |
| `404` for the model | `FOUNDRY_MODEL_NAME` is not the name of a deployment in this project. |
| `429` | You reached the deployment's rate limit. Wait, or raise its capacity. |
| A tool is not supported | Not every model and region supports every tool. Check [tool support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#tool-support-by-region-and-model). |

## Check your changes

These checks run without an Azure account. They are the same ones CI runs.

```bash
uv run ruff check .
```

```bash
uv run ruff format --check .
```

```bash
uv run pyright
```

```bash
uv run pytest
```

The tests use the real SDKs with scripted replies. They check what the samples send and how they handle the answers. They do not check how a live model behaves.
