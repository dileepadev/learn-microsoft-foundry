# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [v0.1.0] - 2026-12-31

The first release: a course on Microsoft Foundry with matching Python samples.

Known limits:

- The samples and the Azure CLI steps have been tested offline only, not against a live Foundry project.
- Facts were checked against Microsoft Learn on 30 December 2026. Preview features can change at any time.

### Added - v0.1.0

- **Course:** ten modules in [docs](docs/README.md), from what Foundry is to cost and clean-up. Each one has common mistakes, a self-check, and links to Microsoft Learn.
- **Reference pages:** a [glossary](docs/glossary.md) and a guide for people [coming from the classic portal](docs/coming-from-classic.md).
- **Samples:** ten [Python programs](samples/python/README.md) for the Responses API, agents, tools, file search, tracing, and evaluation, with tests that run without Azure.
- **Checks:** Markdown, links, code style, types, and tests run on every pull request. External links are checked every week.

### Changed - v0.1.0

- The README explains who the course is for and how to start.
- The contributing, versioning, and branch naming guides fit a course instead of a website.

### Fixed - v0.1.0

- Broken links in the pull request template.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v0.1.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/learn-microsoft-foundry/branches
[v0.1.0]: https://github.com/dileepadev/learn-microsoft-foundry/releases/tag/v0.1.0
