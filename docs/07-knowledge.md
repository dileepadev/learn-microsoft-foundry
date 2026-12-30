# 7. Ground answers in your data

Last checked: 30 December 2026

After this module you can make an agent answer from your documents, and choose between file search and Foundry IQ.

## Why grounding matters

A model knows what was in its training data. It does not know your leave policy, and if you ask, it may invent one. Grounding means finding the right passages first and giving them to the model with the question. You may also see this called *retrieval-augmented generation*, or RAG.

## Choose a way

| You have | Use |
| --- | --- |
| A few pages that every question needs | Put them in the instructions |
| A set of files for one agent | **File search** |
| Many sources, shared by many agents, with permissions | **Foundry IQ** |
| Business data in Microsoft Fabric | **Fabric IQ** (preview) |
| Emails, files, and meetings in Microsoft 365 | **Work IQ** (preview) |
| Public web pages | **Web search**, from [module 6](06-tools.md#web-search) |

Start with file search. Move to Foundry IQ when one set of files is no longer enough.

## File search

You upload files to a **vector store**. Foundry splits them into chunks, turns each chunk into numbers that capture its meaning (an *embedding*), and builds an index. When a question arrives, it searches by keyword and by meaning, then passes the best chunks to the model.

```python
store = openai.vector_stores.create(name="leave-policy")
file = openai.files.create(file=open("leave-policy.md", "rb"), purpose="assistants")
openai.vector_stores.files.create_and_poll(file_id=file.id, vector_store_id=store.id)

definition = PromptAgentDefinition(
    model="gpt-5-mini",
    instructions="Answer only from the leave policy. If it does not cover the question, say so.",
    tools=[FileSearchTool(vector_store_ids=[store.id])],
)
```

Indexing takes a moment. The `_and_poll` call waits for it. Without that, early questions find nothing.

| Limit or default | Value |
| --- | --- |
| Files in one vector store | 10,000 |
| Vector stores on one agent | 1 |
| Largest file | 512 MB |
| Chunk size and overlap | 800 and 400 tokens |
| Most chunks given to the model | 20 |

File search is not available in every region. On 30 December 2026, Italy North and Brazil South did not have it.

**You pay for vector storage for as long as the store exists.** Delete stores you no longer use, or set an expiry date.

Full sample: [file_search.py](../samples/python/file_search.py). It deletes its store and file at the end.

## Foundry IQ

Foundry IQ is the new name for Azure AI Search. You create a **knowledge base** that covers one or more **knowledge sources**, such as Blob Storage, SharePoint, or a search index. For a hard question, it splits the question into smaller searches, runs them, and combines the results with citations. Microsoft calls this *agentic retrieval*.

Agents connect to a knowledge base over MCP, so several agents can share one. The API is generally available. The portal experience is in preview.

Choose it when you need one source of truth for many agents, documents that stay in their own systems, or results that respect who is asking.

## Memory is something else

Knowledge is about your **content**. Memory is about the **user**, such as "prefers vegetarian food". Foundry has a managed memory feature in preview. Do not use it for anything a person has not agreed to have stored.

## Get better answers

Most weak answers come from what was found, not from the model. In this order:

1. **Look at what was retrieved.** Was the right passage there?
2. **Fix the documents.** Clear headings, one topic per section, no outdated copies.
3. **Tell the agent what to do when nothing fits:** "If the policy does not cover it, say so."
4. **Ask for sources**, and show them.
5. **Measure it.** [Module 8](08-trace-and-evaluate.md) covers the groundedness and retrieval evaluators.

## Common mistakes

- **Uploading everything.** Old versions compete with current ones.
- **Asking before indexing has finished.**
- **Assuming file search respects permissions.** Anyone who can use the agent can reach what is in its store.
- **Leaving test stores behind.** They keep costing money.

## Check yourself

1. The agent says "I don't know" although the answer is in the file. What do you check first?
2. Twelve agents need the same product manuals. File search or Foundry IQ?
3. What keeps costing money after a file search test?

<details>
<summary>Answers</summary>

1. Whether indexing finished, then whether the right passage was retrieved.
2. Foundry IQ, so they share one knowledge base.
3. The vector store.

</details>

## Read more

- [File search](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/file-search)
- [Vector stores](https://learn.microsoft.com/azure/foundry/agents/concepts/vector-stores)
- [What is Foundry IQ?](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
- [Connect an agent to Foundry IQ](https://learn.microsoft.com/azure/foundry/agents/how-to/foundry-iq-connect)
- [Memory (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)

---

Previous: [6. Give an agent tools](06-tools.md) | Next: [8. Trace and evaluate](08-trace-and-evaluate.md)
