---
id: T-0075
title: Prepare the v0.7.2 release commit and run the ADR-0013 release gate
epic: 0000-maintenance
status: in-progress
blocked_by: []
lightweight_reason: Bumps the version string and refreshes the CHANGELOG, READMEs, llms.txt and documentation for the release, with two documentation repairs. The only runtime effect is the version value that /health and the OpenAPI info report; no shape, symbol, flag, route or setting changes. No change to tests, workflows, dependency declarations or guard scripts, so stage 7 does not run on this ticket; gate 1 reviews its diff all the same.
---

## Context

Everything of epic 0005 is on `main` at `b0365d1`. The user decided the version 0.7.2 on 2026-12-26 and began this ticket on 2026-12-27: 「開始發版準備」 (relayed by the coordinating session). ADR-0013
asks for four gates before a version is published. The precedent is T-0064 (0.7.1); its terms "release commit" and "reviewed commit" hold here too, and so does "publishing the GitHub release is the PyPI publish":
only the user approves the deployment.

The answer of 2026-12-27 covers preparing the release. It is no approval of a merge, a tag or a publish; the date is open.

## Deliverable

1. **Version** 0.7.2 in `pyproject.toml` and `cantus/__init__.py`.
2. **CHANGELOG** through `/tw-emoji-release-note`: `[Unreleased]` becomes `[0.7.2]` with the date, under a new empty `[Unreleased]`. The date is set last.
3. **Published anchors** to 0.7.2: both READMEs, `llms.txt`, the health examples of both serve pages, `SECURITY.md`, the Status line of `AGENTS.md`. The Colab links, `cantus_version` and the Colab notes stay on 0.7.1 (T-0073).
4. The Discord page asks for 0.7.2 or later, both languages: it describes what 0.7.1 does not do. The LINE, Telegram and Google Chat pages keep "0.7.1 or later", which is still true.
5. The READMEs' links to the two quickstarts go to the tag, not to `main`, because PyPI shows the README of the release for good.
6. **Two documentation repairs** that T-0074 found: the READMEs install with `uv`, after making and activating an environment; the Google Chat page starts `cantus serve` with `PYTHONPATH=.`, both languages.
7. `docs/api/` regenerated.
8. **Gate reports**: `.proj.specs/_reports/release-v0.7.2-security.md` and `release-v0.7.2.html`.
9. T-0070's record gets the user's answer on the skipped stages.

Out of scope: the tag, the GitHub release and the publish, which need the user's approval one by one; any change of behaviour; T-0065; the accepted risks of OQ-026 and OQ-028 beyond reading them again.

## Acceptance criteria

1. The search of T-0064, repeated on the branch, finds no anchor that offers 0.7.1 as the current version outside Colab; what remains is listed with its reason.
2. A wheel built from the committed tree reports 0.7.2 as distribution, as `cantus.__version__`, in `/health` and in the OpenAPI info, asserted in a clean environment.
3. Each difference of `[0.7.2]` from the `[Unreleased]` text of `b0365d1` is listed in the Comments. Every `[#NN]` in it resolves.
4. No notebook changes.
5. The commands of "Build and test commands" in `AGENTS.md` pass on the pull request's head, and `docs/api/` regenerates without a difference.
6. Stage 8: the READMEs' install blocks and the Google Chat page's start command, typed before and after; every quickstart typed on macOS with the wheel to be released; the built site in both languages at two widths.
7. The four gates of ADR-0013. Gate 1 covers `v0.7.1` to the release commit.
8. Nothing merges before the gates hold, unless the user decides another order.
9. Stage 6 (`/code-review`, two axes) runs on this ticket's diff, with its dispositions in `reports/T-0075/stage6.md`.
10. `twine check --strict` passes on the sdist and wheel of the reviewed commit.
11. Shortly before the merge: `main` has not moved, the packages named in the known issues are read again on PyPI and OSV, the CHANGELOG's date is that day's, and the audit is green.

## 給使用者（zh-TW）

這張票做出 0.7.2 的發版 commit，跑完 ADR-0013 的四項 gate，停在等你核准合入與打 tag 的地方。

- **會改的**：版本號；CHANGELOG 的 `[Unreleased]` 改成 `[0.7.2]`，並補上 0.7.1 就有、這一版還在的已知問題；README、`llms.txt`、serve 頁範例、`SECURITY.md` 與 `AGENTS.md` 的版本字樣；Discord 頁的最低版本改成 0.7.2。
- **順便修好兩個文件問題**：README 的安裝指令在沒有 `pip` 的 Mac 上會失敗，改成先建立環境再用 `uv` 安裝；Google Chat 頁的啟動指令會找不到 `mytools`，補上 `PYTHONPATH=.`。
- **不會改的**：程式行為、測試、workflow、相依套件、notebook。Colab 的連結與版本留在 0.7.1。
- **要你決定的**：發版日期、文件簽核，以及合入、打 tag、發佈的核准。

## Comments

- Stages 1 and 4: the task from the coordinating session (2026-12-27); one ticket. No test code changes, so there is no test plan table for the user to approve (`workflow.md`, lightweight path).
- **What changed in `[0.7.2]`** against the `[Unreleased]` text of `b0365d1`: the heading; in the summary, half a sentence on the Discord bot; an entry on the quickstarts, the READMEs and the Google Chat page (#127 and this ticket); a section "Known behaviour" (OQ-015, OQ-019);
  the known issues of 0.7.1 outside the TUI that are still there (h11, the webhook size, the dependencies), which the text did not name. No reviewed entry was changed.
- **The two faults, typed before the repair** (2026-12-27, macOS, a clean zsh with an empty home folder): `pip install cantus-agent==0.7.1` ends with `command not found: pip`, status 127, also inside an environment that `uv venv` made. On the Google Chat page `cantus serve` stops with
  `No module named 'mytools'`, status 1.
