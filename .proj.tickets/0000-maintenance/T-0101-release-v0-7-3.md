---
id: T-0101
title: Prepare the v0.7.3 release commit and run the ADR-0013 release gate
epic: 0000-maintenance
status: done
blocked_by: [T-0100]
lightweight_reason: Bumps the version string and refreshes the CHANGELOG, READMEs, llms.txt and pages for the release. The only runtime effect is the version value that /health and the OpenAPI info report; no shape, symbol, flag, route or setting changes. No change to workflows, dependency declarations or guard scripts, so stage 7 does not run on this ticket; gate 1 reviews its diff all the same.
---

## Context

0.7.3 is the last version for Python 3.10 and 3.11. It carries epic 0006 and the maintenance tickets since `v0.7.2` (`fa27913`). The precedent is T-0075; its terms "release commit" and "reviewed commit" hold here, and so does "publishing the GitHub release is the PyPI publish". Since T-0093, `release.yml` checks that a run for `pypi` stands on the tag `v0.7.3` of that version.

This ticket is no approval of a merge, a tag or a publish.

## Deliverable

1. **Version** 0.7.3 in `pyproject.toml` and `cantus/__init__.py`, and in the other places of `docs/DOCS_RELEASE_SIGNOFF.md`, "Check the version markers". Colab stays on 0.7.1.
2. **CHANGELOG** through `/tw-emoji-release-note`: `[Unreleased]` becomes `[0.7.3]` with the date, under a new empty `[Unreleased]`. The date is set last. The issues of 0.7.2 that stand (below) are named in it and in the guide.
3. Sentences on the pages that say "0.7.2 still has this" name 0.7.3 where it is still so.
4. The links of both READMEs and of the release notes go to the tag `v0.7.3`.
5. `docs/api/` regenerated.
6. **Gate reports**: `.proj.specs/_reports/release-v0.7.3-security.md` and `release-v0.7.3.html`.

Out of scope: the tag, the GitHub release and the publish; any change of behaviour; T-0065, T-0077, T-0078; the notebooks and Colab links; the interactive manual.

## Acceptance criteria

1. A search on the branch finds no place that offers 0.7.2 as the current version; what remains is listed with its reason.
2. A wheel built from the committed tree reports 0.7.3 as distribution, as `cantus.__version__`, in `/health` and in the OpenAPI info, in clean environments on Python 3.10 and 3.13.
3. Each difference of `[0.7.3]` from the `[Unreleased]` text before this ticket is listed in the Comments. Every `[#NN]` in it resolves.
4. No notebook changes.
5. The commands of "Build and test commands" in `AGENTS.md` pass on the pull request's head, and `docs/api/` regenerates without a difference.
6. Stage 8: the READMEs' install blocks and every quickstart typed on macOS with the wheel to be released; the changed pages of the built site in both languages at two widths.
7. The four gates of ADR-0013. Gate 1 covers `v0.7.2` to the release commit.
8. OQ-026, OQ-027 (23 rows) and OQ-028 are read again, row by row.
9. Stage 6 on this ticket's diff, with dispositions in `reports/T-0101/stage6.md`.
10. `twine check --strict` passes on the sdist and wheel of the reviewed commit.
11. Shortly before the merge: `main` has not moved, the packages named in the known issues are read again on PyPI and OSV, the CHANGELOG's date is that day's, and the audit is green.

## Run list

**The day is 2026-12-30**: the user first chose 2026-12-31, then the same evening. Written on 2026-12-30. `pillow` 13.1.0 is planned upstream for **2027-01-02**; from then on `supply-chain.yml` fails on purpose until its entry is gone (T-0047), which is a ticket of its own with stage 7. "Session" is this ticket's.

