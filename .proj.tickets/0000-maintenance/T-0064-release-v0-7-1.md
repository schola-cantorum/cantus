---
id: T-0064
title: Prepare the v0.7.1 release commit and run the ADR-0013 release gate
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Bumps the version string and refreshes the CHANGELOG, README, llms.txt, notebook text and documentation for the release. The only runtime effect is the version value that /health and the OpenAPI info report; no shape, symbol, flag, route or setting changes. One docstring under cantus/ (load_chat_model) is corrected, which the user agreed to on 2026-12-23. No change to tests, workflows, dependency declarations or guard scripts, so stage 7 does not run on this ticket; gate 1 reviews its diff all the same.
---

## Context

Everything planned for 0.7.1 is on `main` at `fae26b7`. The user said 「開始發版 gate」 on 2026-12-23 (relayed by the coordinating session), and decided earlier that
0.7.1 is a PATCH release that contains breaking changes. ADR-0013 asks for four gates before a version is published. The precedent is T-0030 (0.7.0).
Epic 0005's pull requests (#100, #102, #110) are not part of 0.7.1 and merge after the tag.

Read on `fae26b7` (2026-12-23):

- The version is in two places, `pyproject.toml:7` and `cantus/__init__.py:19`. `/health` and the OpenAPI info read the second. There is no third:
  `uv.lock` is not tracked, and `package.json` is `0.0.0`.
- The guide `MIGRATION_v0.7.0_to_v0.7.1.md` has no "unreleased" status to change. Two of its links (`:42`, `:897`) go to `blob/main`, which will describe later versions soon.
- `tests/docs/test_release_records.py` and `test_migration_guide.py` already accept `[0.7.1]` and version 0.7.1, so no test changes.
- h11: 0.16.0 is the newest release on PyPI (2026-12-23 08:33 UTC), no advisory listed; the upstream pull request 233 is open. So the known issue stays as it is. To be read again just before the tag.
- PyPI also has pillow 13.0.0 and orjson 3.13.0 as newest, the two versions that `supply-chain.yml` acknowledges.
- OQ-026: `conditions.py` and `s3.py` print the same as their committed outputs, and the four statements that they cannot check (K1's remainder, K17, K22, K23)
  are on the serve page in both locales. No condition holds; to be repeated on the release commit.

What was searched: `git grep` for `0.7.0`, `0.7.x`, `0.7` with a comparison, `unreleased` and its Chinese forms, and `blob/main`, `tree/main`, `@main`, over every tracked file except the
CHANGELOG's history, `.proj.*`, ADRs, the LLM wiki, older migration guides and the interactive manual (a snapshot of the v0.5.0 architecture, gate 3's second item).

## Terms

- **Release commit**: the squash merge of this ticket. Until it exists the gates are judged on the **reviewed commit**, the last commit of this branch that changes a file outside `.proj.*`.
  Later commits only add records, and gate 1's report says so. What can be known only after the merge (gate 4's run on `main`, the tag, the publish) goes into a close-out pull request, as #80 did for 0.7.0.
- **Publishing the GitHub release is the PyPI publish**: `release.yml` starts on `release: published`, and the upload then waits for the user's click: since 2026-12-23 the `pypi` environment requires a review by the user's account (「設定好了」; read back through the API: `required_reviewers`, one reviewer, `prevent_self_review` false, no branch policy, admins can bypass). The session's `gh` runs under that account too, so the click separates the steps but does not enforce it: **the session never approves the deployment.**

## Decisions (user, 2026-12-23)

The coordinating session put this ticket's eleven questions and one of its own to the user, with recommendations and corrections, and asked 「12 題（含以上三點，以及讓我啟動 OrbStack 並下載 `python:3.12-slim`）都照建議嗎？」.
The user: 「全都照建議」. As that session relayed it, this means:

