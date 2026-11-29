---
id: T-0030
title: Prepare the v0.7.0 release commit (version, CHANGELOG, published anchors, llms.txt)
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Bumps the version string and refreshes documentation, notebook Markdown, llms.txt and the CHANGELOG for the release. The only runtime effect is the version value that /health and the OpenAPI info report (cantus/serve/dashboard.py:96, cantus/serve/app.py:139); shapes and symbols do not change, which the user accepted on 2026-11-29 as not an API change. No change to tests, workflows, dependency declarations or guard scripts, so stage 7 is skipped under ADR-0012:19-21.
---

## Context

All work planned before v0.7.0 has landed: epic 0001 (Tool rename), T-0027 (#76), T-0028 (#75) and
T-0029 (#77, #78). ADR-0013 requires four gates before a version is published, and gate 1 reviews the
diff from the previous tag to the release commit, so the release commit has to exist first. The user
decided on 2026-11-29 that this preparation is a lightweight ticket, merged to `main` before the
gates run, and that the gates and the tag use `main`'s HEAD after the merge.

Verified on `0427e97`:
- the version is `0.6.0` in `pyproject.toml:7` and `cantus/__init__.py:19` (`uv.lock` is untracked);
- `CHANGELOG.md:7` holds `## [Unreleased]` with the Tool-rename entry from T-0019; it does not mention
  T-0027 (serve exposure docs) or T-0029 (install smoke), and its `[#NN]` references have no link
  definitions anywhere in the file, so they render as plain text;
- published anchors still name v0.6.0: `README.md` and `README.zhTW.md` (Colab badges and table,
  `pip install` and `git+` examples, the health example), `notebooks/README.md:34-37`,
  `notebooks/task_template.ipynb:55`, `:66`, and the note at `:69` that 0.7.0 "is not released yet",
  `docs/site/protocols/serve.md:38`, `:220` and the zh-tw mirror, `SECURITY.md:17` ("0.6.x"),
  `AGENTS.md:64` ("v0.6.0 is on PyPI");
- `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md:3-5` says "Status: unreleased", and its V5 note
  (`:2098-2103`) describes installs from `main` before the release;
- `llms.txt:7-9` still names **v0.5.0**: the v0.6.0 release missed it, and T-0020 planned a separate
  reminder ticket that was never opened. The user decided on 2026-11-29 to fold it into this ticket,
  which replaces that reminder ticket.

## Decisions (user, 2026-11-29)

1. A lightweight ticket on `tickets/T-0030/release-v0-7-0`, not a `release/*` branch.
2. The never-opened llms.txt reminder ticket from T-0020 is folded in here.
3. **Order (revised at the stage-4 gate):** the gates run before this ticket merges, so `main` claims
   0.7.0 only for the minutes between the merge and the tag. ADR-0013 gate 1 reviews
   `v0.6.0..0427e97` (all code that ships) now; this ticket's own diff (version, docs, CHANGELOG,
   reports) is covered by its stage 6, and together the two cover `v0.6.0..` the release commit.
   Gate 2's report and gate 1's report are committed on this branch, so they are in the release
   commit. The user signs off gate 3 and the PR's three-OS smoke covers gate 4 before the merge. After
   the merge the tag goes on **this ticket's merge commit** (not a later HEAD), immediately. If a gate
   finding needs a code fix, the fix lands first on its own path and gate 1 reviews the added diff.
4. The CHANGELOG's Security section states the known, unfixed items: C2 (with auth `none`, a web
   page in the user's browser can make a loopback server run a tool) and OQ-018 (documentation
   routes stay public under auth), with the documented mitigations.
