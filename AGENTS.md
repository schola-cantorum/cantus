---
profile: research
profile_version: "1.0.0"
schema_version: "1.0.0"
wiki_path: docs/llm_wiki
raw_path: docs/llm_wiki_raw
index_path: docs/llm_wiki/index.md
log_path: docs/llm_wiki/log.md
---

# Agent instructions

Shared project instructions for the coding assistants Claude Code and Codex. Use the
shared contract and active-runtime section of [docs/agents/runtime.md](docs/agents/runtime.md)
when invoking skills, delegating, or configuring tools; use its handoff section when
writing or resuming from a handoff. Reuse context already read unless it changed. Each runtime owns its project
skills: Claude Code `.claude/skills/`, Codex `.agents/skills/`. Same-named skills may differ,
tuned to each vendor's prompting guidance; resolve helpers relative to the loaded skill.
Claude Code imports this file through `CLAUDE.md`; keep project rules here.

Skill names below use Claude's `/name` notation. In Codex explicitly use `$name`
or select it in `/skills`; an upstream instruction to call the Skill tool means
load and follow the named project SKILL.md using the active host's supported mechanism.

## Template maintenance

When the user asks to inspect or improve this template, keep the project tokens and
Charter placeholder intact and perform that maintenance. The product gates below
apply when adopting the template for a product; they do not force template maintainers
to invent a product or initialize the source template. Existing user authorization
and approved choices carry forward, except landing on `main`, which hard rule 6 keeps
per-change; ask only for a decision not already settled.
While `.tmpl.docs/` exists, read its README for template maintenance and save template
plans, research and change history there. Keep adopted project rules in `docs/`.

## Project Charter

**cantus** — A teaching-oriented framework for composing LLM agent harnesses, from a Colab notebook to a student's own laptop.

**Who it serves.** Senior-high-school students in Taiwan learning to build LLM agents: they write
Tools, Agent Skills, Memory and hooks, design harness behaviour by overriding the framework's seams,
run their agents on Google Colab or locally, and finish by wiring a channel gateway to their own agent for a
demo on a real chat platform (LINE, Telegram, Discord, Google Chat). Teachers and administrators who
prepare the environment (mirroring model weights, pinning notebooks). Operators who install
`cantus-agent` from PyPI.

**What it must do.**

1. Run on Windows, macOS (Apple Silicon) and Linux with `uv`; run a local LLM through Ollama, MLX or
   an OpenAI-compatible local server, and 4-bit Gemma on Colab.
2. Keep the core small and stable, and extend it through named seams. Each seam ships a default
   implementation that follows mainstream agent harnesses and runs the full agent loop with 4-bit
   Gemma E2B on a Colab T4; students replace it in code. The seam inventory and lifecycle events are
   recorded in an ADR (ADR-0015). Public symbols, seam interfaces, CLI flags, HTTP endpoints and
   settings fields are contract surface: changing them takes the full pipeline plus a CHANGELOG
   entry and a migration guide.
3. Ship channel gateways that queue platform messages but never run an agent: wiring a gateway to an
   agent is student work.
4. Keep what students read executable: documentation and tutorial code runs in CI (ADR-0003).

**Out of scope.** Course syllabus, slides, exercises and the assessment platform live outside this
repository. Multi-tenant serving and teacher dashboards are deferred.

**Status.** v0.7.3 is on PyPI. Round 0 is satisfied by the existing codebase (ADR-0010).

**Gate (product work):** satisfied. The Charter was filled in on 2026-11-10 and round 0 is the
existing codebase ([ADR-0010](docs/adr/0010-existing-codebase-satisfies-round-zero.md)); no walking
skeleton is built. Change the Charter itself through `/grill-with-docs`.

## Delivery model

Work ships as **epics**. One epic = one spec = one pass through the pipeline = one demoable
increment. Finish an epic, then return to stage 1 for the next one.

Round 0 is the **walking skeleton**: the thinnest path that runs end to end, built so that real
**seams** exist. It carries no spec and no adversarial review, because both take seams as input and
a new repository has none yet. That exemption expires the moment the skeleton merges to `main`;
every ticket after that has a spec behind it, except lightweight-path tickets in `0000-maintenance`
([ADR-0012](docs/adr/0012-lightweight-path.md)).
See [ADR-0005](docs/adr/0005-walking-skeleton-then-epic-loop.md). In cantus, round 0 is the code that existed
before the harness-agile migration ([ADR-0010](docs/adr/0010-existing-codebase-satisfies-round-zero.md)).

## Pipeline

