---
id: T-0081
title: The LINE and Telegram pages show a bot that works, the Discord and Google Chat pages say what does not
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: The channel pages, sentences on other pages that contradicted them, tests of documentation and records only. No change to cantus/ runtime behaviour or public API, to a workflow, to a dependency or to a guard script.
---

## Context

The LINE, Telegram and Discord pages start the student's worker with `python scripts/worker.py` in another
shell. A channel's queue is in the memory of the server's process, so that worker never sees an event, and
its `send()` raises because `mount(app)` ran elsewhere (OQ-011). A student who follows a page to the letter
gets a bot that never answers.

A committee decided on 2026-12-29, 5 to 0: LINE and Telegram get a form that works with 0.7.2 and its public
API only; Discord and Google Chat say what works and what does not. By the Charter a gateway never runs an
agent: students write the handling of messages. The form is interim. The later official entry is OQ-011's.

## Deliverable

1. LINE and Telegram: one script of the student's, `bot.py`, builds the app with `serve()` and runs uvicorn and
   the student's loop in one process and one event loop.
2. Discord: what works in the same process (ordinary messages) and what does not (slash commands and buttons over HTTP).
3. Google Chat: messages reach the queue, `send()` raises.
4. Both languages, and tests that run the scripts of the pages.

## Acceptance criteria

1. `python bot.py`, as printed on the page, replies to a signed webhook. No page starts a worker in another
   shell, and the LINE, Telegram and Discord pages start no second server with `cantus serve`.
2. Ctrl-C ends the bot with status 0 and no traceback. A message that fails, and a slow answer, stop neither
   the bot nor the server.
3. What `cantus serve --auth-mode bearer` checks at the start is still checked: without a token, or on a port
   in use, the bot does not start and says why; `CANTUS_SERVE_AUTH_MODE=none` does not switch auth off.
4. The `curl` self-test makes the running bot send nothing to the platform.
5. Before a tunnel is opened, the page repeats the known issue of T-0065 as it applies to that channel and
   says to close the tunnel after class.
6. The Discord and Google Chat pages say what fails, as the code fails today, and mark what only the platform
   could confirm as not verified. When the code changes, a test fails and points at the page.
7. The pages call the form interim, promise nothing about the later entry, and say that students write the
   handling of messages.
8. The four pages stay in parity with their zh-tw versions.
9. Stage 8: the scripts of the pages, unchanged, against the published 0.7.2 wheel and local fake endpoints.

## 給使用者（zh-TW）

- **問題：** LINE、Telegram、Discord 三頁教學生在另一個視窗執行 `python scripts/worker.py`，但訊息只存在 server 那個
  程式的記憶體裡，所以照著做的 bot 永遠不會回話。
- **修正：** LINE 與 Telegram 改成一個檔案 `bot.py`，執行 `python bot.py` 就會同時啟動 server 和學生自己寫的迴圈。
  Discord 與 Google Chat 寫清楚現在哪些能用、哪些不能用。
- **不變的事：** 怎麼回訊息仍然是學生自己寫的程式，cantus 不會替他們回答。這是過渡寫法，正式的入口之後才決定。
- **限制：** 只用本機的假平台測試，沒有連過真正的 LINE、Telegram、Discord 或 Google Chat。

## Comments

- Test plan: `.proj.specs/0000-maintenance/reports/T-0081/test-plan.md`.
- Stage 6, with a departure from the settled plan about Discord's slash commands: `stage6.md` beside the test plan.
- OQ-026's K10: the user has read its condition as met and accepted the risk (2026-12-29); T-0079 records it there.
- Stage 8 (2026-12-29), the scripts and `curl` blocks as they stand on the pages at `50239c7`, run outside the checkout with the
  published `cantus-agent[serve]` 0.7.2 against fake platforms on loopback, 72 tests each time, no failure (macOS: one run, Linux: three):

  | System | Python | uvicorn | FastAPI | httpx | websockets |
  |---|---|---|---|---|---|
  | macOS arm64 | 3.13.14 | 0.58.0 | 0.170.1 | 0.29.0 | 17.4 |
  | macOS arm64 | 3.10.19 | 0.54.0 | 0.162.5 | 0.29.0 | 16.1.1 |
  | Linux container, arm64 | 3.12.16 | 0.58.0 | 0.170.1 | 0.29.0 | 17.4 |

  Discord's bot runs without a starter there. The commit after `50239c7` changes a sentence on two pages in each language, no script and no command. Earlier versions had more
  runs; one on Linux failed on the port in use for Discord, and the test was corrected (`stage6.md`, fourth and fifth review).
  By hand, LINE, Python 3.13 and 3.10, before the change of the worker's `try`: Ctrl-C while `answer()` works, once and twice: status 0 after the answer, no traceback, no reply.
- **Not run:** LINE, Telegram, Discord or Google Chat itself; Windows (the committee's change 6: the pages say so); a real tunnel; a real
  agent in `answer()`.
- Accepted costs: the tests add about 16 s to a run of `tests/docs` on this computer.
- The console steps of LINE, Telegram and Discord were compared with the platforms' public documentation, by reading only (`stage6.md`, "Verification by the coordinating session"). Google Chat's were not.
- ADR-0003 has a dated note on how these pages are tested.
