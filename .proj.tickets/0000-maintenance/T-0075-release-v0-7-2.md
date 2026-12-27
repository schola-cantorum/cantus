---
id: T-0075
title: Prepare the v0.7.2 release commit and run the ADR-0013 release gate
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Bumps the version string and refreshes the CHANGELOG, READMEs, llms.txt and documentation for the release, with documentation repairs. The only runtime effect is the version value that /health and the OpenAPI info report; no shape, symbol, flag, route or setting changes. No change to tests, workflows, dependency declarations or guard scripts, so stage 7 does not run on this ticket; gate 1 reviews its diff all the same.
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
5. The READMEs' links to the quickstarts go to the tag, not to `main`, because PyPI shows the README of the release for good.
6. **Two documentation repairs** that T-0074 found: the READMEs install with `uv`, after making and activating an environment; the Google Chat page starts `cantus serve` with `PYTHONPATH=.`, both languages.
7. `docs/api/` regenerated.
8. **Gate reports**: `.proj.specs/_reports/release-v0.7.2-security.md` and `release-v0.7.2.html`.
9. Corrections of statements about safety that gate 1 finds wrong or missing in the CHANGELOG, the guide, the pages, `llms.txt` and `SECURITY.md`, listed in the Comments; the line on K9 in OQ-026.
10. The rule on the `pypi` deployment in ADR-0013 and `workflow.md`.
11. T-0070's record gets the user's answer on the skipped stages.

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
- **也改正的安全說明**：proxy 可能收到 token 的提醒移到指令之前；寫明 0.7.1 的哪些已知問題 0.7.2 還有；CHANGELOG 有三處說得太滿；`SECURITY.md` 原本說發版前會掃描整個 repo 的憑證，實際上沒有這個檢查。逐項列在 Comments。
- **照你的決定**：`cantus serve` 的訊息可能含有 proxy 密碼，這一版只寫進已知問題，不改程式；發版規則寫明只有你能核准上傳 PyPI；webhook 大小（T-0065）這一版仍未修正。
- **不會改的**：程式行為、測試、workflow、相依套件、notebook。Colab 的連結與版本留在 0.7.1。
- **要你決定的**：發版日期、文件簽核，以及合入、打 tag、發佈的核准。

## Comments

