---
id: T-0067
title: The Discord bot receives events up to 16 MiB, and says so when one is larger
epic: 0002-serve-hardening
status: review
blocked_by: []
---

## Context

The Discord bot keeps reconnecting when a single event is too large. The gateway client sets no limit of its own (`cantus/serve/channels/_realtime.py:301`), so the default of `websockets` holds: 1 MiB for one message. T-0066 recorded this as D9 and left it out.

What happens then, run on `ec8de4c` with a fake gateway on loopback, websockets 14.2 and 17.4 (never against Discord):

- The client closes the connection with 1009, waits, sends RESUME, and closes again when the event is too large again. The event never arrives, and no later one either.
- The terminal shows `Discord Gateway unexpected error: sent 1009 (message too big) frame exceeds limit of 1048576 bytes; no close frame received` per try. Nothing says what that means for the bot.
- The client does not stop, and that is right: only a close code that was *received* may stop it (T-0066).

0.7.1 does the same (run, stage 8). Whether Discord sends an event of this size to a student's bot is not known.

It sits in the closed epic 0002 for the reason T-0065 and T-0066 do: `0000-maintenance` cannot hold a runtime change, and any other epic directory needs a spec first.

## The decisions

Both by the user on 2026-12-24, relayed by the coordinating session.

1. **Path.** Question: 「三項都照建議（授權延續、停掉舊的 epic 0005 session 並開新 session 做 T-0055、T-0067 走 A）嗎？」 Answer: 「三項都照建議」.
   A is an exception to the pipeline, as for T-0066. **Skipped:** stage 2 (spec) and stage 3 (four-axis review). **Not skipped:** the user's approval of the test plan, stages 6, 7 and 8, and the approval of the merge.
2. **Design.** Question: 「T-0067 要照建議採用 16 MiB 上限，超過時繼續重試並顯示明確訊息嗎？」 Answer: 「照建議」.
   So the client receives at most 16 MiB in one message; above that it goes on retrying as today, and a line on the terminal says plainly that the event is larger than the limit and cannot be received.

Anything beyond these two needs the user's word. The test plan lists what comes near that border.

## Deliverable

The Discord bot receives a single event of up to 16 MiB. When one is larger, it reconnects as today and says why on the terminal. The Discord page, its zh-tw mirror and the CHANGELOG (`[Unreleased]`) say so.

Design and test plan: `.proj.specs/0002-serve-hardening/reports/T-0067/test-plan.md`.

## Acceptance criteria

No spec stands behind these; they come from the user's decisions.

- **AC-1** An event of up to 16 MiB (16,777,216 bytes) reaches `on_event`, without a reconnect, on a connection that is fast enough (test plan, "Beyond the two decisions", point 3). A compressed message of exactly 16 MiB that comes in pieces can be refused, a rare edge of the library.
- **AC-2** A larger event is refused. The client goes on, with the waits, the RESUME and the number of logins that T-0066 promises, and receives later events once the large one no longer comes.
- **AC-3** Each refusal by the client's limit prints one line at WARNING that names the size limit as the cause and says that the bot cannot receive the event and tries again. No other end of a session prints it: not a lost connection, not a close by the client for another reason, not a 1009 that the *gateway* sends. Two more rare edges of the library are listed in the test plan.
- **AC-4** Neither that line nor the text (`str`, `repr`) of `last_error` holds the bot token or anything of the event.
- **AC-5** The Discord page and its mirror explain the line and say which release brings it; the CHANGELOG has an `[Unreleased]` entry, and nothing published changes.

## 給使用者（zh-TW）

**現況。** 單一事件太大時，Discord bot 會一直重新連線，之後的事件也都收不到。原因是 cantus 沒有設定上限，用的是 WebSocket 函式庫預設的 1 MiB。終端機只印出函式庫的錯誤訊息，看不出 bot 怎麼了。

**做完之後的樣子。**

- 單一事件在 16 MiB 以內都收得到，不會重新連線。前提是網路夠快：一個事件要傳 20 到 40 秒以上時，連線仍會中斷重來（16 MiB 的事件大約需要 3.4 到 6.7 Mbit/s）。這一點現在也是如此。另外，經過壓縮並分段傳送、解壓縮後剛好 16 MiB 的事件可能會被拒絕，這是函式庫的罕見情況。
- 超過 16 MiB 時，bot 仍像現在一樣繼續重試，但終端機會用一行警告說明：事件超過上限，收不下。
- 重試的等待時間與登入次數不變，仍然遠低於 Discord 會重設 token 的次數。
- Discord 頁面（中英文）與 CHANGELOG 都會更新。

**沒有改變的。** 超過 16 MiB 的事件仍然收不到，也沒有可以調整上限的設定。真的 Discord 沒有測過，都是用本機的模擬 gateway。

## Comments

- 2026-12-27: merged with `main` at `b0365d1` (`e4c8982`); the texts name version 0.7.2. Tests again, and stage 8 again on Python 3.13 and 3.10: `coverage-report.md`, `stage8/README.md`.
- 2026-12-24: the coordinating session verified the change independently: no defect in the product code. One gap in the tests is closed (compression, `coverage-report.md`).
- 2026-12-24: stage 5: `reports/T-0067/coverage-report.md`, `red.txt`, `mutations.txt`. Stage 6: `reports/T-0067/stage6.md`, no high finding. Stage 7: `review/security-T-0067.md`, nothing above the threshold.
  Stage 8: `reports/T-0067/stage8/README.md`, the real `cantus serve` from the wheel of `a1fa2c1` with 0.7.1 from PyPI as the control. The status stays `review`; `done`, and the number in the CHANGELOG, come with the pull request.
- 2026-12-24: test plan approved, as of `48aa82a`. Question: 「要核准 T-0067 的測試計畫，並維持 16 MiB 上限嗎？」 Answer: 「核准，維持 16 MiB」 (relayed by the coordinating session). What was shown with it is in the test plan, "The approval".
- 2026-12-24: `harness-challenger` on the plan: "conditional". Its six conditions are taken in; the report and the answers went to the coordinating session.
- 2026-12-24: opened, with the design and test plan. No test and no product code before the user approves the plan.
