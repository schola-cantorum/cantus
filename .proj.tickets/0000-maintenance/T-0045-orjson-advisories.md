---
id: T-0045
title: Supply-chain audit fails on four orjson advisories that have no fixed release
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Adds acknowledgements to .github/workflows/supply-chain.yml, rewrites that file's rule for where an acknowledgement goes, and adds the records around them. No change to cantus/ runtime behaviour or public API, and no dependency declaration changes. The workflow edit means stage 7 still runs.
---

## Context

On 2026-12-11 `pip-audit (main)` and `pip-audit (openhands)` failed on PR #88 (run 48715665712) with
`orjson 3.13.0` and `PYSEC-2026-4403`, `-4404`, `-4405`, `-4406`. The PR changes no dependency,
workflow or script; the advisories were published on 2026-12-08 and 2026-12-10 against 3.13.0, the
newest release since October, which the audit had very likely been installing all along (inferred). Every branch fails the same way until this is handled.

Findings (`.proj.specs/0000-maintenance/reports/T-0045/research.md`): no fixed orjson release
exists, and no version the parents allow is outside the advisories, so a version bound cannot clear
the audit. cantus never imports orjson; it arrives through `dspy`, through `langchain` when installed
with `all`, and through `openhands`. The closures resolved for no extras and for `serve`, `tui`,
`mcp`, `huggingface` and the provider extras, each alone, hold no orjson. `cantus serve` does not use it.

## Deliverable

The audit passes again with the four ids acknowledged for `orjson 3.13.0` on the matrix entries of
the two groups that install it (`main`, `openhands`), each with a comment that says there is no
fixed release and how users of that group reach orjson. `acknowledged_for: "orjson==3.13.0"` makes
the job fail as soon as another orjson version is installed, which is the reminder to delete the
acknowledgement. The workflow's rule text now allows the per-group form for a package more than one
group installs (the user's choice on 2026-12-11, option B).

## Acceptance criteria

- The four ids are acknowledged in `.github/workflows/supply-chain.yml` on the `main` and `openhands`
  matrix entries with `acknowledged_for: "orjson==3.13.0"`, with the comment the workflow's own
  rules ask for; nothing else is acknowledged and
  `continue-on-error` is not used.
- `tests/test_guardrail_config.py` passes unchanged.
- The supply-chain workflow passes on this ticket's PR in all three groups (the real surface for
  this change).
- The frozen backlog ticket's log records the acknowledgement; stage 7's report is in
  `.proj.specs/0000-maintenance/review/security-T-0045.md`.

## 給使用者（zh-TW）

`orjson` 3.13.0 被公布了 4 個還沒有修正版的漏洞，所以每個分支的 supply-chain 檢查都會紅。cantus 自己不用 `orjson`，它是 `dspy`、`langchain`（和 `all` 一起裝時）與 `openhands` 這三個 extra 帶進來的；只裝 `cantus-agent[serve]` 的學生環境裡沒有它。版本限制救不了（沒有任何可用版本不在受影響範圍內），所以這張票在 workflow 裡明確認列這 4 筆、寫清楚理由與何時回頭看。你在 2026-12-11 選了寫在 `main` 與 `openhands` 兩個 group 各自的 matrix 項目上：只要裝到的 `orjson` 不再是 3.13.0（例如上游發了修正版），這個檢查就會紅，提醒把認列拿掉。例外：修正版若以解析不到的形式發布（例如 4.x，而 `openhands` 這邊的上層套件要求 `<4`；或只有 pre-release），該 group 會維持綠燈，要靠人工回頭看。workflow 裡的規則說明也跟著改成允許這種寫法用在多個 group 都裝的套件。

## Comments

- Stage 1 and 4 (2026-12-11): the user asked for the ticket and the investigation after the failure
  on PR #88, then chose option B (per-group acknowledgement with a version check) over the shared
  list. Research: `.proj.specs/0000-maintenance/reports/T-0045/research.md`.

