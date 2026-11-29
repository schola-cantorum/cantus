---
id: T-0030
title: Prepare the v0.7.0 release commit (version, CHANGELOG, published anchors, llms.txt)
epic: 0000-maintenance
status: done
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
- Gate 1 (2026-11-29): workflow `wf_d0d6c1ff-072` reviewed `v0.6.0..0427e97` with the project
  security-review skill in five lenses (serve and TUI; core; adapters; CI and scripts; cross-ticket),
  on a detached worktree at `0427e97`, with one independent false-positive reviewer per candidate
  (24 agents, none failed). 19 low candidates: two of them (serve-01 and cross-ticket-2) are the same
  true positive (HTTP-client-controlled argument keys reach the TUI Inspector as Textual markup;
  present since v0.6.0); 17 false positives. The user decided to ship v0.7.0 with it as a known item:
  OQ-020 records it and takes over SEC-T0013-1's never-opened ticket; the CHANGELOG lists it. The
  report is `.proj.specs/_reports/release-v0.7.0-security.md`.
- Stage 6 (2026-11-29): `/code-review` on `0427e97..65a8c1a`, Standards and Spec, each a fresh
  `harness-reviewer`; no high. Standards: 18 rule findings (medium S1–S5) and 3 smells. Spec: 11
  (medium F1, F2, F7). The user chose "fix as suggested":
  - CHANGELOG regenerated with `/tw-emoji-release-note`: the stale pillow bullet now says #49's
    acknowledgement was removed in #71 (S1); #70 to #74 were weighed and #71's user-facing change is
    added, while #70 (the guide, already linked), #72, #73 and #74 (internal records) are left out
    (S2); a "Known behaviour" heading with OQ-017 and OQ-019 (S3/F1); a "Contributors" heading for
    T-0029 (F11); the version line (S8); link definitions moved to the end of the file (S9); C2 marked
    with what was verified and what is inferred, "or api-key" and the promised fix removed (S12/F4);
    the bash-only qualifier for the docs-route variables (S11); the zh-tw heading name (S17); OQ-020.
  - `task_template.ipynb`'s note rewritten: an older tag fails the imports, and a runtime that already
    imported cantus must be deleted so the new version is imported (S5, F10).
  - `errors.md` en/zh-tw: the grammar is `cantus/grammar/`; the range `fdf6359..0427e97` is named; it
    covers `cantus/core/agent.py`, `cantus/core/registry.py`, `cantus/grammar/` and `cantus/model/`,
    and `git diff --stat` prints nothing for them (S13/F6).
  - Residual list below (S6/F2); nbformat validation recorded (F8); every check is re-run on the
    pushed commit (F7/S7); the release commit's own diff gets a security-review pass (S4).
  - Recorded, not changed: `AGENTS.md`/`SECURITY.md` claim 0.7.0 on the branch and for the minutes
    between the merge and the publish (S14/F9; decision 3); the lightweight qualification (S15, the
    user's decision); heading emoji ✨ as in 0.6.0 (S16); "發佈"/"發布" both Taiwan usage (S18); the
    interactive manual's "v0.5.0 architecture" belongs to gate 3's knowledge-graph review item (F5);
    older CHANGELOG sections' undefined `[#NN]` references (for example `[#33]`, `[#28]`, `[#35]`) are
    pre-existing and still plain text (F3); smells J1–J3.
- Residual hits of the AC grep after the fixes, with reasons:
  - `README.md:219-220`, `README.zhTW.md:219-220`: the migration-guide list (history).
  - `docs/agents/README.md:34`, `pyproject.toml:170`, `:198`, `:297`, `:348`: history (ADR-0010
    summary; comments naming the version a feature arrived in).
  - `docs/site/cookbook/errors.md:236`, `:238`, zh-tw same lines, `docs/api/cookbook/errors.md:233`,
    `:235`: the 0.6.0 measurements behind OQ-015 (history).
  - `notebooks/task_template.ipynb:69`: "a tag before v0.7.0, such as v0.6.0, makes the imports fail"
    (a true compatibility statement).
  - `docs/interactive/**`, `docs/site/public/interactive/**` (10 lines): the interactive manual is a
    snapshot of the v0.5.0 architecture; reviewing it is gate 3's second sign-off item.
  - Correct only once the tag exists: the channel pages' `cantus-agent[serve]>=0.7.0`, the
    `blob/v0.7.0` links in `cantus/_deprecation.py:11` and `cantus/core/agent.py:153`, the Colab
    links in the READMEs and notebooks.
- nbformat: `notebooks/task_template.ipynb` and `notebooks/admin_setup.ipynb` validate with nbformat 4
  after the edits (run with `uvx --from nbformat`).
- Gate 1, second part (2026-11-29, S4): workflow `wf_f763a963-814` reviewed the release commit's own
  diff `0427e97..6dafae0` with the security-review skill (one candidate reviewer, one independent
  false-positive reviewer per candidate, 11 agents, none failed). 10 candidates: rc-1 and rc-3 true
  (low; the CHANGELOG understated OQ-020 and C2), 8 false positives. Both CHANGELOG bullets were
  revised with `/tw-emoji-release-note`. With the first part, the review covers `v0.6.0..` the
  release commit, as ADR-0013 item 1 asks. Report: `.proj.specs/_reports/release-v0.7.0-security.md`.
- Gate 2 (2026-11-29): `/evidence-report` at `.proj.specs/_reports/release-v0.7.0.html`: contents,
  gate status, the six known items shipped, cost, a 16-row evidence table (13 verified, 3 inferred),
  out-of-scope, and the decision for the user. Self-contained (no external requests).
- Final checks on `b183ac3` (the PR head): pytest 1961 passed, ruff, mypy, `check_no_dev_paths.sh`,
  `verify-project.py` and `npm run docs:build` pass; `docs/api/` regenerates unchanged; both notebooks
  validate with nbformat; a wheel built from `git archive b183ac3` asserts `0.7.0` for the
  distribution and `cantus.__version__`.
- Gate 4 (2026-11-29): PR #79's `cross-platform-install` run 46266592343 passed on ubuntu-latest,
  macos-latest and windows-latest; each log shows `cantus_agent-0.7.0.tar.gz` and the wheel built from
  it, and `version = 0.7.0 (distribution), 0.7.0 (module)`. The merge commit's push run on `main`,
  46267150414 on `1950448`, passed on all three.
- Gate 3 (2026-11-29): the user reported the six `docs/DOCS_RELEASE_SIGNOFF.md` items signed off.
- Merged as `1950448` (#79), squash. The PR was merged before this record was written, as with #77;
  this close-out PR carries it.
- Release (2026-11-29), with the user's approval after the merge: annotated tag `v0.7.0` ("cantus
  v0.7.0") on `1950448`, pushed; GitHub release "cantus v0.7.0" created from it with notes produced by
  `/tw-emoji-release-note` (the `[0.7.0]` section of the tagged `CHANGELOG.md`, links made absolute to
  the tag, plus the migration guide and the two gate reports). `release.yml` run 46267524027 built the
  sdist and wheel, passed `twine check --strict`, and published to PyPI:
  `https://pypi.org/project/cantus-agent/0.7.0/` lists `cantus_agent-0.7.0-py3-none-any.whl` and
  `cantus_agent-0.7.0.tar.gz`.
- After publishing (T-0029's follow-up): `UV_NO_CACHE=1 bash scripts/smoke_install.sh 0.7.0` on macOS
  installed `cantus-agent==0.7.0` from PyPI and passed every PyPI-mode step: `cantus` from the venv's
  site-packages with matching version 0.7.0, `cantus serve --help`, the `[runtime]` extra, bitsandbytes
  absent on Darwin. Linux and Windows were not run in PyPI mode. Evidence (local):
  `.scratch/T-0030/pypi-smoke-0.7.0.txt`, `t30-final-checks.txt`, `gh-release-v070.md`.

## Coverage report

| AC | Evidence | Result |
|---|---|---|
| AC grep: no published 0.6.0 anchor or pre-release claim; what remains listed with a reason | residual list in the Comments above | met |
| A wheel from the branch asserts 0.7.0 | `git archive b183ac3` wheel; PR #79 smoke logs on three OSes; PyPI-mode smoke | met |
| CHANGELOG entry from `/tw-emoji-release-note`, version 0.7.0, `[#NN]` of `[0.7.0]` resolve, Changelog page builds | `CHANGELOG.md` at `v0.7.0`; 20 link definitions at the end; docs build | met; older sections' undefined references recorded as pre-existing |
| Notebooks valid; only Markdown and parameter text changed; Colab links name v0.7.0 | nbformat validation; the diff; the tag now exists | met |
| Sweep, parity, pytest, ruff, mypy, guards, verify-project, docs build; three-OS smoke shows 0.7.0 | final checks on `b183ac3`; runs 46266592343 and 46267150414 | met |
| Gate 1 and gate 2 reports on the branch; gate 3 signed off; nothing merged before the four gates held | `.proj.specs/_reports/release-v0.7.0-security.md`, `release-v0.7.0.html`; gate 3 above; the merge followed gate 4 and the user's sign-off | met |
| Stage 6 runs | Comments (stage 6 and its dispositions) | met; the fixes after stage 6 were checked by gate 1's second part, not by a second stage 6 |

Not covered: Linux and Windows in PyPI mode; Colab with 0.7.0 (OQ-015 stands); the two
multi-provider smoke notebooks (decision 5); a real browser for C2 and OQ-020.