| Step | When | Who | State |
|---|---|---|---|
| 1. T-0100 on `main` | 2026-12-30 | user approved; coordinating session merged | done: #158, `8c6d2e6` |
| 2. Dry runs: build, `twine check`, clean installs, dependencies and OSV, docs build | 2026-12-30 | session | done, see Comments |
| 3. Known issues of 0.7.2 gone through | 2026-12-30 | session | done, see below |
| 4. Version change and draft of the release notes on a local branch | 2026-12-30 | session | see Comments |
| 5. PyPI's trusted publisher still names the environment `pypi` | before | **user looks** (PyPI, project settings, Publishing) | done: the user, 2026-12-30, see Comments |
| 6. The zh-TW pages read, the site opened in a browser, the list signed (gate 3) | before; what changes later again on the day | **user signs**; session gathers the evidence | signed, 2026-12-30 |
| 7. The date | 2026-12-30 | user chose | done: 2026-12-30, first 2026-12-31; see Comments |
| 8. `main` is final for 0.7.3 | the day | **user approves** each merge; the coordinating session says when it is final | done: #159, `f86f106` |
| 9. The branch takes `main` in; date; OQ tables read again | the day | session | done: `f86f106`; the tables were read again on 2026-12-30 |
| 10. Gate 1 over `v0.7.2` to the release commit; gate 2 report | begun before, ended on the day | session, fresh reviewers | done, 2026-12-30: both reports in `.proj.specs/_reports/` |
| 11. On the final commit: whole suite on 3.13 in parts, ruff, mypy, guards, docs build, wheel, `twine check`, dependencies and OSV | the day | session | done, see Comments |
| 12. Stage 8, typed with that wheel | the day | session | done, see Comments |
| 13. Push, pull request, CI with the three-OS smoke (gate 4) and the audit of that day | the day | session | done: #160 |
| 14. Merge | the day | **user approves** number and head; coordinating session merges | done, 2026-12-30 |
| 15. CI on `main` green; the tree of `main` is that of the approved head | the day | session | done |
| 16. Tag `v0.7.3` and GitHub release | the day | **user approves** both, with the commit; a session runs the commands | done, 2026-12-30 |
| 17. The deployment to `pypi` | the day | **user clicks** in GitHub. No session approves or bypasses it | done by the user, 2026-12-31 |
| 18. PyPI's two files compared with the tag; `SMOKE_PYTHON=3.13 bash scripts/smoke_install.sh 0.7.3`; the README's install block | after | session | done, 2026-12-31 |
| 19. The corpus in NotebookLM | after the release, as the user decided on 2026-12-30 | **user uploads** `docs/api/` | open since 0.7.2 |
| 20. Close-out pull request with approvals, runs and hashes | after | session; **user approves** the merge | this pull request |

If the day ends before step 14, stop there: the date and steps 11 and 13 are done again on the next day. Between steps 14 and 17 `main` names a version that is not on PyPI: keep that time short.

## The known issues of 0.7.2

Read on `main` at `2946f60`, 2026-12-30.

| Issue in the CHANGELOG or guide of 0.7.2 | In 0.7.3 | Seen |
|---|---|---|
| A proxy can receive the token | **ended** for a server on this computer; for another one only over `http://` with the flag, or through a proxy whose certificate is trusted | T-0086, T-0087; OQ-027, 4 and 22 |
| Another program can receive it (`localhost`, a port that is free again) | narrower for `localhost`; the port stands | OQ-027, 1 to 3, 18 to 21 |
| A name that leads elsewhere | **ended** without the flag | T-0087 |
| A mistyped login sends the token to another computer | **ended** without the flag | T-0087; OQ-027, 9 |
| What a server sends back is shown | the token is masked, with exceptions | T-0088; OQ-027, 5 |
| A SOCKS proxy that breaks off ends the TUI | **stands** for a server on another computer; ended for this one, which is asked directly | run, see Comments. Not in `[Unreleased]` |
| Python 3.10.0 to 3.10.6: keys stop for about 10 s | stands | TUI page. Not in `[Unreleased]` |
| Discord: offline without a message; an event over 16 MiB | stands (T-0078, pending) | `_realtime.py`. Not in `[Unreleased]` |
| Very large steps slow the server down | stands | TUI page. Not in `[Unreleased]` |
| `h11` 0.16.0: a stall, and memory | stands | the newest `h11` on PyPI, see Comments. Not in `[Unreleased]` |
| LINE and Discord: no limit for a webhook | stands (T-0065, pending) | `cantus/serve/channels/`. Not in `[Unreleased]` |
| A proxy's password in messages of `cantus serve` | **ended** | T-0076 |
| `orjson`, `pillow`, `langchain-core`, `langsmith`, and older packages on Python 3.10 | see Comments, "Dependencies" | resolved and looked up. Not in `[Unreleased]` |
| Colab: no output with the default prompt (OQ-015) | stands; not run on Colab | Not in `[Unreleased]` |
| Tools over HTTP skip `validate_args` and the hooks (OQ-019) | stands | Not in `[Unreleased]` |

