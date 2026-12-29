# Learn Microsoft Foundry

[![CI](https://github.com/dileepadev/learn-microsoft-foundry/actions/workflows/ci.yml/badge.svg)](https://github.com/dileepadev/learn-microsoft-foundry/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A short, practical course on [Microsoft Foundry](https://learn.microsoft.com/azure/foundry/what-is-foundry), the place in Azure to build and run AI apps and agents. Ten modules, ten small Python samples, plain English.

You do not need to know machine learning. Basic Python helps with the samples, and you can read every module without an Azure account.

## Start here

- **Learn step by step:** open the [course](docs/README.md).
- **Run some code:** go to the [Python samples](samples/python/README.md).
- **Coming from Azure AI Studio or the Assistants API:** see [what changed](docs/coming-from-classic.md).
- **Looking up a word:** use the [glossary](docs/glossary.md).

## What you will learn

| Module | Topic |
| --- | --- |
| [1](docs/01-what-is-foundry.md) | What Microsoft Foundry is |
| [2](docs/02-setup-and-access.md) | Set up a project and access |
| [3](docs/03-models.md) | Choose and deploy a model |
| [4](docs/04-responses-api.md) | Call a model with the Responses API |
| [5](docs/05-agents.md) | Build an agent |
| [6](docs/06-tools.md) | Give an agent tools |
| [7](docs/07-knowledge.md) | Ground answers in your data |
| [8](docs/08-trace-and-evaluate.md) | Trace and evaluate |
| [9](docs/09-guardrails-and-security.md) | Guardrails and security |
| [10](docs/10-cost-and-cleanup.md) | Cost, limits, and clean-up |

## Run your first sample

You need a Foundry project with a deployed model. [Module 2](docs/02-setup-and-access.md) shows how to create one.

Get the code and go to the samples:

```bash
git clone https://github.com/dileepadev/learn-microsoft-foundry.git
```

```bash
cd learn-microsoft-foundry/samples/python
```

Install the packages with [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
uv sync
```

Copy the settings file, then open `.env` and add your project endpoint:

```bash
cp .env.example .env
```

Sign in and run:

```bash
az login
```

```bash
uv run first_response.py
```

## What it costs

The course is free. Azure charges you for the models and tools you use, and the samples are small on purpose. Two things to know first:

- **Use a pay-as-you-go subscription.** Free and student subscriptions have no quota for the model used here.
- **Clean up when you finish.** [Module 10](docs/10-cost-and-cleanup.md#clean-up) shows how to delete everything.

## How current is it?

Foundry changes quickly. Each page shows the date it was last checked against Microsoft Learn, and preview features are marked. When this course and the official documentation disagree, trust the documentation, and please [open an issue](https://github.com/dileepadev/learn-microsoft-foundry/issues/new/choose).

The samples are tested automatically against the real SDKs with scripted replies. These tests do not call Azure.

## Contribute

Corrections are very welcome, especially for facts that have changed. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Plans are in [TODO.md](TODO.md), and past changes are in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE). This is a community project. It is not made or endorsed by Microsoft.
