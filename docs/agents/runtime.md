# Runtime adapters

Use the shared contract and active-runtime section for skills, delegation and tools;
read the handoff section when writing or resuming from a handoff, and the shell and tool pitfalls
before running commands. Reuse unchanged context already loaded.
The shared rules live in `AGENTS.md`. This document contains the operational rules
needed by an adopted project and is independent of removable template history.

## Shared skill contract

Each runtime owns a complete, independent skill tree: `.claude/skills/<name>/` for
Claude Code and `.agents/skills/<name>/` for Codex. Anthropic and OpenAI publish
different prompting guidance, so a same-named skill may be worded differently per
tree; edit the tree for the runtime being tuned, and port a behavior change to the
other tree deliberately. Each tree carries only its own runtime's metadata (Claude
frontmatter such as `disable-model-invocation`; Codex `agents/openai.yaml`). A skill
may exist in one tree only; the skills named in the pipeline and hard rules exist in both.
Read the project copy for the active runtime when a user-level skill has the same
name; helper paths resolve relative to that loaded SKILL.md. Keep reference files
and scripts with their skill. Provenance: [skill-sources.json](skill-sources.json).
cantus keeps no `skills-lock.json` (deleted when it adopted harness-agile). Per-skill upstream
provenance is in the provenance file (`source`, `prior_mirror_record`, `licensing`), and per-file
template hashes are in [template-source.json](template-source.json). Template skills are updated
through `harness-agile migrate`, not `npx skills`; cantus-only skills (`eli5`) are updated from the
upstream named in their provenance entry. Local adaptations are listed in the provenance file and
must be preserved or reapplied during updates.

| Upstream wording | Claude Code | Codex |
| --- | --- | --- |
| Invoke `/name` | Use `/name` or native Skill tool | Explicit `$name` or `/skills`; read SKILL.md when instructed by path |
| Call Skill tool | Native Skill tool | Load and follow the named project skill with available tools |
| Task / sub-task / background agent | Native Agent tool | Native spawn/collaboration tools |
| Read / Glob / Grep / Bash | Native tools | File/shell tools; prefer `rg` for search |
| WebSearch / WebFetch | Native web tools | Native search/browser tools, with primary sources |
| AskUserQuestion | Native question tool | Available question tool or ordinary conversation |

A skill present in both trees keeps one invocation policy: Claude
`disable-model-invocation: true` pairs with Codex `agents/openai.yaml`
`policy.allow_implicit_invocation: false`. Ask for the
user's explicit invocation when required, rather than carrying out the skill's steps by hand;
an existing explicit instruction carries forward. Other skills remain discoverable. Do not interpret Claude-specific shell
injection syntax or frontmatter as a Codex permission grant.

Shared product state belongs in AGENTS.md. If an older skill calls the Charter or
build commands "CLAUDE.md", read or edit the corresponding section in AGENTS.md;
keep CLAUDE.md as the import adapter. Tracker conventions override upstream `.scratch/`
examples. Skills that explicitly require a particular output destination retain it
unless a project adapter or the user states otherwise.

### Shell and tool pitfalls

Seen repeatedly in this project's sessions; each cost a wrong result that looked like a product
failure or a lost edit.

- A shell heredoc whose delimiter is unquoted runs backticks and `$(...)` inside it. Quote the
  delimiter (`<<'EOF'`) or write the file with an editing tool.
- `cd` inside a command can move the session's working directory for later commands. Use absolute
  paths or `git -C <path>`.
- zsh does not split an unquoted `$var` into words, and `$var:x` is a modifier, not text: a loop over
  a space-separated list runs once, silently. Use arrays, `${var}` or `bash -c`.
- Running Python from the repository root: see AGENTS.md, "Build and test commands".
- Some editing tools refuse to overwrite a file that a script changed since the tool last read it;
  read it again first.

## Claude Code

`CLAUDE.md` imports `@AGENTS.md`; use `/memory` to inspect loaded instructions.
Use `/skills` and `/agents` to inspect discovery after a fresh session. Project
skills are real directories in `.claude/skills/`, tuned for Claude; edit them in place
and run `scripts/verify-project.py` as AGENTS.md shows. Existing user or managed
permissions continue to apply; the template does not enable permission bypass.