5. The two release-manager smoke notebooks (`notebooks/README.md:21-28`) are not run for this
   release; the evidence report says so and why (they need the user's provider keys).
6. `AGENTS.md`'s Status line is a factual update, made here without `/grill-with-docs`.

## Deliverable

1. **Version**: `0.7.0` in `pyproject.toml` and `cantus/__init__.py`.
2. **CHANGELOG** with `/tw-emoji-release-note` (hard rule 5). The version is fixed at **0.7.0** by
   the project (0.x: breaking changes bump the minor), overriding the skill's MAJOR rule. The skill's
   draft starts from the reviewed `[Unreleased]` text, which is kept, and adds T-0027 (bearer auth in
   the quickstart and cookbooks, documentation routes, OQ-017 to OQ-019), T-0028 (OQ-015 as a known
   limitation), the known security items of decision 4, and T-0029 under a contributor heading.
   `## [Unreleased]` stays at the top, empty. Link definitions are added for the `[#NN]` references
   the `[0.7.0]` section uses; older sections' undefined references are recorded as pre-existing.
   The date is the day the entry is written; if the tag is cut on a later day, the date is updated
   on this branch before the merge.
3. **Published anchors** → v0.7.0 / 0.7.0: both READMEs (badges, table, `pip install`, `git+`,
   health example, and the "most recent" migration line if present), `notebooks/README.md`,
   `notebooks/task_template.ipynb` (`cantus_version` default, tag example, and the "not released yet"
   note rewritten), `notebooks/admin_setup.ipynb:17`, both serve pages' health examples,
   `SECURITY.md` (0.7.x), `AGENTS.md` Status, `docs/README.md:64` ("most recent" guide).
4. **Pre-release wording**: `docs/site/cookbook/errors.md:236` and its zh-tw mirror ("0.7.0 is
   expected to have it too ... before the release (inferred)") become a statement that v0.7.0 ships
   with the limitation, keeping the inferred/verified marks; the migration guide's status line says
   released in v0.7.0, and its V5 note becomes a historical note with the same heading text, so the
   anchor survives for external bookmarks.
5. **`llms.txt`** Versioning lines → v0.7.0.
6. `docs/api/` regenerated (`npm run docs:api`).
7. **Gate reports on this branch**: `.proj.specs/_reports/release-v0.7.0-security.md` (gate 1) and
   `.proj.specs/_reports/release-v0.7.0.html` (gate 2, `/evidence-report`).

Out of scope: the tag, the GitHub release and the PyPI publish (after the merge, with the user's
approval); `docs/migrations/*` other than the v0.6→v0.7 guide; ADRs, `pyproject.toml` comments and
`cantus/` docstrings that name v0.6 as history; tests' fixtures; any behaviour change.

## Acceptance criteria

- `git grep -nE "v?0\.6\.0|0\.6\.x|v0\.5\.0|[Uu]nreleased|not released|before the release"`
  outside `CHANGELOG.md` history, `docs/migrations/`, `.proj.*`, `docs/adr/`, `docs/llm_wiki*`,
  tests and the `MIGRATION_v0.6.0_to_v0.7.0.md` file name finds no published anchor or pre-release
  claim; what remains is listed with a reason (history; correct after the tag, such as the channel
  pages' `>=0.7.0` and the `blob/v0.7.0` links in `cantus/_deprecation.py:11`, `cantus/core/agent.py:153`).
- A wheel built from the branch reports `0.7.0`, asserted (`importlib.metadata.version` and
  `cantus.__version__` both equal `0.7.0`), not only printed.
- The CHANGELOG entry was produced with `/tw-emoji-release-note` and says 0.7.0; every `[#NN]` in the
  `[0.7.0]` section resolves; the docs site's Changelog page builds.
- Notebooks stay valid JSON (nbformat); only Markdown and parameter text change; Colab links name
  `v0.7.0` (they resolve once the tag exists, minutes after the merge).
- `tests/test_rename_sweep.py` passes (no legacy names in the rewritten text), with pytest, ruff, mypy,
  `check_no_dev_paths.sh`, `verify-project.py`, `npm run docs:build` and the parity tests; the PR's
  three-OS install smoke passes and its logs show version 0.7.0 (gate 4).
- Gate 1 and gate 2 reports exist on the branch; gate 3 is the user's sign-off, recorded in the
  ticket; nothing merges before all four gates hold.
- Stage 6 (`/code-review`) runs on this ticket's diff.

## 給使用者（zh-TW）

這張票做出 v0.7.0 的發版 commit，並在合入之前跑完 ADR-0013 的 gate（你 2026-11-29 在 stage 4 gate 改的順序）：

- **發版 commit**：版本號改成 0.7.0；用 `/tw-emoji-release-note` 產生 CHANGELOG `[0.7.0]`，版號固定 0.7.0，
  以已審過的 `[Unreleased]` 為基礎，補上 T-0027、T-0028、T-0029，並在 🔒 段寫出已知未修的 C2 與 OQ-018；
  README、notebook、serve 頁、`SECURITY.md`、`AGENTS.md` Status、`docs/README.md` 改成 0.7.0；`errors.md` 和遷移指南的
  「發版前」說法改成已發佈；`llms.txt` 從 v0.5.0 更新到 v0.7.0。
- **Gate**：gate 1 現在就審 `v0.6.0..0427e97`（所有要發的程式碼），這張票自己的 diff 由 stage 6 審；gate 2 的
  evidence report 也放在這個 branch；gate 3 由你簽核；gate 4 是這個 PR 的三 OS smoke。四項都過、你核准後才合入，
  合入後馬上在那個 merge commit 打 tag。兩本 multi-provider smoke notebook 這次不跑，在報告裡註明。
- `/health` 和 OpenAPI 回報的版本值會變成 0.7.0，你同意這不算 API 變更。

## Comments

- Verification surfaces: the built wheel (version), the docs site build (Changelog page, anchors), the
  notebooks as JSON, and the PR's CI.
- Stages 1, 4, 5, 6, 8 and 9 run (ADR-0012). No test code changes are planned, so no test plan table.
- Stage-4 gate (2026-11-29): `harness-challenger` returned "conditional". Its main objection, that
  merging before the gates lets `main` claim 0.7.0 before the release is certain and that report
  commits move HEAD, led the user to reorder (decision 3). Also accepted: the missed anchors
  (`errors.md:236` pre-release wording, `docs/README.md:64`, `admin_setup.ipynb:17`), a wider AC grep,
  an asserted version check, the 0.7.0 override of the skill's MAJOR rule, link definitions scoped
  to the `[0.7.0]` section, ADR-0012:19-21 as the reason to skip stage 7, external bookmarks as the
  reason to keep the V5 anchor, and the `/health` value change named in `lightweight_reason`. The user
  answered the three open questions (decisions 4 to 6).
