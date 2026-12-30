# 4. Call a model with the Responses API

Last checked: 30 December 2026

After this module you can call a model from Python, stream its answer, get typed data back, and carry a conversation forward.

## One API to learn

The Responses API is the main way to call models and agents in Foundry. You send **input**, and you get back a **response** that holds a list of **output items**. An item can be a message, a tool call, or a tool result.

Use the standard `openai` package. The Foundry project client signs you in and gives you a ready client:

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(endpoint=ENDPOINT, credential=credential) as project,
    project.get_openai_client() as openai,
):
    response = openai.responses.create(
        model="gpt-5-mini",  # your deployment name
        instructions="Answer in two sentences.",
        input="What is a model deployment?",
    )
    print(response.output_text)
```

- **`instructions`** set the behaviour. **`input`** is what the user said. Keep them apart, and never paste user text into the instructions.
- **`output_text`** joins the text parts. To see everything, loop over `response.output`.
- **`usage`** shows how many tokens you paid for.

Full sample: [first_response.py](../samples/python/first_response.py)

## Stream the answer

Long answers feel faster when the text appears as it is written. Pass `stream=True` and handle the events:

```python
for event in openai.responses.create(model=MODEL, input=question, stream=True):
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
```

A stream can also end badly. Handle `response.failed` and `response.incomplete`, or your user sees half an answer that looks finished.

Full sample: [streaming.py](../samples/python/streaming.py)

## Get data, not prose

When code reads the answer, ask for a fixed shape. Describe it as a Pydantic model:

```python
class SupportTicket(BaseModel):
    order_number: str | None
    category: Literal["damaged", "late", "refund", "other"]
    summary: str

response = openai.responses.parse(model=MODEL, input=message, text_format=SupportTicket)
ticket = response.output_parsed
```

The model must follow the shape. It can still be **wrong about the content**, so check values that matter, such as whether the order exists.

Full sample: [structured_output.py](../samples/python/structured_output.py)

## Carry a conversation forward

A model does not remember earlier calls. You choose how to give it the history:

| Way | How | Good for |
| --- | --- | --- |
| Previous response | `previous_response_id=response.id` | Short follow-ups |
| Conversation | `conversation=conversation.id` | Chats that people come back to |
| Your own copy | `store=False`, and send the items again | Full control over stored data |

You pay for the history on every turn, because it is part of the input.

**Responses are stored by default.** Microsoft documents 30 days for responses made directly with a model, and 60 days for the basic agent setup. Use `store=False` when nothing should be kept, or delete a response by its ID.

Treat response IDs as private. Someone with access to the same project who learns an ID may be able to continue from it and see its history.

## Reasoning models

`gpt-5-mini` is a reasoning model. It thinks before it answers, and you pay for that thinking as output tokens. If answers are slow or costly for an easy task, lower the effort:

```python
openai.responses.create(model=MODEL, input=question, reasoning={"effort": "low"})
```

## Common mistakes

- **Using `AzureOpenAI()` with a monthly `api-version`.** The current v1 routes work with the plain `OpenAI` client.
- **Using `azure-ai-inference`.** It retired on 26 August 2026.
- **Asking for "JSON please" in the prompt.** Use a schema instead.
- **Ignoring errors on a stream.**

## Check yourself

1. What is the difference between `instructions` and `input`?
2. A schema guarantees the shape of the answer. What does it not guarantee?
3. How do you stop the service from storing a response?

<details>
<summary>Answers</summary>

1. Instructions come from you and set the behaviour. Input comes from the user or your data.
2. That the values are true.
3. Send `store=False`.

</details>

## Read more

- [Use the Responses API](https://learn.microsoft.com/azure/foundry/openai/how-to/responses)
- [Structured outputs](https://learn.microsoft.com/azure/foundry/openai/how-to/structured-outputs)
- [Reasoning models](https://learn.microsoft.com/azure/foundry/openai/how-to/reasoning)

---

Previous: [3. Choose and deploy a model](03-models.md) | Next: [5. Build an agent](05-agents.md)