Project roles in `.claude/agents/`:

- `harness-reviewer`: file-reading tools, one axis per invocation. For stage 3,
  the parent supplies the spec packet defined in [review.md](review.md). For code
  or security review, it supplies exact Git base/HEAD, captured diffs and requested
  pending/untracked contents.
- `harness-reviewer-shell`: the same for one reviewer of stage 6 or 7, with a tool that runs commands in a
  sandboxed copy.
- `harness-challenger`: metacognition. Examines the main session's plans,
  decisions and findings and the reasoning behind them; returns evidence and an
  advisory verdict, and edits nothing.
- `harness-executor`: applies an approved, fully specified change and runs the
  named checks; it has no Skill tool, so the parent transcribes any skill steps.
- `harness-researcher`: primary-source research with native web and file tools;
  returns citations so the parent can save the research artifact.

Role models and when to delegate are in [claude-orchestration.md](claude-orchestration.md).
The main session keeps the user's model choice; model brands are not
cross-runtime workflow requirements. Native plan mode and interactive requirement interviews fit stage 1;
native agents can independently review the resulting evidence.

For stage 3, start a new `harness-reviewer` invocation for each axis and round;
do not resume a previous agent or forward the parent transcript. Inspect the
effective host behavior, including any attached memory. Pass explicit packet and
project-rule paths from [review.md](review.md). If the host can omit automatic
CLAUDE.md loading, supply the necessary rules explicitly; that option is not a
new minimum-version requirement. Keep the role's existing model and read tools.
If a fresh conversation cannot be established, report stage 3 as incomplete.