| # | Stage | Skill | Gate before moving on |
|---|---|---|---|
| 1 | Converge the requirement | `/grill-with-docs` | user confirms shared understanding |
| 2 | Write the spec | `/to-spec` | spec **and** traceability matrix exist |
| 3 | Adversarial review | 4 fresh-context subagents, ≤2 rounds | all four axes validly complete; zero P0 findings |
| 4 | Break into tickets | `/to-tickets` | user approves the breakdown |
| 5 | Implement | `/implement` + `/tdd` | test plan table approved, then red → green |
| 6 | Review the change | `/code-review` | direction and requirement confirmed |
| 7 | Security review | `/security-review` | findings triaged and resolved |
| 8 | End-to-end | see workflow doc | behaviour verified against the real surface |
| 9 | Land it | PR, or `--no-ff` merge with no remote | on `main` |

Stage detail, gates, exceptions, and the epic close-out: **[docs/agents/workflow.md](docs/agents/workflow.md)**.

**Lightweight path (cantus).** A change that alters neither the runtime behaviour of `cantus/` nor
its public API may skip stages 2, 3 and 7; changes to workflows, dependencies, guard scripts, or
what agents can run or approve still get stage 7 (the criteria have the list). Tickets live in
`.proj.tickets/0000-maintenance/`. Criteria:
[workflow.md](docs/agents/workflow.md#lightweight-path-cantus-override),
[ADR-0012](docs/adr/0012-lightweight-path.md).

**Releases (cantus).** Publishing to PyPI passes the release gate in
[ADR-0013](docs/adr/0013-release-gate.md).

**[docs/agents/issue-tracker.md](docs/agents/issue-tracker.md) is the tracker configuration** —
read it before `/to-spec` or `/to-tickets` writes a file. Its paths and statuses override
upstream examples; use the existing configuration without asking to set it up again.

## Hard rules

1. **One branch per ticket:** `tickets/<ticket-id>/<ticket-slug>` (e.g. `tickets/T-0007/session-store`).
   In cantus an epic's spec, traceability, review records and tickets land first on
   `specs/<NNNN-epic-slug>` (see [workflow.md](docs/agents/workflow.md#stage-4--break-into-tickets)).
   Ticket ids are global, sequential, and permanent — branch names depend on them never changing.
   What else a ticket branch may carry: [workflow.md](docs/agents/workflow.md#stage-9--land-it), "One branch, one ticket".
2. **Two tables gate a ticket's tests.** A **test plan table** before the first test is written, which
   the user approves, or another session where the user has delegated that, within the limits of
   [workflow.md](docs/agents/workflow.md#stage-5--implement); a **coverage report table** when the ticket closes. Between them, `/tdd` governs
   the loop: for R rows, one seam, one test, one minimal implementation per cycle. Row kinds and their evidence:
   [workflow.md](docs/agents/workflow.md#stage-5--implement).
3. **Adversarial review runs a frozen prompt in fresh contexts.** Each axis in each round uses a new
   reviewer conversation without the parent transcript. Round 2 replays round 1's prompt verbatim; only the
   spec version changes. Two rounds is the ceiling. P0 findings surviving round 2 mean the epic is
   too large: split it and restart at stage 1. The softer size signals (P1 count at stage 3, ticket
   count at stage 4) are in [workflow.md](docs/agents/workflow.md).
4. **Verify against the surface that actually runs the behaviour.** `/agent-browser` drives
   Chrome/Chromium and Electron over CDP, so it verifies browser-reachable surfaces only. Any other
   surface — a native client, a daemon, a CLI, a game server — needs a harness this project supplies.
   State which surface a verification covers whenever you report one.
5. **Skills own their output.** Every `git commit` invocation (including amend) must use `/tw-emoji-commit`, PR descriptions use
   `/tw-emoji-pr-note`, release notes use `/tw-emoji-release-note`. Load the project copy even if a global skill has the same name. Generate and sanitize
   the message with that skill, then use a UTF-8 message file for Git. If one is
   unavailable, stop the affected action and report; do not write a fallback message.
6. **Landing needs the user's go-ahead (cantus).** Agents may commit on a ticket branch or on an epic's
   `specs/<NNNN-epic-slug>` branch. Merging into
   `main` (a PR merge or a local merge) happens only when the user approves that specific change;
   earlier approvals do not carry over. The approval names the PR (or branch) and its head
   commit, in the question or in the answer. The session that merges reads both at their source, not in a
   relayed quote, and asks the user when it cannot or when the head has changed. See
   [ADR-0014](docs/adr/0014-commit-and-landing-authority.md).
   Automated CI fixing on a ticket PR has limits: [workflow.md](docs/agents/workflow.md#stage-9--land-it).

## Language

All Chinese output uses Taiwan Traditional Chinese, including conversation, documents,
comments and Git messages. Keep customary English technical terms (commit, PR, API,
cache, log, debug). Correct inconsistent source wording before presenting it.
Document language and bilingual sync rules: [docs/agents/language.md](docs/agents/language.md).

## Repository layout

```
.proj.specs/
  OPEN-QUESTIONS.md               deferred architecture-level decisions
  NNNN-<epic-slug>/
    spec.en.md                    source of truth
    spec.zh-TW.md                 audit translation for the user
    traceability.md               {type x field x boundary} -> acceptance criteria
    review/prompt.md              the frozen adversarial-review prompt
    review/round-N.md             findings, graded P0 / P1 / P2
    reports/*.html                standalone evidence reports
    reports/T-NNNN/               a ticket's approved test plan and stage-6 dispositions
  _reports/                       project-level reports and committee records
.proj.handoffs/                   session handoffs; local only, gitignored
.proj.tickets/
  NNNN-<epic-slug>/
    T-NNNN-<slug>.md              status lives in frontmatter, not in the path
docs/adr/                         architecture decisions
docs/agents/                      the docs this file points at
.proj.tickets/0000-maintenance/   lightweight-path tickets (cantus)
.proj.tickets/_legacy/            work frozen during the harness-agile migration (cantus)
.proj.specs/_legacy/              pre-migration spec snapshots; not review evidence (cantus)
.scratch/                         local engineering artifacts; gitignored
```

Both `.proj.specs/` and `.proj.tickets/` are committed: they are the evidence chain behind every
review and every deferral. `.proj.handoffs/` is not: a handoff expires, so it stays out of history.

## Build and test commands

Python 3.10+ with `uv`. Install the development extras, then run the checks CI runs:

```bash
uv sync --extra dev --extra serve --extra providers --extra tui --extra huggingface
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python -m pytest -q   # CLI tests spawn `cantus` from PATH
.venv/bin/ruff check .
.venv/bin/mypy cantus
bash scripts/check_no_dev_paths.sh
<path of a Python 3.11 or later> scripts/verify-project.py   # collaboration structure
npm run docs:build                  # VitePress documentation site
```

Run Python from the repository root with `.venv/bin/python`: a bare `python -c` there can import
the local `cantus/` source instead of the installed package. `python` and `python3` can be shell aliases
(for example of `uv run`, which makes an environment of its own), so call an interpreter by its path.

## Reference

- **[docs/agents/workflow.md](docs/agents/workflow.md)** — the nine stages in full: entry conditions, gates, the walking-skeleton exemption, epic close-out, the committee, branching and landing.
- **[docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)** — where specs and tickets live, ticket frontmatter, the six status views, how blocking is derived.
- **[docs/agents/review.md](docs/agents/review.md)** — the four adversarial-review axes, P0/P1/P2 grading, and the two-stage security review.
- **[docs/agents/language.md](docs/agents/language.md)** — which documents are English, which are Traditional Chinese, and how the bilingual spec stays in sync.
- **[docs/agents/domain.md](docs/agents/domain.md)** — how to consume `CONTEXT.md` and ADRs while exploring.

## cantus additions

### Developer LLM wiki

#### Schema

Project: `cantus`. Wiki follows the shipped `research` profile (v1.0.0) defined by the wiki-schema capability suite.

- Sources live under `docs/llm_wiki_raw/` and are immutable.
- Wiki pages live under `docs/llm_wiki/` and are agent-maintained.
- Source pages MUST declare `source_url`, `ingested_at`, `source_type` (one of `paper`, `article`, `book`, `podcast`).
- `docs/llm_wiki/synthesis.md` accumulates cross-source synthesis.
- `docs/llm_wiki/log.md` uses strict format `#### [YYYY-MM-DD] <op> | <title>`.

#### Ingest

When a new source is dropped into `docs/llm_wiki_raw/`, the agent reads it, summarizes the key takeaways, files a source page under `docs/llm_wiki/pages/`, updates `docs/llm_wiki/index.md`, refreshes related entity and concept pages, refines `docs/llm_wiki/synthesis.md`, and appends a strict-format entry to `docs/llm_wiki/log.md`.

#### Query

The agent reads `docs/llm_wiki/index.md` first, then drills into relevant pages and `docs/llm_wiki/synthesis.md` to compose answers. Citations link back to source pages.

#### Lint

Periodic lint passes detect contradictions across pages, stale claims, orphan pages, missing cross-references, and synthesis gaps.

### Roadmap and architecture visualisations (not versioned)

Roadmap and architecture HTML such as `cantus-roadmap.html` and `cantus-explorer.html` are local
engineering artifacts and are **not version-controlled**. Generate or update them only under
**`.scratch/roadmap/`**, which `.gitignore` excludes:

- `.scratch/roadmap/cantus-roadmap.html`: decision audit, timeline and progress dashboard
- `.scratch/roadmap/cantus-explorer.html`: interactive layered architecture and per-scenario data-flow simulation

The two files link to each other by relative path and must stay in the same folder. Never write them
at the repository root and never `git add` them.