"Ended" is about the token: a login in `--url` without a token is still sent over `http://` (OQ-027, 9). The rows marked "Not in `[Unreleased]`" are added to `[0.7.3]`, as T-0075 did for 0.7.2.

## 給使用者（zh-TW）

這張票準備 0.7.3：改版本號、整理 CHANGELOG、跑完發版前的檢查，然後停下來等你核准。0.7.3 是支援 Python 3.10 和 3.11 的最後一版。

要你做的事：

1. **日期**：原本選 2026-12-31，你在 2026-12-30 晚上改成當晚就發。如果沒有完成，請在 2027-01-02 之前：那天 `pillow` 預計出新版，相依套件的檢查會因此變紅，要先另外處理。
2. **到 PyPI 看一眼**：專案設定的 Publishing 裡，environment 仍然是 `pypi`。
3. **簽核文件清單**：讀過有改的中文頁面，打開網站看過。
4. **核准合入**，再**核准打 tag 和發佈**。每次都會列出是哪一個 commit。
5. **自己在 GitHub 按下 `pypi` 的核准**。沒有任何 session 會代按。
6. 發佈之後：更新 NotebookLM，並核准收尾的 PR。

不會改的：程式行為、notebook、Colab（留在 0.7.1）。

## Comments

- Stages 1 and 4: the task from the coordinating session (2026-12-30); one ticket. No test code changes, so there is no test plan.
- The branch takes `main` in at step 9; steps 10 to 13 run on that state.
- **What `[0.7.3]` has beyond `[Unreleased]`** as of T-0100: the heading; the issues of 0.7.2 that stand (`h11`, the webhook size, the dependencies, SOCKS, Python 3.10.0 to 3.10.6, very large steps, the Discord bot, OQ-015, OQ-019); an entry on the channel pages (#135), which had none.
- **Dry runs, 2026-12-30**, on the tree of `3b18be7` (T-0100, now `main`) with the version set to 0.7.3 (macOS arm64). They show surprises early and are all repeated at step 11:
  - build, and `twine check --strict` on the sdist and wheel: passed;
  - the wheel with `serve,tui,providers` in new environments on Python 3.10.19 and 3.13.14: 0.7.3 as distribution, module, in `/health` and in the OpenAPI info; `cantus tui --help` prints its options. FastAPI 0.162.5 and 0.170.4;
  - `npm run docs:build`: passed.
- **Dependencies, 2026-12-30**: every extra by itself and the combinations of `langchain` with `google`, `providers` and `all`, on Python 3.10, 3.12 and 3.13, for Linux x86-64, macOS 15 on arm64 and Windows, resolved with `uv` against PyPI without its cache and looked up in OSV: 345 packages in their versions, seven of them (six packages) with advisories, the same as on 2026-12-27.
  `orjson` 3.13.0, `pillow` 13.0.0 (12.3.0 on 3.10), `langchain-core` 0.3.86, `langsmith` 0.8.5, and on 3.10 `filelock` 4.1.0 and `transformers` 5.20.2. Nothing for `serve`, `tui`, `mcp`, `dspy` and `providers`. New since then: FastAPI 0.170.4, anyio 4.17.0, langchain-core 1.9.8, langsmith 0.18.4 (the last two are not what cantus's bounds allow). `h11` is still 0.16.0.
- **SOCKS, run on 2026-12-30** with the 0.7.3 wheel, Python 3.13.14 and `socksio`: a proxy on loopback that breaks off after its greeting, and an address of another computer without a token: the app ends with status 1 and a report.
  - the whole suite on an earlier state of T-0100's branch, in four parts (macOS, Python 3.13): 6760 passed, 22 skipped. It ran before T-0100's last review fixes, which changed texts, records and `tests/docs`; `tests/docs` ran again.
- **From T-0100:** the user's answer on the tunnel at a restart, given with the merge of #158, stands in OQ-027.
- **Answers of the user on 2026-12-30**, to a question of three points of the coordinating session that ended with 「三項都照建議嗎？」: 「都照建議」. Beside the merge of #158: the release (「12 月 31 日發佈 0.7.3。」), and a ticket of its own for C4 of `security-T-0093.md`, after 0.7.3 (「發佈工具沒有固定版本的問題另外開票，0.7.3 之後處理。」): T-0103. That chooses the day; the merge of this ticket, the tag, the GitHub release and the deployment each need their own approval.
- **Answers of the user on 2026-12-30 for gate 3**, to points of a question of the coordinating session that ended with 「這四項都同意嗎？」: 「真的 API key、對外通道、四個聊天平台、Ollama、MLX、手動操作 Windows 與 Linux、Colab 都沒有試過，仍然發佈。」 and 「NotebookLM 等發佈後再更新。」 Answer: 「四項都同意」. Open for gate 3 at that time: the reading of the pages, the look at PyPI's and Cloudflare's settings, and the signature; see the next point.
- **The user's three checks for gate 3, 2026-12-30**, relayed by the coordinating session: 「開始發佈，三項檢查都沒問題」. The three are: the Chinese pages read well; PyPI's publishing settings name the environment `pypi`; the last deployment on Cloudflare Pages succeeded and the site opens. The user read what was public then, `main` at `8c6d2e6`: the sentences that this ticket adds to the pages, and the pages of the pull request that lands before it, are shown to the user with the question of the signature. Still open: the signature on the list, and the approvals of the merge, the tag, the GitHub release and the deployment.
- **The day moved to 2026-12-30.** The user, that evening, relayed by the coordinating session: 「今晚就發」, after 「開始發佈，三項檢查都沒問題」. It sets the day only; the approvals of the merge, the tag, the GitHub release and the deployment are still open. If the tag is made after midnight, the CHANGELOG keeps 2026-12-30.
- **Step 0, 2026-12-30, 19:50**: `main` at `8c6d2e6`. Every extra resolved and looked up again, 225 resolutions: 345 packages, the same seven versions with advisories. One difference from the run above: FastAPI 0.170.5, on which `tests/serve` had passed. `pillow` is still 13.0.0, `orjson` 3.13.0, `h11` 0.16.0, Textual 8.2.8, Starlette 1.11.2.
- **The three security fixes are on `main`** (#159, `f86f106`), 2026-12-30. The user, relayed by the coordinating session: 「核准合入」, to 「要核准在 CI 全綠後合入 PR 159（head `8f93894`）嗎？」. This branch took that `main` in without a conflict; `main` is final for 0.7.3 with it, but for this ticket.
- **Steps 11 and 12, 2026-12-30, on `1d5d3ae`** (this branch with `main` `f86f106`; only the two gate reports and this record come after it; `tests/docs` and the static checks ran again on them), macOS arm64, Python 3.13.14:
  - whole suite: 7030 passed, 22 skipped, 0 failed; ruff, mypy, path check, `verify-project.py`; `docs/api/` without a difference; docs build;
  - wheel and sdist: `twine check --strict` passed; `scripts/smoke_install.sh` on Python 3.10 and 3.13 passed;
  - quickstarts and READMEs typed with that wheel: 57 steps, 0 failures, up to where a key or a local model is needed;
  - dependencies and OSV: as at step 0;
  - T-0090's `fuzz.py 1500 31230159` on FastAPI 0.170.5 and Starlette 1.11.2: no hole.
- **Final head before the merge** (2026-12-30): `f651b04`, CI all 30 checks green, the audit of that head included (run 52750856642, started by hand); `main` at `f86f106`.
- **Approvals of the user, 2026-12-30**, given in the coordinating session and relayed by it:
  - gate 3, the merge, the tag and the release: 「簽核並全部核准」, to 「兩處文字都沒問題，要簽核這次發佈，並核准上面三個步驟嗎？」. The two texts: the new section of the Memory page, and the new points in "next steps" of the bot pages. The three steps: merge #160 at `f651b04` when its CI is green; when the CI of `main` is green too, tag `v0.7.3` on the merge commit; the GitHub release "cantus v0.7.3".
  - The boxes of the checklist file stay empty, as for 0.7.1 and 0.7.2; the record is here.
- **Merge**: #160, squash, `b485e92`, 20:55 (Taiwan), by the coordinating session. Its tree equals that of `f651b04`. The push workflows on `main` passed, `cross-platform-install` among them (run 52754448699).
- **Release**: annotated tag `v0.7.3` on `b485e92` and the GitHub release "cantus v0.7.3", 21:17, with the notes made from the `[0.7.3]` section by `/tw-emoji-release-note`. In `release.yml` run 52758120799 the job `version` (T-0093) ran for the first time on a release and passed; the deployment then waited overnight for `pypi`, until the user approved it in GitHub on the morning of 2026-12-31 (「按好了」). No session approved it.
- **PyPI**, 2026-12-31, 08:05 (Taiwan): https://pypi.org/project/cantus-agent/0.7.3/ lists `cantus_agent-0.7.3-py3-none-any.whl` (sha256 `1ebbc79a046d45ceadebc7cb6a17f6f64273303b822c96bcd2da6f9b124bece3`) and `cantus_agent-0.7.3.tar.gz` (sha256 `930689d27ddb9c791322f7e0fc536d959cd1557fa99b8e5375471e7857abb81e`). Every file in both is the same as in a build of the tag on this computer.
- **Two dates:** the CHANGELOG, the tag and the GitHub release say 2026-12-30; PyPI says 2026-12-31. The heading stays, as said above for a day that turns.
- **After the publish**, macOS arm64, from PyPI without a cache: `scripts/smoke_install.sh 0.7.3` passes on Python 3.13 and 3.10; both READMEs and the quickstarts, typed with packages from PyPI only: 57 steps, 0 failures, up to where a key or a local model is needed. 0.7.3 is the newest version on PyPI, and `v0.7.3` the latest release on GitHub.
- **Open after the release**: the corpus in NotebookLM, by the user (nine files of `docs/api/` changed since 0.7.2). T-0102 and T-0103 are open tickets.
- T-0102 (the five process proposals of epic 0006) and T-0103 are opened here, both for after the release.

What still names 0.7.2 after the version change, with the reason: the lowest version on the LINE, Telegram and Discord pages, which is still true; "upgrade to 0.7.2 or later" on the Discord page, for readers of 0.7.1; sentences on what 0.7.2 does or does not do; the links to the 0.7.2 guide; records and history; tests about the 0.7.2 guide.

## Coverage report

No test code changed, so there are no R or G rows; the criteria are met by existing checks, one-off checks and review.

| AC | Evidence | Result |
|---|---|---|
| 1 | the search on the branch; what still names 0.7.2 is listed above | met |
| 2 | the wheel in clean environments on 3.10 and 3.13 (dry runs), the smoke on both, and `/health` in the typed quickstarts | met |
| 3 | "What `[0.7.3]` has beyond `[Unreleased]`" above; every `[#NN]` has its link | met |
| 4 | no notebook in the diff | met |
| 5 | 7030 passed, 22 skipped, on `1d5d3ae`; CI on `f651b04`: runs 52750858543, 52750858677, 52750858486, 52750858557, 52750858334 | met |
| 6 | `typed.py.txt` and the run of 2026-12-30: 57 steps, 0 failures; the changed pages of the build of `f651b04` in Chromium at 1360 and 375 px, both languages: 40 views, 650 links on the site, nothing broken (a page with four planted faults as control) | met; not run: what the user was told of |
| 7 | gates 1 and 2: the two reports; gate 3: the user's answer; gate 4: run 52750858486 on `f651b04`, 52754448699 on `main` | met |
| 8 | "Read again for release 0.7.3" in OQ-026, OQ-027 and OQ-028 | met |
| 9 | `stage6.md`, four reviews | met |
| 10 | `twine check --strict` on the sdist and wheel of `1d5d3ae`; the commit after it, `f651b04`, changes records only | met |
| 11 | step 0 and steps 11 and 12 above; the audit on `f651b04` | met |
