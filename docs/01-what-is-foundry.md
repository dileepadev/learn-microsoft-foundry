# 1. What Microsoft Foundry is

Last checked: 30 December 2026

After this module you can say what Foundry does, name its main parts, and tell which portal and which names are current.

## The short version

Microsoft Foundry is the place in Azure where you build, run, and watch over AI apps and agents. It gives you:

- **Models** from Microsoft, OpenAI, and other companies, behind one endpoint.
- **Agents** that combine a model with instructions, tools, and knowledge.
- **Operations**: tracing, evaluation, guardrails, access control, and cost tracking.

You can work in the [Foundry portal](https://ai.azure.com), with the Azure CLI, or in code.

## How the pieces fit

```text
Azure subscription
└── Resource group
    └── Foundry resource          region, network, model deployments, quota
        ├── Model deployment      a model you can call, under a name you choose
        └── Project               where one team or app works
            ├── Agents
            ├── Files and vector stores
            ├── Connections       links to other services
            └── Evaluations and traces
```

- The **Foundry resource** is what Azure bills and secures. In the Azure CLI it is a Cognitive Services account of kind `AIServices`.
- A **project** sits inside the resource. Your code connects to a project endpoint, which looks like this:

```text
https://<resource>.services.ai.azure.com/api/projects/<project>
```

Projects separate work, but they do not separate everything. Some features, such as batch jobs and fine-tuning, use files at the resource level. If two teams must never see each other's files, give each team its own Foundry resource.

## The portal

The portal has five sections:

| Section | Use it to |
| --- | --- |
| **Home** | Find your project endpoint and recent work |
| **Discover** | Browse models, tools, and examples |
| **Build** | Create agents, deploy models, run evaluations |
| **Manage** | Handle quota, cost, access, and guardrails across projects |
| **Docs** | Read the documentation inside the portal |

If your screen looks different, turn on the **New Foundry** toggle. Hub-based projects and standalone Azure OpenAI resources still open in the classic portal.

## Names that changed

Much of the material online uses old names. This is what they mean now:

| Older name | Current name |
| --- | --- |
| Azure AI Studio, Azure AI Foundry | Microsoft Foundry |
| Azure AI Services | Foundry Tools |
| Azure AI Search, in Foundry pages | Foundry IQ |
| Assistants, threads, runs | Agents, conversations, responses |

See [Coming from the classic portal](coming-from-classic.md) for the API changes behind these names.

## Common mistakes

- **Following a tutorial for the old SDK.** If it installs `azure-ai-inference` or calls `create_agent()`, it is out of date.
- **Mixing up endpoints.** The samples in this course need the project endpoint, not the `openai.azure.com` one.
- **Treating a project as a security wall.** Check what is shared at the resource level first.

## Check yourself

1. What is the difference between a Foundry resource and a project?
2. Where do model deployments live?
3. A tutorial tells you to create a thread and a run. What are the current names?

<details>
<summary>Answers</summary>

1. The resource holds the region, network settings, deployments, and bill. A project is a workspace inside it.
2. On the Foundry resource, so its projects can share them.
3. A conversation and a response.

</details>

## Read more

- [What is Microsoft Foundry?](https://learn.microsoft.com/azure/foundry/what-is-foundry)
- [Foundry architecture](https://learn.microsoft.com/azure/foundry/concepts/architecture)
- [Find your way from the classic portal](https://learn.microsoft.com/azure/foundry/how-to/navigate-from-classic)

---

[Course overview](README.md) | Next: [2. Set up a project and access](02-setup-and-access.md)
