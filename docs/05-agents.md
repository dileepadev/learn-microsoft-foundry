# 5. Build an agent

Last checked: 30 December 2026

After this module you can decide whether you need an agent, create one, and manage its versions.

## Do you need an agent?

An agent is a saved setup: a model, instructions, and tools under one name. Calling a model directly is simpler, so start there.

| Situation | Use |
| --- | --- |
| One question, one answer, few or no tools | The Responses API by itself |
| Several apps or people need the same behaviour | An agent |
| You want to version, trace, evaluate, or guard the behaviour as one thing | An agent |
| You need your own code in the loop, or a framework | A hosted agent |

## Kinds of agents

| Kind | You provide | Foundry runs |
| --- | --- | --- |
| **Prompt agent** | Model, instructions, tools | Everything |
| **Voice-based prompt agent** | The same, plus voice settings | Everything, over live audio |
| **Hosted agent** | Your code, as a container or a .zip file | Your code, with scaling and sessions |

Hosted agents can use Microsoft Agent Framework, LangGraph, the OpenAI Agents SDK, the Claude Agent SDK, or your own code. This course uses prompt agents.

## Create one and talk to it

```python
from azure.ai.projects.models import PromptAgentDefinition

agent = project.agents.create_version(
    agent_name="travel-guide",
    definition=PromptAgentDefinition(
        model="gpt-5-mini",
        instructions="You are a travel guide for Sri Lanka. Keep answers under 80 words.",
    ),
)

with project.get_openai_client(agent_name=agent.name) as openai:
    conversation = openai.conversations.create()
    first = openai.responses.create(
        conversation=conversation.id,
        input="I have two free days in Kandy. What should I see first?",
    )
    second = openai.responses.create(
        conversation=conversation.id,
        input="Is that easy to reach by train?",
    )
```

Three parts work together:

- The **agent** says how to behave.
- The **conversation** remembers what was said.
- The **response** is one turn of work.

The second question makes sense only because both turns share a conversation.

Full sample: [prompt_agent.py](../samples/python/prompt_agent.py)

## Versions

- You cannot rename an agent. Choose the name with care.
- A version never changes. Every edit creates a new one, written as `travel-guide:3`.
- One agent can have up to 1,000 versions. Delete old ones if a pipeline creates many.

This makes going back easy, and it lets you evaluate version 3 against version 2 before anyone uses it.

## Write instructions that work

Good instructions are short and specific:

1. **Role and task:** "Help customers of an online shop with their orders."
2. **Limits:** "Only discuss orders. For anything else, give the support address."
3. **When to use tools:** "Look up the status. Never guess it."
4. **When unsure:** "If you cannot find the order, say so."
5. **Format:** "Answer in at most three sentences."

Do not put secrets in instructions. Assume a determined user can get the model to repeat them.

## Where the data lives

| Setup | Conversations, files, and vector stores are kept in |
| --- | --- |
| **Basic** (the default) | Storage that Microsoft manages. Conversations are deleted after 60 days. |
| **Standard** | Your own Azure Storage, Azure Cosmos DB, and Azure AI Search |

Basic is right for learning. Choose standard when your organization must own the storage or control how long data stays.

## Common mistakes

- **Building an agent when one model call would do.**
- **Using one conversation for many users.** They would see each other's history. Create one per user and chat.
- **Following examples with threads and runs.** The Assistants API was retired on 26 August 2026.
- **Starting a new visual workflow in the portal.** The workflow designer was due to retire on 1 December 2026. For several agents working together, use Microsoft Agent Framework in a hosted agent.

## Check yourself

1. What does a conversation give you that an agent does not?
2. You improved the instructions and answers got worse. How do you go back?
3. When would you choose a hosted agent?

<details>
<summary>Answers</summary>

1. Memory of earlier turns.
2. Use the earlier version. It is still there, unchanged.
3. When you need your own code or framework to control the steps.

</details>

## Read more

- [Agent Service overview](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Agents, conversations, and responses](https://learn.microsoft.com/azure/foundry/agents/concepts/runtime-components)
- [Hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Standard agent setup](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)

---

Previous: [4. Call a model with the Responses API](04-responses-api.md) | Next: [6. Give an agent tools](06-tools.md)