1. **Order.** The evidence of all four gates is shown first. When the user approves the merge they are asked at the same time to agree to tag and publish if every condition holds; if one fails, the session stops and asks.
   (This session's addition, not part of the answer:) if that happens after the merge, `main` names a version that does not exist: the session says so at once and proposes either a fix or a revert the same day.
   This is agreement to the order only: 「合入、打 tag、發佈到時候會另外請你核准，這次的回答不包含這三件」.
2. The two smoke notebooks are not run; the evidence report says so.
3. K7 is a known issue of its own.
4. The missing size limit of the LINE and Discord webhooks is a known issue; the fix is T-0065, later.
5. The orjson entry is corrected; langchain-core, langsmith and one general Python 3.10 entry are added. Raising the caps, dropping 3.10 or auditing it is not decided.
6. OQ-015 and OQ-019 are listed as unchanged, and the common-errors page names 0.7.1.
7. The text corrections of gate 1, both locales, with both READMEs, the CHANGELOG's entry on install hints and the docstring of `load_chat_model`.
8. The readings of K9 and K10, recorded in OQ-026.
9. The scope, with the version value in `/health`, the Status line of `AGENTS.md`, the guide's links to the tag and the docstring.
10. Gate 3: the knowledge graph is an exception; the user signs the other five items once the evidence is ready.
11. The user adds a reviewer to the `pypi` environment. Done and read back on 2026-12-23 (Terms).

Four more answers the same day. The coordinating session showed a table with recommendations and asked 「a 到 d 都照建議嗎？」; the user: 「都照建議」.

- a: the install pages and both READMEs also recommend Python 3.11 or newer; 3.10 stays supported.
- b: `SECURITY.md` says that only the newest release is supported (now 0.7.1), because 0.7.0 receives no more fixes.
- c: the sentence in the 0.4.4 guide is no reason to look at K9 again; recorded in OQ-026, the guide unchanged.
- d: gate 1's confirmed findings without a ticket are not handled in this release and are ticketed after the publish.

Later the same day the Discord reconnect loop was put to the user as a known issue: 「Discord 的問題要列進 CHANGELOG，再推最後一次嗎？」; the answer: 「列入並再推一次」. The explanation given with the question said that a clean close resets the count; a run showed that it does not, and the coordinating session corrects that with the user.

This is neither gate 3's sign-off nor an approval of the merge, the tag or the publish.

## Deliverable

1. **Version** 0.7.1 in the two places above.
2. **CHANGELOG** through `/tw-emoji-release-note`: `[Unreleased]` becomes `[0.7.1]` with the date, under a new empty `[Unreleased]`. The reviewed entries stay as they are;
   one known-issue entry for K7 is added, and what the user decides on disclosures. The version stays 0.7.1 against the skill's MAJOR rule. If the tag is cut on a later day, the date changes first, on this branch.
3. **Published anchors** to v0.7.1: both READMEs (`:8`, `:33`, `:34`, `:42`, `:45`, `:53`, `:59`, `:78`), `llms.txt:7-9`, `notebooks/README.md` (`:3`, `:9`, `:10`, `:34`, `:35`, `:37`),
   `notebooks/admin_setup.ipynb:17`, `notebooks/task_template.ipynb` (`:55`, `:66`), the health examples of both serve pages (`:59`, `:379`), `AGENTS.md:64` (a fact, as in T-0030).
4. **Version floor of the channel pages** (D-8 of epic 0002's close-out): `line.md:8`, `telegram.md:8`, `discord.md:9`, `google-chat.md:11` and their mirrors say 0.7.1.
5. **The 0.7.1 guide**: the two `blob/main` links point at `blob/v0.7.1`.
6. `docs/api/` regenerated, and the text of decisions 3 to 7.
7. **h11 and memory** (added by the user's decision below): a sub-item of its own in the CHANGELOG's h11 known issue, that entry's sentence on the proposed upstream fix limited to the
   stall, and the paragraph under the serve page's production warning, both locales.
8. **Records**: OQ-026 with the user's readings of K9 and K10, what this ticket makes out of date in OQ-026 and OQ-027, and the ticket file of T-0065.
9. **Gate reports** on this branch: `.proj.specs/_reports/release-v0.7.1-security.md` and `release-v0.7.1.html`.

Left alone, with the reason: `cantus/_deprecation.py`, `cantus/core/agent.py`, `cantus/serve/_aliases.py`, the Tool page and
`task_template.ipynb:69` name 0.7.0 as the release where something began, or link the guide in that tag; the examples in `scripts/smoke_install.sh` are examples; the `blob/main` links to
"Common errors, section 8" and `config.ts` follow the current state on purpose; the epic 0001 guide links are about 0.6 to 0.7.

Out of scope: the tag, the GitHub release and the publish, which need the user's approval one by one; anything of epic 0005; any change of behaviour.

## Acceptance criteria

1. The search above, repeated on the branch, with `0\.[0-6]\.[0-9]` added, finds no anchor that offers 0.7.0 or older as the current version, and the channel pages and the guide hold deliverables 4 and 5; what remains is listed with its reason.
2. A wheel built from the committed tree reports 0.7.1 as distribution, as `cantus.__version__`, in `/health` and in the OpenAPI info, asserted in a clean environment.
3. The text of `[0.7.1]` equals the `[Unreleased]` text of `fae26b7` except for the heading, the h11 sentences of deliverable 7, what the user decides, and corrections from gate 1 and stage 6; each difference is listed in the Comments. Every `[#NN]` in it resolves.
4. The two notebooks are valid (nbformat), and only version text changed in them.
5. The commands of "Build and test commands" in `AGENTS.md` pass on the pull request's head, and `docs/api/` regenerates without a difference.
6. Stage 8: the commands of `docs/site/quickstart-desktop.md` run in zsh as written, with the built wheel in place of the PyPI package, except the steps that need a provider key or a public tunnel, which are named; the built site shows the changed pages in both locales.
7. Gate 1: the review covers `v0.7.0` to the release commit; findings are triaged and resolved. Gate 2: the evidence report also holds the OQ-026 evaluation on the release commit, the h11 check with its
   date, the audit's result and what was not run. Gate 3: the user's sign-off. Gate 4: the three-OS smoke is green and shows 0.7.1.
8. Nothing merges before the gates hold, unless the user decides another order.
9. Stage 6 (`/code-review`, two axes) runs on this ticket's diff, with its dispositions in `reports/T-0064/stage6.md`.
10. `twine check --strict` passes on the sdist and wheel built from the reviewed commit, before anything is public.
11. Shortly before the merge: `main` has not moved, h11, orjson and pillow on PyPI are read again, the CHANGELOG's date is that day's, and the audit is green.

## 給使用者（zh-TW）

這張票做出 0.7.1 的發版 commit，並跑完 ADR-0013 的四項 gate，停在等你核准合入與打 tag 的地方。

- **會改的**：版本號；CHANGELOG 的 `[Unreleased]` 改成 `[0.7.1]`，補上你同意的已知問題（TUI 會顯示 server 送回的憑證、`h11` 的記憶體用量、LINE／Discord webhook 沒有大小上限、`langchain-core` 與 `langsmith`、Python 3.10）與「已知行為」一節，並改正幾處寫錯的敘述；README、`llms.txt`、notebook、serve 頁範例與 `AGENTS.md` 的版本字樣；四個 channel 頁的最低版本改成 0.7.1（LINE、Telegram、Discord 寫的行為 0.7.0 沒有；Google Chat 是為了一致）。
- **也會改的**：網站上的安全提醒與錯誤敘述（中英文）、`load_chat_model` 的 docstring；OQ-026 記下你確認的 K9、K10 讀法；新開 T-0065 處理 webhook 的大小上限。
- **不會改的**：程式行為、測試、workflow、相依套件。`/health` 回報的版本值會變成 0.7.1。
- **還要你決定的**：gate 3 的五項簽核；合入、打 tag、發佈的核准。`pypi` environment 的 reviewer 你已經加好了，發佈時要由你按下核准。
- **你後來回答的（2026-12-23）**：安裝頁與 README 也建議 Python 3.11 以上；`SECURITY.md` 改成只支援最新版；0.4.4 指南那句不算 K9 的重開條件；gate 1 裡屬實但沒有票的項目，發佈後再整理開票。

## Comments

- No test code changes are planned, so there is no test plan table for the user to approve (`workflow.md`, lightweight path).
- h11 and memory (2026-12-23). Requests with very long headers, without a credential, made `cantus serve` hold a lot of memory on macOS; authentication does not stop it. Found and measured by the coordinating session,
  repeated by this one. That session asked 「要採選項 1（列出影響、不寫請求形狀），並同意私下回報 h11 維護者嗎？」; the user: 「列入並私下回報」. After reading the draft of the report the user said 「先不送」. The session then
  asked 「CHANGELOG 的那條已知問題要照原決定列入，還是等回報送出後再列？」; the user: 「照原決定列入」. **So: not reported upstream as of 2026-12-23; the user decided to list it anyway and to hold the report.**
  This ticket, the CHANGELOG, the pull request, the commit messages and both gate reports do not give the request shape.
- Who retests: the session that prepares a release looks at PyPI by hand. When h11 releases a version above 0.16.0, **both** effects, the stall (T-0062) and the memory, are measured
  again, and the CHANGELOG entry and the serve page's paragraph are corrected.
- Stage-4 gate (2026-12-23): `harness-challenger` (22 objections, verdict "conditional"). Accepted into this text: the release commit is defined; publishing the GitHub release is the publish;
  stage 6, `twine check` and the checks before the merge are criteria; "resolved"; which quickstart; corrections from the gates may change the CHANGELOG; the reason for the Google Chat page. The errors page
  is not left alone any more: it says that 0.7.0 ships with OQ-015 and is silent on 0.7.1. The rest goes to the user with the decisions.
- h11 memory on the source of v0.7.0 was run again by this session (uvicorn 0.58.0), with the same result. On Linux the coordinating session measured one Debian container (uvicorn 0.56.0 with h11, not
  `cantus serve` itself): the smaller of the two sets of requests did not raise the memory noticeably; the larger was not tried. It also measured the stall there with h11 alone: the same order of magnitude as on macOS. No text says that Linux is safe.
- Independent check of the decision list (2026-12-23, three agents of the coordinating session): nothing refuted, corrections to questions 1, 3, 4, 5, 7, 8 and 10. They go to the user with the questions.
  To do whatever the answers are: before the publish the user has seen the final release notes; tag, `pyproject.toml` and `__version__` agree; the tag is on this pull request's merge commit with nothing merged
  after it; the three-OS smoke is green on that commit; the audit has run; h11, orjson, pillow, filelock and langchain-core are read again; an approval that is not used the same day lapses.
- Stage 5 (2026-12-23). No test code changes, so no table needed approval. What changed in `[0.7.1]` against the `[Unreleased]` text of `fae26b7`: the heading; the entry on the three settings (wrong for the opt-out);
  the entry on install hints; the new section "Known behaviour"; in the known issues K7, h11 and memory, the sentence on the upstream fix, the webhook size, orjson, langchain-core with langsmith, and Python 3.10. The text
  went through the sanitizer of `/tw-emoji-release-note`, which changed nothing.
- Stage 6 (2026-12-23): `/code-review`, two axes, then delta reviews of every later change: `.proj.specs/0000-maintenance/reports/T-0064/stage6.md`. No high finding; nothing above low is open.
- Gate 1 (2026-12-23): `.proj.specs/_reports/release-v0.7.1-security.md`. Gate 2: `.proj.specs/_reports/release-v0.7.1.html`, with the OQ-026 evaluation, the h11 check, the audit's result and what was not run.
- Stage 8 (2026-12-23, `28b9143`, macOS, Python 3.13): the wheel built from the committed tree, in a clean environment; the commands of `docs/site/quickstart-desktop.md` in zsh; the instructions of `llms.txt` and the
  README with bearer; the built site in Chromium, the changed text on 20 pages in both locales. `cantus --version`, which the brief asked for, does not exist (exit 2, the CLI has `serve` and `tui` only), so the version is
  asserted through the metadata, `/health`, the OpenAPI info and the TUI.
- Gate 4 (2026-12-23): pull request #115 at `403e11d`, `cross-platform-install` run 51295740039: passed on Ubuntu, macOS and Windows, each log shows `0.7.1 (distribution), 0.7.1 (module)`.
- Gate 3: open. The evidence per item is in gate 2's report. The docs site, `cantus.rtfm.diy`, is up: the coordinating session reached `/`, `/zh-tw/` and `/interactive/` (200) through a public resolver on 2026-12-23; only this network's DNS fails. It shows the text of `main`, so between the merge and the publish its channel pages ask for a version that does not exist yet (that it follows `main` by itself is inferred). To the coordinating session's line 「到 Cloudflare 看這個網站最近一次部署是否成功。」 the user answered 「有，production 有成功」: evidence for item 1. The box itself and items 3 to 6 are still the user's to sign.
- Follow-ups without a ticket, to be opened after the publish (answer d; the full table is in gate 1's report): the missing hint of five providers with `factory.py`'s module docstring and `OllamaChatModel(api_key="")` falling back to `OPENAI_API_KEY`; the caps on `langchain-core` and
  `google-genai`; splitting the publish job; the ignore for diskcache in `supply-chain.yml`, which looks stale; and, found only after the user's answer d, the Discord gateway's reconnect loop (run with a fake gateway): a wrong token (close code 4004) or a missing intent (4014) is retried once a minute instead of ending, though Discord's
  documentation says not to reconnect, and Discord resets a bot's token after 1,000 IDENTIFY calls in 24 hours; no counter is ever reset; at the 1,025th disconnect the backoff overflows (`OverflowError`) and the bot's task
  ends. `_realtime.py:85` and `:168` say "consecutive", and `MIGRATION_v0.4.5_to_v0.4.6.md:92` says that a wrong token stops after 10 tries, which is false. The install pages recommend 3.11 without saying how to
  choose it (`uv venv --python 3.12`). The Discord page's line 76 promises a log line that cantus never prints, and four small wording points there are in `stage6.md`.

- Final head before the merge (2026-12-23): `c72d2f1`, 13 of 13 checks green, the audit of the same day included (run 51302224706). Checked right before the merge: `main` still at `fae26b7`; h11 0.16.0, orjson 3.13.0,
  pillow 13.0.0, filelock 4.7.0 and langchain-core 1.9.6 on PyPI, as before; the CHANGELOG's date was that day's.
- Gate 3 (2026-12-23): asked in this session "Have you signed off the five documentation items?" (items 1 and 3 to 6 of `docs/DOCS_RELEASE_SIGNOFF.md`; item 2, the knowledge graph, is the agreed exception), the user answered
  「Signed off」. As for 0.7.0, the boxes of the checklist file stay empty and the record is here.
- Approval of merge, tag and release (2026-12-23): the coordinating session offered 「三項都核准（我建議）：合入 #115 的 `c72d2f1`，main 的檢查全過就打 `v0.7.1` tag 並建立 GitHub release。上傳 PyPI 仍要你自己按。」 and 「只核准合入」, and asked
  「要核准合入 #115（`c72d2f1`），並在所有條件成立時打 `v0.7.1` tag、建立 GitHub release 嗎？」; the user: 「三項都核准」. This session read that answer in the other session's history before it acted.
- Merge: #115, squash, `a9a4173` (10:06 UTC). Its tree equals that of `c72d2f1`; the four push workflows on `main` passed, `cross-platform-install` among them (run 51305252860); the checks script ended with "ALL CONDITIONS HOLD" twice.
- Release: annotated tag `v0.7.1` on `a9a4173`; GitHub release "cantus v0.7.1", with the notes made from the `[0.7.1]` section by `/tw-emoji-release-note`. `release.yml` run 51306164585 waited for the `pypi` environment until a
  deployment approval by the user's account (the run's approval history gives the account, not the time); the job ran from 11:24:18 to 11:24:53 UTC. No session approved it.
- PyPI: https://pypi.org/project/cantus-agent/0.7.1/ lists `cantus_agent-0.7.1-py3-none-any.whl` (sha256 `f5504a32…`) and `cantus_agent-0.7.1.tar.gz` (`835cb123…`). The coordinating session compared both with the tag, installed
  `cantus-agent[serve,tui]==0.7.1` on Python 3.13 and 3.10, and saw the new text on the documentation site.
- After the publish: `UV_NO_CACHE=1 bash scripts/smoke_install.sh 0.7.1` on macOS installed `cantus-agent==0.7.1` from PyPI and passed every PyPI-mode step: version 0.7.1 in both places, `cantus serve --help`, the `[runtime]` extra, bitsandbytes absent on Darwin. The README's Colab link for `task_template.ipynb` opens the notebook at `v0.7.1`; the notebook was not run.

## Coverage report

No test code changed, so there are no R or G rows; the criteria are met by existing checks, one-off checks and review.

| AC | Evidence | Result |
|---|---|---|
| 1 | the search repeated on the release commit; residual list below | met |
| 2 | stage 8 above, asserted | met |
| 3 | diff of the two sections; the differences are listed under stage 5, plus the corrections in `stage6.md`; no undefined `[#NN]` | met |
| 4 | `nbformat` validates both; the diff holds version text only | met |
| 5 | 3451 passed, 3 skipped; ruff, mypy, `check_no_dev_paths.sh`, `verify-project.py`, `docs:build`; `docs/api/` without difference; CI at `403e11d`, runs 51295740045, 51295740044, 51295740255 | met; the corrections after the check of #115 change documentation too, so the local checks ran again on them, and the pull request's head must be green before the merge |
| 6 | stage 8 above | met; the provider call and the public tunnel were not run |
| 7 | gates above | met |
| 8 | the merge came after all four gates and the user's approval | met |
| 9 | `stage6.md` | met |
| 10 | `twine check --strict` on the sdist and wheel of `28b9143`, and again on the last commit that changes a file outside `.proj.*` | met |
| 11 | "Final head before the merge" above | met |

What still names 0.7.0 or an unreleased state, with the reason: the migration lists of both READMEs and `docs/README.md` (history); `cantus/__init__.py:98`, `_deprecation.py`,
`core/agent.py`, `core/registry.py`, `serve/_aliases.py`, the Tool and Skill pages (where the rename began, or the guide in that tag); the common-errors page (measurements on older builds); `task_template.ipynb:69` (a true
compatibility statement); `scripts/smoke_install.sh` (examples, and the first version with `tool`); `supply-chain.yml:70` (pillow's own release). Not covered: Colab, a second LAN machine, Windows by hand, the two smoke notebooks,
Linux and Windows in PyPI mode.
