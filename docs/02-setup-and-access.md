# 2. Set up a project and access

Last checked: 30 December 2026

After this module you have a Foundry project with a deployed model, and an account that is allowed to use it.

## Before you start

- **An Azure subscription.** Use pay-as-you-go. Free, student, and Visual Studio credit subscriptions stay on the free quota tier, which has no quota for `gpt-5-mini`.
- **Permission to create resources**, such as Contributor on the subscription.
- **Permission to assign roles**, such as Owner or User Access Administrator. If you do not have it, ask someone who does for the last step.
- **[Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) 2.80.0 or later.**

Creating the resource and project costs nothing by itself. You pay for what the models and tools use.

## Create everything with the Azure CLI

Sign in:

```bash
az login
```

Choose your names. The resource name also becomes part of a web address, so it must be unique across Azure:

```bash
RG=learn-foundry-rg
RESOURCE=learn-foundry-$RANDOM
PROJECT=learn
LOCATION=eastus
```

Keep this terminal open, because the next commands use those values.

Create the resource group:

```bash
az group create --name "$RG" --location "$LOCATION"
```

Create the Foundry resource:

```bash
az cognitiveservices account create \
  --name "$RESOURCE" \
  --resource-group "$RG" \
  --kind AIServices \
  --sku S0 \
  --location "$LOCATION" \
  --custom-domain "$RESOURCE" \
  --assign-identity \
  --allow-project-management true
```

Create the project:

```bash
az cognitiveservices account project create \
  --name "$RESOURCE" \
  --resource-group "$RG" \
  --project-name "$PROJECT" \
  --location "$LOCATION"
```

Check which versions of the model your region offers:

```bash
az cognitiveservices model list \
  --location "$LOCATION" \
  --query "[?model.name=='gpt-5-mini'].{version:model.version, skus:join(',', model.skus[].name)}" \
  --output table
```

Deploy the model. Change the version if the last command showed a different one:

```bash
az cognitiveservices account deployment create \
  --name "$RESOURCE" \
  --resource-group "$RG" \
  --deployment-name gpt-5-mini \
  --model-name gpt-5-mini \
  --model-version "2025-08-07" \
  --model-format OpenAI \
  --sku-name GlobalStandard \
  --sku-capacity 10
```

Print the project endpoint. You need it for the samples:

```bash
az cognitiveservices account project show \
  --name "$RESOURCE" \
  --resource-group "$RG" \
  --project-name "$PROJECT" \
  --query 'properties.endpoints."AI Foundry API"' \
  --output tsv
```

You can do the same in the [portal](https://ai.azure.com): create a project, then deploy a model under **Build** > **Catalog**.

## Give yourself access

This step surprises many people. **Being Owner or Contributor in Azure does not let you call models or agents.** Those roles manage the resource. Using it needs a Foundry role.

The portal can assign the role for you when you create the project there. The CLI does not, so assign it yourself:

```bash
az role assignment create \
  --assignee "$(az ad signed-in-user show --query id --output tsv)" \
  --role 53ca6127-db72-4b80-b1b0-d745d6d5456d \
  --scope "$(az cognitiveservices account show --name "$RESOURCE" --resource-group "$RG" --query id --output tsv)"
```

That ID is the **Foundry User** role. New role assignments can take a few minutes to work.

The project has its own identity, which it uses when an agent reaches other services. Give it the same role: in the Azure portal, open your Foundry resource, go to **Access control (IAM)**, and assign **Foundry User** to the project's managed identity.

| Role | For |
| --- | --- |
| **Foundry User** | Building with models and agents. Start here. |
| **Foundry Project Manager** | Building, publishing agents, and adding people as Foundry User |
| **Foundry Account Owner** | Creating projects and deploying models, but not building |
| **Foundry Owner** | All of the above |
| **Foundry Agent Consumer** | Only talking to agents. Use it for apps and end users. |

These roles were called *Azure AI User*, *Azure AI Owner*, and so on. The IDs did not change, so scripts are safer with the ID than with the name.

## Sign in without keys

The samples use Microsoft Entra ID through `DefaultAzureCredential`, which picks up your `az login`. Prefer this over API keys:

- A key gives full access to the resource and ignores roles.
- Agents, evaluations, and datasets do not work with keys.

## Run your first sample

Follow the [setup steps for the samples](../samples/python/README.md#set-up), then run:

```bash
uv run first_response.py
```

## Common mistakes

| What you see | What to do |
| --- | --- |
| `CustomDomainInUse` | Someone has that name. Choose another resource name. |
| `DeploymentModelNotSupported` | The region does not offer that model, version, or SKU. Use a pair from the list command. |
| `401` or `403` when you call a model | Assign **Foundry User**, wait a few minutes, and sign in again. |
| Quota errors when you deploy | Lower `--sku-capacity`, or check your quota tier. |

## Check yourself

1. You created the resource and you are its Owner. Why does calling a model return 403?
2. Why is an API key riskier than signing in?

<details>
<summary>Answers</summary>

1. Owner manages the resource but has no data permissions. You need a Foundry role.
2. A key works for anyone who holds it, gives full access, and cannot be limited by role.

</details>

## Read more

- [Quickstart: set up Foundry resources](https://learn.microsoft.com/azure/foundry/tutorials/quickstart-create-foundry-resources)
- [Role-based access control in Foundry](https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry)
- [Region support](https://learn.microsoft.com/azure/foundry/reference/region-support)

When you finish the course, [delete the resource group](10-cost-and-cleanup.md#clean-up).

---

Previous: [1. What Microsoft Foundry is](01-what-is-foundry.md) | Next: [3. Choose and deploy a model](03-models.md)
