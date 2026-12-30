# 10. Cost, limits, and clean-up

Last checked: 30 December 2026

After this module you know what you pay for, how to see it, how to spend less, and how to remove everything from this course.

## What you pay for

Foundry itself has no charge. You pay for what you use:

| Item | Charged by |
| --- | --- |
| Models, pay per token | Input and output tokens. Reasoning counts as output. |
| Models, reserved capacity | The hour, whether you use it or not. It stops only when you delete the deployment. |
| File search | Vector storage, for as long as it exists |
| Web search and code interpreter | Their own price, on top of tokens |
| Hosted agents | Compute for each session, including idle time until it is suspended |
| Evaluations | Tokens for the agent and for the judge |
| Application Insights, AI Search, Storage | Their own prices |

Prices change and depend on the region, so this course does not list them. Use the [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/).

## See your cost

- **Token use** appears within minutes, in the portal's monitoring pages.
- **Money** takes 8 to 24 hours to appear, in Azure Cost Management, or in the portal under **Manage** > **Cost** (preview).
- No Foundry role lets you see cost. You need **Cost Management Reader** or **Reader** on the resource group or subscription.

Create a budget with an alert before you experiment. An Azure budget only **warns** you. It does not stop anything. Foundry's own cost controls can block requests, but they are in preview. To cap use today, lower the capacity of a deployment.

## Spend less

In the order that usually helps most:

1. **Use a smaller model.** Test it on your own questions first.
2. **Send less.** Shorter instructions, fewer tools, fewer retrieved chunks, shorter history.
3. **Limit the output.** Ask for short answers, and lower the reasoning effort for easy tasks.
4. **Put the unchanging part first.** Prompt caching makes a repeated beginning cheaper. Instructions first, user text last.
5. **Use batch** for work that can wait. Global batch costs half.
6. **Reserve capacity** only when traffic is high and steady.

## Limits and 429 errors

A deployment has two limits: tokens per minute and requests per minute. Go over either, and you get `429 Too Many Requests`.

Quota belongs to the **subscription**, and you give part of it to each deployment. Having unused quota does not help until a deployment gets it.

When you see a 429:

1. Wait for the time in the `Retry-After` header, then try again. Wait longer each time, with a little randomness.
2. Spread requests out. A burst can fail even when the total for the minute is fine.
3. Raise the capacity of the deployment, if you have quota left.
4. Ask for more under **Manage** > **Quota**. The free tier cannot ask for more.

Agent Service has request limits of its own, so an agent can return 429 while the model still has quota. `error.additionalInfo.rate_limit_source` tells you which limit you reached.

## Clean up

The samples delete the agents, files, and vector stores they create. The evaluation from `evaluate_agent.py` stays so that you can read its report.

When you finish the course, delete the whole resource group. **This cannot be undone.** Look at what is inside first:

```bash
az resource list --resource-group learn-foundry-rg --output table
```

If everything listed belongs to this course, delete it:

```bash
az group delete --name learn-foundry-rg
```

The command asks you to confirm. Check the next day that no new cost appears.

## Common mistakes

- **Expecting a budget to stop spending.** It only sends an alert.
- **Leaving reserved capacity running** after a test. You pay by the hour.
- **Retrying at once after a 429.** It makes the problem worse.
- **Forgetting vector stores and search services.** They cost money even when nobody uses them.

## Check yourself

1. Your budget is used up on the 12th. What happens to your app?
2. You have plenty of quota, but one deployment returns 429. Why?
3. Name three things from this course that can cost money while idle.

<details>
<summary>Answers</summary>

1. It keeps running, and keeps costing money. You only get an alert.
2. The quota was not given to that deployment, or you reached an Agent Service limit.
3. Vector stores, reserved capacity, and an AI Search service.

</details>

## Read more

- [Plan and manage costs](https://learn.microsoft.com/azure/foundry/concepts/manage-costs)
- [Manage quota](https://learn.microsoft.com/azure/foundry/how-to/quota)
- [Quota tiers and limits](https://learn.microsoft.com/azure/foundry/openai/quotas-limits)
- [Prompt caching](https://learn.microsoft.com/azure/foundry/openai/how-to/prompt-caching)
- [Batch](https://learn.microsoft.com/azure/foundry/openai/how-to/batch)

---

Previous: [9. Guardrails and security](09-guardrails-and-security.md) | [Course overview](README.md)
