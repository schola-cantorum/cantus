---
id: T-0047
title: Supply-chain audit fails on a pillow advisory whose fix is not released yet
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Adds one acknowledgement to two matrix entries of .github/workflows/supply-chain.yml, changes that file's audit step so each acknowledged id carries its package and version, and adds the records around them. No change to cantus/ runtime behaviour or public API, and no dependency declaration changes. The workflow edit means stage 7 still runs.
---

## Context

On 2026-12-22 `pip-audit (main)` and `pip-audit (openhands)` failed on PR #93 (run 50942074081) with
`pillow 13.0.0  CVE-2026-137940`. The advisory was published hours earlier. Every branch fails the
same way until this is handled.

Findings (`.proj.specs/0000-maintenance/reports/T-0047/research.md`): an ImageMath divide or modulo
of INT32_MIN by -1 kills the process. Every pillow release up to 13.0.0, the newest, is affected.
Upstream has merged the fix and names 13.1.0 as the fixed version, planned for 2027-01-02. No version
bound clears the audit, and older releases carry many more advisories. pillow arrives through the
extras `runtime` (so also `all`), `huggingface` and `openhands`. cantus does not import pillow, and
no scanned package in either group other than pillow itself uses ImageMath.

## Deliverable

The audit passes again with the one id acknowledged for `pillow==13.0.0` on the `main` and
`openhands` matrix entries, next to orjson's four. The step checked one package per entry, and the
workflow's rules asked for the script to be extended when a group needs a second. Each entry in
`acknowledged` is now `<package>==<version>:<ID>` and `acknowledged_for` is gone, so an id cannot
stay behind without a version check. The job fails as soon as either package is installed in another
version, which is the reminder to delete that package's entries.

## Acceptance criteria

- `CVE-2026-137940` is acknowledged in `.github/workflows/supply-chain.yml` on the `main` and
  `openhands` entries only, tied to `pillow==13.0.0`, with a comment that says why and when it goes;
  the orjson acknowledgement still works as before; nothing else is acknowledged and
  `continue-on-error` is not used.
- The step fails when any listed package is absent or in another version, and when an entry has any
  other form (an id without its package and version included).
- `tests/test_guardrail_config.py` passes unchanged.
- The supply-chain workflow passes on this ticket's PR in all three groups.
- Stage 7's report is in `.proj.specs/0000-maintenance/review/security-T-0047.md`, and the frozen
  backlog ticket's log records the acknowledgement.

## 給使用者（zh-TW）

`pillow` 13.0.0 被公布了一個漏洞（CVE-2026-137940）：用 `ImageMath` 對特製圖片做整數除法或取餘數時，程式會直接當掉；依公告的評定，影響只有程式中斷，不涉及資料外洩或竄改。所有已發布的版本都受影響，修正已經併入上游，預定隨 13.1.0 發布，計畫日期是 2027-01-02，所以今天沒有可以升級的版本。

cantus 自己不用 `pillow`；它跟著 `runtime`（在 Colab 跑 Gemma 用的 extra）、`huggingface` 和 `openhands` 裝進來。掃過的套件裡，除了 `pillow` 自己，沒有任何一個使用 `ImageMath`，所以已知的風險只剩「學生自己寫程式用 `ImageMath` 處理別人給的圖片」。這是用文字搜尋 Python 原始碼得到的結論：`torch`、`triton`、`bitsandbytes` 與 NVIDIA 相關套件沒有掃，也沒有實際執行攻擊範例。

這張票先認列這一筆，並綁定 13.0.0（檢查腳本也改成每個漏洞編號都綁著自己的套件與版本，避免清理時漏刪）：裝到的版本一變，檢查就會紅，提醒把認列拿掉。**合併這張票的 PR 就代表你接受這個風險，CI 的認列到 13.1.0 出來為止。** 已經裝好舊版 `pillow` 的環境不會自動升級，要由使用者自己更新。另一個選擇是不合併，讓每個 PR 的這兩項檢查一直紅到 13.1.0 發布。

## Comments

- Stage 1 and 4 (2026-12-22): the user asked for this repair as its own ticket and PR, preferring a
  real remedy and accepting an acknowledgement in T-0045's form if there is none.

- Stage 5 (2026-12-22). No test code changes, so the table needed no approval (workflow.md,
  lightweight path); it is recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | G | the audit step's script, run locally | control: both packages at the listed versions, exit 0. Mutations, each exit 1: pillow's entry removed; pillow 12.3.0; orjson 3.12.0; pillow absent; both packages absent; an id without its package and version; `pillow==none:<ID>` with pillow absent. Second control: no entries, exit 0 | the step's `run` text as the YAML parser returns it | AC 1, AC 2 | throwaway environments, not the groups' full closures |
  | check (an existing regression check, outside R/G/P) | `tests/test_guardrail_config.py` | the workflow keeps its triggers, groups and no `continue-on-error` | the workflow file | AC 3 | existing check; it does not read the acknowledgement field, so no mutation is claimed |

  Stage 8 is the workflow run on this ticket's PR (AC 4): all three jobs pass, with "Group-scoped
  acknowledgements: 5" for `main` and `openhands` and 0 for `mlx`.

- Coverage report (2026-12-22).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | the audit step | nine local runs, `reports/T-0047/step-local-run.txt` | both controls exit 0; the seven mutations exit 1, each naming its cause | AC 1, AC 2 | ran under bash 3.2 on macOS; the Linux runners' bash is covered by the PR's run (control only) |
  | workflow guardrails | `tests/test_guardrail_config.py` (65) | 65 passed with the change | AC 3 | no committed test runs the step's script; adding one changes test code and needs an approved plan |

- Revisit when: pillow 13.1.0 is on PyPI (planned 2027-01-02). The job then fails on every pull request and in the weekly run,
  which is intended: delete the pillow entry and its comment from both groups and correct the
  workflow's "As of T-0047" sentence. If 13.1.0 is out and the job stays green, something caps pillow
  or the fix came as a pre-release: look at it by hand. Also before the next release: the CHANGELOG's Security entry, written through
  `/tw-emoji-release-note`, should name this advisory and the three extras if it is still open.

- Not done here, by scope: a lower bound `pillow>=13.1.0` in the extras once it exists (it changes what
  users install; the user decides whether to open a ticket); a committed test for the step's script;
  ADR-0001 still describes only `--ignore-vuln`, as noted in T-0045.

- Stage 6 and 7 (2026-12-22): Standards and Spec reviews, a security candidate pass, an independent
  false-positive pass and a review of the fix. Dispositions: `reports/T-0047/stage6.md`; security
  report: `.proj.specs/0000-maintenance/review/security-T-0047.md` (no finding at the threshold).

- Stage 8 (2026-12-22), on the real surface: the supply-chain workflow on PR #95, run 50946069538,
  head `dc893d0`. All three jobs passed: `main` "Group-scoped acknowledgements: 5", "No known
  vulnerabilities found, 13 ignored"; `openhands` 5 and "9 ignored"; `mlx` 0 and "No known
  vulnerabilities found". AC 4 is met. The PR's `ruff + mypy` fails on `_translate.py:338`, which is
  T-0046's (PR #94). Not verified: a stale entry on a real runner (local runs only). The commit that
  adds this record changes the ticket only.
