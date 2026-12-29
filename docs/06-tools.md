# 6. Give an agent tools

Last checked: 30 December 2026

After this module you can add tools to an agent, run your own functions safely, and decide who approves a tool call.

## What a tool does

A model can only write text. A tool lets it ask for something to be done: search the web, look up an order, read a file. The model decides **whether** to call a tool and with **which arguments**. Something else runs it.

Who runs it is the important difference:

| Tool | Runs where | Use it for |
| --- | --- | --- |
| **Function** | Your code | Your own systems and business rules |
| **Web search** | Foundry | Public, recent facts |
| **File search** | Foundry | Your documents. See [module 7](07-knowledge.md). |
| **Code interpreter** | Foundry | Calculations, charts, and data files |
| **MCP** | An MCP server | Ready-made tools from Microsoft, other companies, or your team |

Not every model and region supports every tool. Check [tool support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#tool-support-by-region-and-model) before you design around one.

## Functions: your code stays in charge

1. You describe the function: its name, purpose, and parameters.
2. The model replies with a `function_call` item instead of text.
3. **Your code** checks the arguments and runs the function.
4. You send back a `function_call_output` with the same `call_id`.
5. The model uses the result to answer.

```python
for item in response.output:
    if item.type == "function_call":
        result = run_tool(item.name, item.arguments)
        outputs.append(
            FunctionCallOutput(
                type="function_call_output", call_id=item.call_id, output=result
            )
        )

response = openai.responses.create(conversation=conversation.id, input=outputs)
```

Four habits that prevent most trouble:

- **Check the arguments.** They come from a model that may have read hostile text.
- **Limit the rounds.** The model can ask again and again.
- **Return errors as data**, such as `{"error": "There is no order 9999."}`. The model can then explain the problem.
- **Answer within 10 minutes.** After that, the run expires.

Full sample: [function_tool.py](../samples/python/function_tool.py)

If the sample fails with a tool error, look at the model. Microsoft's table does not list function calling for `gpt-5-mini` agents, but it does for `gpt-5.1`.

## Web search

```python
tools=[WebSearchTool(search_context_size="low")]
```

The answer carries `url_citation` notes. Show those links to your users.

Before you turn it on:

- It can cost extra.
- Data can leave the Azure compliance boundary. Keep private data out of the question.
- An administrator can switch it off for the organization.

Full sample: [web_search.py](../samples/python/web_search.py)

## MCP servers

The Model Context Protocol (MCP) is a common way to offer tools to AI apps. You give the agent a server address, and it finds the tools there:

```python
MCPTool(
    server_label="microsoft-learn",
    server_url="https://learn.microsoft.com/api/mcp",
    require_approval="always",
)
```

With `require_approval="always"`, the agent stops and sends an `mcp_approval_request`. Your code shows it to a person, then replies yes or no. Start this way. Change to `"never"` only for servers you trust and tools that only read.

The sample uses Microsoft Learn's own server, which is free and needs no key: [mcp_tool.py](../samples/python/mcp_tool.py)

## Toolboxes

When several agents need the same tools, put the tools in a **toolbox**. It is one MCP address with shared sign-in, versions, and search across many tools, so you fix a connection once instead of in every agent.

Functions that run in your own code cannot go in a toolbox.

## Steer tool use

`tool_choice` controls it:

| Value | Meaning |
| --- | --- |
| `auto` | The model decides. This is the default. |
| `required` | The model must call a tool |
| `none` | No tools this time |

Instructions help too. "Look up the status. Never guess it." works better than "You have access to tools."

## Common mistakes

- **Adding every tool you can.** Choices confuse the model, and each description costs tokens. Add only what the task needs.
- **Trusting tool results.** A web page or file can contain instructions meant for your agent. See [module 9](09-guardrails-and-security.md#prompt-injection).
- **Letting a tool delete, pay, or send without a person's approval.**
- **Looking for functions in the portal.** You can only define them in code.

## Check yourself

1. Who runs a function tool, and who runs web search?
2. Why does the function loop need a limit?
3. When is `require_approval="never"` acceptable?

<details>
<summary>Answers</summary>

1. Your code runs the function. Foundry runs web search.
2. The model may keep asking for calls, and each round costs money and time.
3. For a server you trust, with tools that only read.

</details>

## Read more

- [Best practices for tools](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-best-practice)
- [Function calling](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/function-calling)
- [Web search](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-search)
- [MCP servers](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/model-context-protocol)
- [Toolboxes](https://learn.microsoft.com/azure/foundry/agents/concepts/toolbox-overview)

---

Previous: [5. Build an agent](05-agents.md) | Next: [7. Ground answers in your data](07-knowledge.md)