- Stage 5 (2026-12-11). No test code changes, so the table needed no approval (workflow.md,
  lightweight path); it is recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check | `tests/test_guardrail_config.py` | the workflow still has the pip-audit job, its triggers, the three groups and no `continue-on-error` | the workflow file | AC 2 | an existing regression check, not evidence for the acknowledgement: it does not read those fields, so no mutation is claimed |
  | G | the audit step's script, run locally | control: orjson 3.13.0 with the entry's fields, exit 0. Mutations: the fields removed, exit 1 with the four ids; orjson 3.12.0 with the same fields, exit 1 with the stale message | the step's `run` text as the YAML parser returns it | AC 1 | throwaway environments holding only orjson and pip-audit 2.10.1 |
  | S8 (a stage-8 check on the real surface, outside R/G/P) | the workflow on this ticket's PR | all three `pip-audit` jobs pass; the log shows "Group-scoped acknowledgements: 4" for `main` and `openhands` and 0 for `mlx` | the real groups | AC 3 | the real surface |

- Coverage report (2026-12-11).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | workflow guardrails | `tests/test_guardrail_config.py` (65) | 65 passed with the change | AC 2 | the acknowledgement fields are not inspected by any test |
  | the audit step | local run, `reports/T-0045/step-local-run.txt` | control (acknowledged) exit 0 ("No known vulnerabilities found, 4 ignored"); fields removed exit 1 ("Found 4 known vulnerabilities in 1 package"); orjson 3.12.0 exit 1 with the stale message | AC 1 | the groups' full closures were not installed locally; the PR's workflow run covers them |

- Revisit when (the version check catches the first, and a parent dropping orjson altogether, since
  the job also fails when the package is absent; the rest is by hand): the orjson a group installs
  is no longer 3.13.0; orjson, or a fork the parents move to, publishes a
  fix the resolver does not pick (outside a parent's range: lmnr allows `<4`; a pre-release; another
  release line); dspy, langsmith as held by google-genai,
  or lmnr stops requiring orjson; the next release is prepared.

- Not done here, by scope:
  - A user-facing note that the `dspy` extra, `langchain` with `all`, and `openhands` install orjson
    3.13.0 with four unfixed advisories. The CHANGELOG's Security entry goes through
    `/tw-emoji-release-note` at release and should name PYSEC-2026-4403 to -4406, the extras, the
    known paths and that -4403 can act across requests in one process.
  - Bounding orjson below 3.10.6 in those extras, which by the OSV ranges would remove the two heap
    overflows (-4404, -4406) and keep -4403 and -4405 (research.md). It changes what users install;
    the user decides whether to open a ticket for it.
  - ADR-0001 still describes only `--ignore-vuln` with a comment; the per-group form (T-0021) and
    this ticket's rule change are in the workflow's own comments.
  - The step's code is unchanged: when the package is absent it reports `orjson none is installed`
    after a traceback from the version lookup, and it does not check that an acknowledged id belongs
    to the named package (accepted at T-0021, `review/security-T-0021.md`).
  - The claim that cantus's openhands adapter cannot import against openhands 1.16.0 (research.md)
    was not verified and is not handled here.

- Stage 6 and 7 (2026-12-11): two `harness-reviewer` invocations on the Standards and Spec axes and
  a security candidate pass with an independent false-positive pass read the uncommitted change.
  Dispositions: `.proj.specs/0000-maintenance/reports/T-0045/stage6.md`; security report:
  `.proj.specs/0000-maintenance/review/security-T-0045.md` (no finding at the report threshold).
  Acceptance criterion 3 was open at that point; see stage 8.

- Delta review of the fixes (2026-12-11): one `harness-reviewer` invocation read the committed
  workflow against `origin/main` and the records; findings G-1 to G-18 and their dispositions are in
  `reports/T-0045/stage6.md`. The comment edits that answer it were not reviewed again; they change
  no key, value or script line.

- Stage 8 (2026-12-11), on the real surface: the supply-chain workflow on PR #89, run 48726271901,
  head `cbc2e32`. All three jobs passed. `pip-audit (main)`: "Group-scoped acknowledgements: 4",
  "No known vulnerabilities found, 10 ignored" (the four orjson ids on the matrix entry and six
  matches from the shared list). `pip-audit (openhands)`: "Group-scoped acknowledgements: 4", "No
  known vulnerabilities found, 4 ignored". `pip-audit (mlx)`: "Group-scoped acknowledgements: 0", "No
  known vulnerabilities found". The PR's other seven checks passed at the same head (pytest on 3.10,
  3.11 and 3.12, ruff + mypy, the dev-path check, the collaboration-structure check, the docs
  build). Acceptance criterion 3 is met. Not verified: the stale-version failure on a real runner
  (covered by the local run only), and what the job does once a fixed orjson is published.
  The commit that adds this record changes the ticket only.

