# Cantus Documentation

A table of contents for everything under `docs/`. New here? Start with the
[Overview](site/overview.md), then the
[model API quickstart](site/quickstart-providers.md).

> The polished, bilingual reading experience is the **VitePress site** under
> [`site/`](site/) (build with `npm run docs:build`; the `docs.yml` workflow
> verifies the build, and publishing to Cloudflare Pages is configured outside
> this repository). The Markdown pages linked below are the site sources; a
> NotebookLM-ready corpus is generated from them under [`api/`](api/). The
> top-level `protocols/`, `cookbook/`, `quickstart.md`, and `tui.md` paths are
> three-line redirect stubs kept for old links.

## Getting started

- [Overview](site/overview.md) — architecture and design philosophy
- [Desktop quickstart](site/quickstart-desktop.md) — API-key-backed walkthrough for Windows / macOS / Linux (a plain copy also lives at [quickstart-desktop.md](quickstart-desktop.md))
- [Quickstart: model APIs](site/quickstart-providers.md) — the same agent on each of the eight providers, hosted and local
- [Quickstart: build an agent](site/quickstart-agent.md) — tools, identity, guardrail and memory, one piece at a time, with no API key
- [Model providers](site/model-providers.md) — reference for the eight `load_chat_model` prefixes
- [Colab quickstart](site/quickstart.md) — Colab support is paused; the page says what that means

## Core concepts

- [Agent](site/core/agent.md) — the agent runtime loop
- [Event stream](site/core/event-stream.md) — actions, observations, and persistence
- [Inspector](site/core/inspector.md) — read-only runtime introspection

## Protocols

- [Tool](site/protocols/tool.md) — the Tool protocol
- [Memory](site/protocols/memory.md) — the Memory protocol
- [Identity](site/protocols/identity.md) — Soul / identity
- [Analyzer](site/protocols/analyzer.md) — the Analyzer hook helper
- [Validator](site/protocols/validator.md) — the Validator hook helper
- [Debug](site/protocols/debug.md) — the Debug protocol
- [Adapters](site/protocols/adapters.md) — framework adapters (historical notes: [batch 2](protocols/adapters-batch2.md), [batch 3](protocols/adapters-batch3.md))
- [Workflows](site/protocols/workflows.md) — composition building blocks

## Serve and TUI

- [Serve](site/protocols/serve.md) — the bundled FastAPI server
- [TUI](site/tui.md) — the terminal UI client
- [llms.txt](llms-txt.md) — priming document for external LLMs

## Channel cookbooks

- [Discord](site/channels/discord.md)
- [LINE](site/channels/line.md)
- [Telegram](site/channels/telegram.md)
- [Google Chat](site/channels/google-chat.md)

## Cookbook

- [Patterns](site/cookbook/patterns.md) — composition patterns and recipes
- [Errors](site/cookbook/errors.md) — error recipes and recovery
- [Tips](site/cookbook/tips.md) — teaching tips

## Upgrade guides

The [changelog](../CHANGELOG.md) is also published on the site as [`site/changelog.md`](site/changelog.md), which includes the root file rather than copying it.

Per-version migration guides live in [`migrations/`](migrations/). Most recent:
[v0.7.1 → v0.7.2](migrations/MIGRATION_v0.7.1_to_v0.7.2.md).

## Decisions and release process

- [ADRs](adr/) — architecture decision records
- [Collaboration workflow](agents/README.md) — how coding agents and maintainers deliver changes to this repository (Traditional Chinese)
- [Docs release sign-off](DOCS_RELEASE_SIGNOFF.md) — manual checklist before a docs release

## Contributor knowledge base

- [Developer LLM Wiki](llm_wiki/index.md) — internal research, coding style, architecture, and future-work notes