Auto-fix on a pull request follows the limits in [workflow.md](workflow.md#stage-9--land-it).

For security review, explicitly read `.claude/skills/security-review/SKILL.md`.
The built-in `/security-review` remains a host capability, not proof that this
project's adapted skill was loaded. Optional built-ins and installed MCP tools can
supplement the shared workflow; record what they actually verified.

## Codex

For Codex prompt and skill execution boundaries, use [codex.md](codex.md). When the
user's model differs from `runtime_trees.codex_tuned_for` in the provenance file,
re-tune the Codex surfaces with `$tune-skills`.

Codex reads `AGENTS.md` and discovers project skills in `.agents/skills/`.
`.codex/config.toml` supplies project defaults only after the user trusts this
checkout in their Codex environment. Keep trust decisions and account credentials
local. CLI overrides, managed policy and the active host's permissions take priority.

`.codex/agents/*.toml` defines the Codex Agent roles `harness-reviewer` and `harness-researcher`. Models
and reasoning effort inherit the session. Read-only sandbox defaults express their
role, but the active runtime may override them; check effective permissions and keep
the assignment read-only. The parent captures Git context and writes final reports. Codex has no
`harness-reviewer-shell`: one `harness-reviewer` of stage 6 or 7 tries what its read-only sandbox lets run.
Use the available native agent API with these roles where supported; an API without
custom-role selection can receive the role instructions explicitly.

For stage 3, explicitly disable parent-conversation inheritance on each new
reviewer invocation. For an API exposing `fork_turns`, use `fork_turns: "none"`;
use `fork_context: false` only if that is the actual host schema. Omission is not
proof of freshness. Select `harness-reviewer` when supported, otherwise provide
its role instructions explicitly. Pass the required packet/rule paths and one
axis; do not reuse an agent ID in round 2. Record actual launch/read/completion
evidence as [review.md](review.md) requires. Freshness does not change sandbox,
trust, model or tool permissions, and does not disable external memory services.

The configured four child slots are a preference, not a promise: use fewer or batch
when the host limits concurrency. For stage 3, unavailable fresh subagents mean
the gate is incomplete; isolated local passes are diagnostics only. Other review
stages retain their own documented fallback and disclosure rules. Keep all four
spec-review axes and the two-round ceiling.

Codex can use its terminal, patching tools, app worktrees and native `review` for
implementation and verification. Native `review` is a supplemental opinion; stage 6
still needs the standards/spec evidence required by the project `code-review` skill.
Either runtime can implement, research or review; task placement follows available
tools and observed results, not an assumed model ranking.

## CodeGraph MCP

Both runtimes register the [CodeGraph](https://github.com/colbymchenry/codegraph) MCP
server for this project: Claude Code in `.mcp.json`, Codex in `.codex/config.toml`. Each
runs `npx -y @colbymchenry/codegraph@1.6.2 serve --mcp` with `DO_NOT_TRACK=1`, the same
pinned version that produces the `docs/codegraph/` snapshot. Change both entries and that
snapshot's version together.

- **Build the index once per checkout:** `DO_NOT_TRACK=1 npx -y @colbymchenry/codegraph@1.6.2 init -y .`.
  Without `.codegraph/codegraph.db` the server still starts, and its tool answers that no
  project is loaded.
- **What it adds:** one tool, `codegraph_explore`, that returns relevant symbols' source,
  call paths and a blast-radius summary. While a session runs, the server watches files and
  re-syncs the index; on connect it reconciles edits made while it was stopped.
- **Approval stays per machine.** Claude Code asks before it enables a project MCP server;
  approve it, or set `enabledMcpjsonServers` in your local `.claude/settings.local.json`.
  Codex loads the entry only after you trust this checkout.
- **Native Windows:** if Claude Code cannot launch `npx` directly, override the server in
  your local scope with `cmd /c npx …` rather than editing the shared `.mcp.json`.
- **Evidence:** CodeGraph is a static index. Use it to find code; confirm a behaviour by
  reading the source or running the test, and do not cite a graph answer alone as
  review evidence.

`init` creates `.codegraph/` with its own `.gitignore`, so the database, daemon socket,
pid and log files never enter Git.

## Cross-runtime handoff and concurrent work

One writer owns a ticket checkout. Concurrent implementations use separate ticket
branches/worktrees. Independent readers may share a checkout only while the writer
keeps its captured review surface stable; a mutation run is a write, so it waits until every reviewer of
the checkout has reported, or runs in a copy. Do not automatically create a reviewer
worktree: its default starting ref might omit the change being reviewed.

Use the project `handoff` skill to create the transfer document in `.proj.handoffs/`.
That directory is gitignored and local to one checkout, so a handoff for another
machine or worktree travels by the user copying the file. Link existing artifacts
instead of copying their contents. Include:

- Ticket, spec and traceability paths; intended outcome and approved decisions.
- Repository/worktree path, branch, base and HEAD; tracked and untracked changes.
- Checks actually run, results, unverified areas, remaining actions and blockers.
- Project skills needed next, using the receiving host's invocation syntax.

A session handoff carries state only: where the work stands, what is open and what was decided. Procedure,
role rules and pitfalls that hold beyond one session belong in the committed documents (this file,
[workflow.md](workflow.md), [claude-orchestration.md](claude-orchestration.md)); a handoff that finds
one missing names it as an open item rather than carrying it forward. A handoff never refers the
reader to an archived or expired handoff, and facts such as commit ranges, owners and counts are
re-derived with the command that produced them, not copied from an earlier handoff.

The receiving agent first checks the handoff's frontmatter. It is expired once the
current time is past `expires.at`, or once `sessions_used` has reached
`expires.sessions`; report an expired handoff to the user and resume from it only
on their confirmation. Otherwise increment `sessions_used` in the file, read
AGENTS.md, verify `git status` and HEAD, then resume.
Do not transfer credentials or assume conversation history crosses products.

## Verification and updates

Run `scripts/verify-project.py` (interpreter: AGENTS.md) before handing a copy to another runtime.
It checks local structure and portability, not model quality or pipeline completion.
In cantus, `tests/` is the product test suite (see `AGENTS.md`); the template's own
initialization tests are not present. Fresh sessions should confirm skills
and native roles in their actual host; a long-running session may have an old catalog.

External CLIs (Python 3.11+, Git, agent-browser, gh/glab when used) and MCP account
connections are installed per machine. No API key, browser profile, home path or
global skill symlink is copied into the project. Browser verification may use the
host's native browser tools when the documented surface and evidence are equivalent.