- Stages 1 and 4: the task from the coordinating session (2026-12-27); one ticket. No test code changes, so there is no test plan table for the user to approve (`workflow.md`, lightweight path).
- **What changed in `[0.7.2]`** against the `[Unreleased]` text of `b0365d1`.
  - New: the heading; in the summary the words "含破壞性變更的 patch release" and half a sentence on the Discord bot; an entry on the quickstarts, the READMEs and the Google Chat page; the section "Known behaviour" (OQ-015, OQ-019);
    a line that the Discord reconnect problem listed for 0.7.1 is repaired; the known issues of 0.7.1 outside the TUI that remain (h11, the webhook size, the dependencies).
  - Corrected, because it was untrue or incomplete: the summary said that the dashboard never hangs (there are exceptions, and they are named); `Enter` asks again also after "too large" (#128); the token "is no longer printed" after a crash, although an item below said when it still can be (#120);
    a broken TLS connection can still crash the TUI behind a SOCKS proxy (#110).
  - Added to an entry: 0.7.1 gets no more fixes (Colab, #124); the Discord repairs were tested with a simulated gateway, and a bot can still go offline without a message (#117); keys on Python 3.10.0 to 3.10.6; a new token when the server is started again; authentication behind a tunnel or reverse proxy.
- **Corrections from gate 1 in the pages** (not planned at the start): `NO_PROXY` before the first command that sends a token (three copies of the desktop quickstart, both READMEs, `llms.txt`); on the TUI page the limit on Python 3.10, odd run ids in a command, proxies that decrypt, closing the tunnel, authentication behind a proxy;
  the same known issues in the guide and on the serve page; "upgrade to 0.7.2" on the Discord page; the log line on the Google Chat page that cantus never prints; `SECURITY.md`, which promised a scan before each release that no workflow does, and did not name the exception for Colab.
- **Decisions of the user** (2026-12-27, relayed by the coordinating session; each was put with a recommendation, which the user took):
  - messages of `cantus serve` that can hold a proxy's password: no change of behaviour in 0.7.2; one sentence in the known issues and on the serve page, and a ticket after the release;
  - a sentence in ADR-0013 and `workflow.md`: no session approves or bypasses the `pypi` deployment;
  - T-0065 is not in 0.7.2 either; the CHANGELOG says so.
- **More corrections of pages after the first review**: on the TUI page what watching costs, lines that a caller can make up, text copied from the dashboard, `-H @file`, PowerShell's variables, the shell's history, encryption work as a cause of `down`; the bot token on the command line (Discord page); a redirect to `https://` (guide). OQ-028 says where a reader learns of the accepted chains.
- **T-0067 taken in** (2026-12-27, #130, `main` merged into this branch). Conflicts in the CHANGELOG and on both Discord pages; two more differences of `[0.7.2]`: the entry of #130, and the sentence on the simulated gateway, which now stands after the five Discord entries as an entry of its own. One fresh reviewer read `cantus/serve/channels/_realtime.py` and the texts as merged: nothing that holds the release;
  taken in from it: the entry of #130 says that the bot misses events as long as the line comes back, and the Discord page that this can also be the cause of the line about a missing session.
- **The date** (2026-12-27): the user chose it the same day, relayed by the coordinating session.
- **Final checks on the merged state** (macOS, Python 3.13): 5195 passed, 5 skipped, none failed; ruff, mypy, `check_no_dev_paths.sh`, `verify-project.py`, `docs:build`; `docs/api/` without a difference; `twine check --strict`; the wheel reports 0.7.2 in all four places; the desktop quickstart typed again with it. CI on the pull request's head has to be green before the merge.
- **Versions and links that are true only after the publish**: the Status line of `AGENTS.md`, `SECURITY.md`, the links to `blob/v0.7.2`, the install lines with 0.7.2. As for 0.7.1, the time between merge and publish is kept short; if the release stops after the merge, the user is told at once.
- **Left on `main` on purpose**: the link to "Common errors, section 8", as T-0064 did. The note in T-0070 is on this branch, not on a ticket of its own, because the coordinating session gave it to this ticket.
- **Dependencies, read anew on 2026-12-27**: every extra by itself and the combinations of `langchain` with `google`, `providers` and `all`, on Python 3.10, 3.12 and 3.13, for Linux x86-64 (`manylinux_2_28`), macOS 15 on arm64 and Windows, resolved with `uv` against PyPI and looked up in OSV. The packages with an advisory, their versions and extras are those that the 0.7.1 section names;
  on macOS 13 the installer takes an older `torch` (2.11.0) and `setuptools` (81.0.0), which have advisories as well; from macOS 14 on it does not. Nothing was found for `serve`, `tui`, `mcp`, `dspy` and `providers`. On PyPI: h11 0.16.0 (the upstream pull request 233 is open), orjson 3.13.0, pillow 13.0.0, filelock 4.7.0, langchain-core 1.9.7. Read a second time the same day, with the same advisories. FastAPI 0.169.0 came out in between (12:55 UTC): `tests/serve`, `tests/cli` and `tests/legacy` pass with it on Python 3.13, and a server with bearer auth has the same routes.
- **OQ-026 and OQ-028 read again** (2026-12-27): no condition holds by the recorded readings. OQ-026 has a line on K9.
- **Stage 6** (2026-12-27): `reports/T-0075/stage6.md`.
- **Stage 8** (2026-12-27, macOS arm64, Python 3.13.14, the wheel built from `26f3588`, clean zsh with an empty home folder, `UV_FIND_LINKS`): both READMEs' install blocks, status 0, 0.7.2 as distribution and module; the Google Chat page's start command serves `/health` with 0.7.2, with a made-up service account and no Google service;
  the agent quickstart prints exactly the page's output; the model API quickstart installs every extra, prints `42` and stops at each missing key or local server; the desktop quickstart up to `cantus serve` (401 without the token, 200 with it, 17 + 25 gives 42) and `cantus tui`, which shows the run and its steps and ends with status 0.
  The built site (2026-12-27): the 12 changed pages in each language in a browser at 1360 and 375 pixels, no horizontal overflow, 576 links and anchors within the site all resolve (a page that does not exist answers 404); after the last corrections the four pages they touch were measured again.
  Not run: a real key, a tunnel, Ollama, the MLX model, Windows, Linux by hand.
- **The two faults, typed before the repair** (2026-12-27, macOS, a clean zsh with an empty home folder): `pip install cantus-agent==0.7.1` ends with `command not found: pip`, status 127, also inside an environment that `uv venv` made. On the Google Chat page `cantus serve` stops with
  `No module named 'mytools'`, status 1.
- **Final head before the merge** (2026-12-27): `5cdec64`, 19 of 19 checks green, the audit of the same day included (run 52124650456); `main` at `ee5f4af`; the CHANGELOG's date was that day's.
- **Approvals**, all on 2026-12-27, given in the coordinating session and relayed by it (times in Taiwan):
  - T-0067, #130: 「要核准以 squash 合入 PR 130（`4568971`）嗎？」; the user: 「核准合入」. Squash `ee5f4af`.
  - This ticket's merge, #129: asked for `5cdec64`, with the offer to approve the merge alone; the user: 「先核准合入」.
  - PyPI's trusted publisher names the environment `pypi`; the user looked: 「是 pypi」.
  - Gate 3, tag and release: 「要簽核並核准在 `fa27913` 上打 tag `v0.7.2`、發佈 GitHub release 嗎？」; the user: 「簽核並核准發佈」. Listed above the question: the zh-TW pages read and the site opens; what was not tested (real API keys, a tunnel, Discord, Ollama, and Windows, Linux and Colab by hand); the 13 rows of low findings go to tickets after the release; NotebookLM later.
    As for 0.7.1, the boxes of the checklist file stay empty and the record is here.
- **Merge**: #129, squash, `fa27913`, 23:08. Its tree equals that of `5cdec64`. The four push workflows on `main` passed, `cross-platform-install` among them (run 52127772276).
- **Release**: annotated tag `v0.7.2` on `fa27913` and the GitHub release "cantus v0.7.2", 23:21, with the notes made from the `[0.7.2]` section by `/tw-emoji-release-note`. `release.yml` run 52129372292 waited for the `pypi` environment until the user approved the deployment in GitHub themself (「按了」); the job ran from 15:37:00 to 15:37:27 UTC. No session approved it.
- **PyPI**, 23:37: https://pypi.org/project/cantus-agent/0.7.2/ lists `cantus_agent-0.7.2-py3-none-any.whl` (sha256 `42f94c3c…`) and `cantus_agent-0.7.2.tar.gz` (`ff5fdda7…`).
- **After the publish**, on macOS: `smoke_install.sh 0.7.2` from PyPI passes every step on Python 3.13. Without a version it took this machine's newest Python, 3.15, and stopped at `cantus-agent[runtime]`: `outlines-core` has no wheel for 3.15 and does not build. The steps before it passed there. 0.7.1 fails the same way on 3.15, so it is not new; it goes to T-0072.
- **Open after the release**: NotebookLM is not updated yet (`docs/api/quickstart.md`, `overview.md`, `cookbook/patterns.md` changed).

**The 13 rows of gate 1's second table**, in their order:

| Row | Goes to |
|---|---|
| private names of httpcore and anyio | T-0077; the run that notices a change: T-0072 |
| no scheduled tests, lower bounds, memory tests | T-0072; the lower bounds: T-0034 |
| `h11` bound of `serve` | T-0072 |
| a channel object listed twice | T-0078 |
| the points of T-0067's stage 7 | T-0078 |
| the queue has no limit and shows no length | the limit: OQ-011; the length: T-0078 |
| small points of the channels | T-0078 |
| Health and Inspector texts | T-0077 |
| small points of the Python API | T-0077 |
| a stalled server and the bot, the order of a restart, the moving cursor | the Discord page: T-0078; the cursor asks again as T-0070 describes, no ticket |
| the worker in another process | OQ-011 |
| the notebook offers `main` | T-0079 |
| process rules | T-0079 |

The known issue on proxy passwords is T-0076. The webhook size stays T-0065.

## Coverage report

No test code changed, so there are no R or G rows; the criteria are met by existing checks, one-off checks and review.

| AC | Evidence | Result |
|---|---|---|
| 1 | the search repeated on the branch; what still names 0.7.1 is below | met |
| 2 | the wheel of `5cdec64`, asserted in a clean environment | met |
| 3 | "What changed in `[0.7.2]`" and "T-0067 taken in" above; no undefined `[#NN]` | met |
| 4 | no notebook in the diff | met |
| 5 | 5195 passed, 5 skipped, on `5cdec64`; CI on it: runs 52124650399, 52124650473, 52124650444, 52124650553 | met |
| 6 | stage 8 above | met; not run: what the user was told of |
| 7 | gate 1 and 2: the two reports; gate 3: the user's answer; gate 4: run 52124650473 on `5cdec64`, 52127772276 on `main` | met |
| 8 | the merge and the tag came after the user's approvals; gate 3 was signed between them, before the tag, in the order the user chose | met |
| 9 | `stage6.md` | met |
| 10 | `twine check --strict` on the sdist and wheel of `5cdec64` | met |
| 11 | "Final head before the merge" above; packages read a third time on that day | met |

What still names 0.7.1 outside records and history, with the reason: everything on Colab (T-0073); sentences on what 0.7.1 does or does not do (TUI page, Discord page, common errors); the lowest version on the LINE, Telegram and Google Chat pages; tests about the 0.7.1 guide and section.
