# 3. Choose and deploy a model

Last checked: 30 December 2026

After this module you can pick a model for a task, pick a deployment type, and avoid being caught out when a model retires.

## Model and deployment are different things

- A **model** is something in the catalog, such as `gpt-5-mini`.
- A **deployment** is your own copy of the settings to use it: model version, deployment type, and rate limit, under a name you choose.

Your code sends the **deployment name**. It often matches the model name, but it does not have to.

There is a preview feature called instant models that skips the deployment step. It works only for projects in West US 3, so this course does not use it.

## Choose a model

The catalog has more than 10,000 models in two groups:

| Group | What it means |
| --- | --- |
| **Sold by Azure** | Microsoft hosts, sells, and supports it |
| **From partners and community** | Another company provides it, under its own terms |

A practical way to choose:

1. Start with a small, current model. For this course, that is `gpt-5-mini`.
2. Write down 10 to 20 real inputs and what a good answer looks like.
3. Try the small model on them. Move to a larger one only for the cases it fails.
4. Check that your region and your tools support the model. See [tool support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#tool-support-by-region-and-model).

If your requests vary a lot, **model router** can choose a model for each one.

## Choose a deployment type

Three questions decide it: where may the data be processed, how steady is the traffic, and can the work wait?

| Data may be processed | Pay per token | Reserved capacity | Batch, within about 24 hours |
| --- | --- | --- | --- |
| In any Azure region | `GlobalStandard` | `GlobalProvisionedManaged` | `GlobalBatch` |
| Inside a data zone (US, EU, or Asia Pacific) | `DataZoneStandard` | `DataZoneProvisionedManaged` | `DataZoneBatch` |
| Inside one Azure geography | `Standard` | `ProvisionedManaged` | Not offered |

- **Start with `GlobalStandard`.** It has the widest choice of models and the highest default quota.
- **Move to a data zone or a geography** when a rule or a contract limits where data is processed.
- **Reserve capacity** when traffic is high and steady.
- **Use batch** for large jobs that can wait. Global batch costs half the standard price.

There is also `DeveloperTier`, for testing fine-tuned models. A deployment lasts 24 hours and has no service agreement.

## Plan for retirement

Models do not stay forever. Generally available models get a retirement date at launch, at least 6 or 12 months ahead, and at least 60 days of notice. Preview models can go with 15 days of notice.

| Stage | What it means for you |
| --- | --- |
| Preview | Can change or disappear. Do not build a product on it. |
| Generally available | Ready for production |
| Legacy | Still works. Start planning a move. |
| Deprecated | Closed to subscriptions that never used it. Existing ones keep working. |
| Retired | Calls return `410 Gone` |

On 30 December 2026, the schedule listed `gpt-5-mini` (`2025-08-07`) as generally available until **13 July 2027**.

Each deployment also has an upgrade setting. It can move to the new default version, move only when the old version expires, or never move by itself. If you choose never, the deployment stops working on the retirement date.

What to do:

- Look at the [retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) before you choose a model.
- Set an Azure Service Health alert, so that more than one person gets the notice.
- Keep your test inputs. They tell you in minutes whether a replacement is good enough.

## Common mistakes

- **Starting with the largest model.** You pay more and wait longer, often for the same answer.
- **Sending the model name when the deployment has another name.** You get a 404.
- **Using an old model because a tutorial did.** Check its stage first.

## Check yourself

1. A customer contract says data must be processed in the EU. Which pay-per-token type fits?
2. You must label 200,000 old support tickets by next week. What saves the most money?
3. What happens to a deployment set to never upgrade when its model retires?

<details>
<summary>Answers</summary>

1. `DataZoneStandard` in an EU region, or `Standard` if it must stay in one geography. Read the contract closely: Microsoft's EU data zone can also include Norway and Switzerland.
2. A batch deployment, at half the standard price.
3. It stops, and calls return an error.

</details>

## Read more

- [Foundry Models overview](https://learn.microsoft.com/azure/foundry/concepts/foundry-models-overview)
- [Deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types)
- [Model lifecycle and support policy](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirements)
- [Model router](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router)

---

Previous: [2. Set up a project and access](02-setup-and-access.md) | Next: [4. Call a model with the Responses API](04-responses-api.md)
