# Coming from the classic portal

Last checked: 30 December 2026

This page is for people who know Azure AI Studio, Azure AI Foundry (classic), or the Assistants API. It also helps when a tutorial does not match what you see.

## Is a tutorial out of date?

It is if you see any of these:

- `pip install azure-ai-inference`
- `AzureOpenAI(...)` with an `api-version` such as `2024-10-21`
- `create_agent()`, `create_thread()`, or `create_run()`
- An agent ID that starts with `asst_`
- A hub, or a hub-based project
- A connection string in place of a project endpoint

## What replaces what

| Classic | Current |
| --- | --- |
| Assistants API | Responses API and Agent Service |
| Assistant, or agent with an ID | Agent with a name and versions |
| Thread | Conversation |
| Message | Item |
| Run | Response |
| `create_agent()` | `agents.create_version()` with `PromptAgentDefinition` |
| `azure-ai-inference` | `openai` |
| `azure-ai-projects` 1.x | `azure-ai-projects` 2.x, which is not compatible with 1.x |
| `AzureOpenAI()` with a monthly `api-version` | `OpenAI()` with the v1 address |
| Hub-based project | Foundry project |
| Management center | **Manage** in the portal |
| Visual workflows | Microsoft Agent Framework |
| Prompt flow | Microsoft Agent Framework |

## Dates to know

| Date | What stopped, or will stop |
| --- | --- |
| 26 August 2026 | Assistants API |
| 26 August 2026 | `azure-ai-inference` |
| 15 October 2026 | Stored completions |
| 1 December 2026 | The visual workflow designer |
| 20 April 2027 | Prompt flow |

These are the dates Microsoft published. If you still depend on one of them, check its migration page for your options.

## The same task, before and after

Before:

```python
agent = project.agents.create_agent(model="gpt-4o", name="helper", instructions="...")
thread = project.agents.threads.create()
project.agents.messages.create(thread_id=thread.id, role="user", content="Hello")
run = project.agents.runs.create_and_process(thread_id=thread.id, agent_id=agent.id)
messages = project.agents.messages.list(thread_id=thread.id)
```

After:

```python
agent = project.agents.create_version(
    agent_name="helper",
    definition=PromptAgentDefinition(model="gpt-5-mini", instructions="..."),
)
with project.get_openai_client(agent_name=agent.name) as openai:
    conversation = openai.conversations.create()
    response = openai.responses.create(conversation=conversation.id, input="Hello")
    print(response.output_text)
```

The answer comes back from the call. You do not poll a run, and you do not list messages to find the reply.

## Move an existing app

1. **List what you use:** agents, tools, stored threads, and the packages in your project.
2. **Create a Foundry project** if you have a hub-based one.
3. **Recreate the agents** as versions. Microsoft has a [migration tool](https://aka.ms/agent/migrate/tool) that converts much of the code.
4. **Change the calls** from threads and runs to conversations and responses.
5. **Plan for new conversations.** The migration tool does not copy old threads, messages, or runs.
6. **Compare old and new** with the same test questions before you switch. See [module 8](08-trace-and-evaluate.md#evaluate).

## Read more

- [Migrate to the current Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/migrate)
- [Find your way from the classic portal](https://learn.microsoft.com/azure/foundry/how-to/navigate-from-classic)
- [Workflow migration guide](https://learn.microsoft.com/azure/foundry/agents/concepts/workflow#migration-guide)

---

[Course overview](README.md)
