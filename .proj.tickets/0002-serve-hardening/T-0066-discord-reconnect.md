---
id: T-0066
title: The Discord gateway client stops retrying what cannot succeed, and never goes offline for good by counting
epic: 0002-serve-hardening
status: done
blocked_by: []
---

## Context

The user agreed on 2026-12-23 (「按照建議」, to a question that included 「開 T-0066（修 Discord 重連）」; relayed by the coordinating session) that this ticket is opened now. On 2026-12-24 the user chose
path D; see "The decision". It is a known issue in the 0.7.1 CHANGELOG (`:100`) and chain-05 of `.proj.specs/_reports/release-v0.7.1-security.md`, rated **low**. (T-0065 is chain-01, medium.)

It sits in the closed epic 0002 for the reason T-0065 does: `0000-maintenance` cannot hold a runtime change, and any other epic directory needs a spec first. It moves to the epic that takes it up.

### What happens today

Measured on `3f21f41` (code of 0.7.1; macOS, Python 3.13, websockets 14.2) with a fake gateway on loopback, never against Discord. Scripts and outputs: `.proj.specs/0002-serve-hardening/reports/T-0066/`.
`attempts` and `identify_failures` are local to `GatewayClient.start()`; file `cantus/serve/channels/_realtime.py`.

| How a session ends | `attempts` | `identify_failures` | Session id afterwards | `last_error`, log level |
|---|---|---|---|---|
| any close code 4000 to 4014 before READY, 4004 and 4014 included | +1 | same | none | `ConnectionClosedError`, WARNING "unexpected error" |
| 4007, 4009, other error codes, connection lost without a code, after READY | +1 | same | kept, so RESUME again | the same |
| 4004 in answer to RESUME | +1 | same | kept, so RESUME again each time | the same |
| 1000 or 1001 from the gateway | +1 | same | kept | `_ResumableError`, INFO |
| op 7 | +1 | same | kept | `_ResumableError`, INFO |
| op 9 `true` | +1 | same | dropped | `_ResumableError`, INFO |
| op 9 `false` after RESUME | +1 | same | dropped | `_ResumableError`, INFO |
| op 9 `false` after IDENTIFY, **also when READY had arrived** | +1 | +1 | kept if READY had arrived | `_IdentifyRejectedError`, WARNING `(n/10)` |
| heartbeat not acknowledged (client closes with 1011) | +1 | same | kept | `ConnectionClosedError`, WARNING |
| first frame not HELLO, invalid JSON, connection refused | +1 | same | unchanged | WARNING or INFO |
| `stop()` | the loop ends; during a wait only after that wait, but the server cancels the task at shutdown | | kept | `_ResumableError` (read) |

- **Nothing resets a counter.** `_run_one_session` has no path that returns, so the reset at `:155-157` is unreachable.
- **4004 and 4014 are retried**, waiting 1, 2, 4 … 32, then 60 s. The waits add up to 16.6 h before the 1000th try and 17.0 h before the 1025th (computed), where the next point ends it in silence.
- **Offline for good, first way: the 1025th disconnect.** `float(2 ** 1024)` at `:144` raises `OverflowError` outside the `try`, so `connect()` ends. Run to the end, with the waits skipped, on 1025 sessions that each reached READY or RESUMED.
- **Offline for good, second way: the 10th op 9 `false` after an IDENTIFY**, counted since the start and also when that session had been ready. The log says "10 consecutive", which is false. Run with ten sessions that the gateway invalidates after READY. If every IDENTIFY is refused, the ten fall within about 4 minutes (243 s of waits).
- **From the 7th disconnect on, every reconnect waits 60 s**, however long the bot had been fine in between.

What a person sees, in a real `cantus serve` process:

- 4004 and 4014: one line per try on the terminal, for example `Discord Gateway unexpected error: received 4004 (private use) Authentication failed.; then sent 4004 …`. Nothing says what to do.
- After the overflow: **nothing**, neither when it happens nor at shutdown.
- `/health` answers `{"status":"ok"}` and `/introspection/queues` the same entry whether the bot is online, retrying or gone. `/introspection` has no field for it.
- INFO messages are never shown, because `cantus serve` configures no handler for them. A healthy bot logs nothing at all, though the Discord page (`:76`) promises "IDENTIFY → READY".
- `DiscordRealtimeChannel.last_error` is set only when `connect()` ends (`discord.py:199-201`), so it is `None` while the client retries (read). It is also set after a normal stop, and after the overflow it holds the last disconnect, not the overflow.
- A gateway that accepts the connection and never sends HELLO: still waiting after 45 s, no log line (run, `no_hello.py`). There is no timeout.

### What Discord's documentation says

Read on 2026-12-23. [Close codes][codes], [Gateway][gw], [Gateway events][ev].

- Do not reconnect after **4004, 4010, 4011, 4012, 4013, 4014**. The others (4000 to 4003, 4005, 4007, 4008, 4009) allow it. 4007 and 4009 say to start a **new** session. [codes]
- Resume after op 7, after a close code that allows reconnecting, after a loss without a code, and after op 9 `true`; use `resume_gateway_url` from READY. After op 9 `false`, connect to the first URL and IDENTIFY. [gw, "Resuming"]
- A client that closes with **1000 or 1001 invalidates its session**. [gw, "Disconnecting"]
- 1000 IDENTIFYs in 24 hours; RESUME does not count. At the limit all sessions end, the token is reset and the owner gets an e-mail. Whether an IDENTIFY with a wrong token counts is not stated. [gw, "Identifying"]
- `GET /gateway/bot` tells a bot how many IDENTIFYs it has left (`remaining`), when the count resets (`reset_after`) and `max_concurrency`. cantus never calls it. [gw, "Session Start Limit Object"]
- `max_concurrency` IDENTIFYs per 5 s (1 in the documented example); above it, op 9. [gw, "Rate Limiting"] **No page read here gives a wait after op 9.** The 1 to 5 s often quoted is not in the current text.
- The first heartbeat waits a random part of the interval. The `$` prefix in `properties` is deprecated but works. [gw, ev]

[codes]: https://docs.discord.com/developers/topics/opcodes-and-status-codes#gateway-gateway-close-event-codes
[gw]: https://docs.discord.com/developers/events/gateway
[ev]: https://docs.discord.com/developers/events/gateway-events

### Where the same file departs from it

| # | Departure | Evidence | Effect |
|---|---|---|---|
| D1 | retries the six codes that say stop | run (six codes) | the known issue |
| D2 | after op 7 and op 9 it leaves `async with connect(...)` and lets `websockets` choose the close code: **1000** with 14.2, 15.0.1 and 16.0, 1011 with 17.4 | run | with 1000 the session it then tries to RESUME is invalid by the documentation, so an op 7 costs an IDENTIFY and the events of the gap (inferred). Resolved on 2026-12-23 for Python 3.12: `[serve]` and `[serve,tui]` get 17.4, the two sets tried with `providers` get 14.2 |
| D3 | op 9 `true` drops the session | run | IDENTIFY instead of RESUME |
| D4 | op 9 `false` on a live session counts as a rejected IDENTIFY and keeps the dead session id | run | the second way offline; one wasted RESUME |
| D5 | 4007 and 4009 (and 4003, "session has been invalidated") keep the session id | run | RESUME again with a session Discord has ended |
| D6 | the first waits are 1, 2 and 4 s, below the 5 s window | run | a second IDENTIFY can meet op 9, which counts towards the 10 (inferred) |
| D7 | `resume_gateway_url` is ignored, and the first URL is a constant instead of the answer of Get Gateway | read | "disconnects at a higher rate" [gw] |
| D8 | no random part before the first heartbeat; `$os`, `$browser`, `$device` | read | small |
| D9 | an event above 1 MiB (the default limit of `websockets`) closes with 1009 and is asked for again by RESUME | run | could repeat for ever; whether Discord sends such an event to a student's bot is not known |

### Other loops

`GoogleChatPubSubChannel.connect()` (`googlechat.py:236-282`) is the only other reconnect loop in `cantus/`. It stops after 10 failures, so it cannot overflow. But:

- its count is reset only by a **delivered message**, so a subscription that works and is quiet goes offline for good at the 10th failure (run). That is rarer than for Discord: the Google library retries the usual network errors itself (read, installed version);
- it writes nothing to the log when it retries or gives up (read; also in OQ-011);
- if the stream ends without an error it reopens at once, with no wait: more than 10,000 times in a second with the fake subscriber. Whether the real library ever does that is not known.

The channel cannot send at all under `cantus serve` (OQ-011). LINE and Telegram hold no connection.

### What the design has to respect

- **Resetting the backoff at READY alone can be worse than today.** After an ordinary disconnect the client sends RESUME, which does not count. But if Discord invalidates the session each time right after READY, the client would IDENTIFY
  every 1 to 3 s and reach 1000 within the hour (computed, not run). Resetting only `identify_failures` at READY
  leaves the waits at 60 s, but removes the stop after ten, so in that case the limit is reached after about 17 h.
- **The 60 s cap alone does not respect the limit.** One IDENTIFY a minute is 1440 a day; 1000 a day is one per 86.4 s. A client's own count ends with its process; `GET /gateway/bot` would see across restarts, at the
  price of one more HTTP call and failure path.
- **For comparison, discord.py** (`master`, read through a summarising tool on 2026-12-23): no maximum number of reconnects; 4014 raises an exception of its own, and other close codes that reach that handler, except 1000, are raised too; the backoff resets when 2048 s have passed since the last wait.

## The decision

The coordinating session put questions 1 to 4 of the last section to the user with all options and the recommendations, and asked: 「T-0066 要照建議走 D，並採用第 2 到第 4 題的建議嗎？」 The user, on 2026-12-24: 「…T-0066 照建議先做小修正」 (relayed by that session,
which left out words before "T-0066").

**This is an exception to the pipeline.** What it covers, and nothing else:

- **Skipped:** stage 2 (spec) and stage 3 (four-axis review). **Not skipped:** the test plan's approval, stage 6, stage 7, stage 8, the approval of the merge. The coordinating session reviews design and test plan independently to make up for the gap.
- **Changed:** the four changes of path D below, and, by the user's answer of 2026-12-24 to the test plan, one more: 4007 and 4009 drop the session id. Anything beyond them needs the user's word again.
- **Question 3, A:** on a wrong token or intent the bot stops reconnecting at once and prints the reason and the remedy; the rest of the server goes on.
- **Question 4, A:** a stopped bot shows in the log only; `/health` and `/introspection` do not change.
- **As question 5, A:** only behaviour is promised, no log text and no setting. The coordinating session names this as part of what it put to the user; its question spoke of the 2nd to 4th.
- **The price the user was told:** no spec, no four-axis review, a larger exception than T-0060's, and about 6 minutes of refused logins in a row still stop the bot, with a message.
- **Test plan approved** on 2026-12-24: 「三題都照建議」. The questions, the behaviour change that goes with it and the condition are in the test plan, "The approval".
- **Not answered:** question 1, whether students run Discord bots now. Questions 6 to 8 belong to paths A and B and stay open for OQ-011's epic.

Design and test plan: `.proj.specs/0002-serve-hardening/reports/T-0066/test-plan.md`.

## Paths

As they were put to the user; D was chosen.

| | A: small epic of its own, with T-0065 | B: epic for T-0066 only | C: under a later epic (0003, or OQ-011's worker epic) | D: small fix now, the rest later; an exception by the user |
|---|---|---|---|---|
| What is fixed | all of the above that the user chooses | the same without T-0065 | the same, later | four things, listed below |
| What runs | everything: spec, four reviewers for up to two rounds, tickets, close-out | the same | the same, later | stages 4 to 9; no spec, no stage 3 |
| Size (estimate) | 3 or 4 tickets; epic 0005 expected 2 and has 7 | 1 or 2 | adds to an epic | 1 |
| The user's part | types `/grill-with-docs`, `/to-spec`, `/to-tickets`, `/implement`; decides stage 1, breakdown, each test plan, each merge; T-0065's open points too | the same, fewer | the same, months later | grants the exception; test plan; merge |
| T-0065 | taken in; its `revisit_when` is met | also met, so it needs an answer and probably a second spec | met when that epic starts | not met by the letter ("first epic"); stays open |
| OQ-027 | due at its stage 1 | due at its stage 1 | due then | not met by the letter; stays open |
| Release | one after 0.7.1; it may not be ready with epic 0005, and then either waits | the same | 0003 is expected as 0.8.0, which waits for Colab | can go with epic 0005's |
| Against it | most work before the first fix; its place before 0003 in ADR-0017's order needs the user's word | nearly A's cost for less | known defect stays for months | no independent review of the approach; the rest still needs a home |

**D in full**, small because it adds one number (and, in the design, one timestamp):

1. the six codes end the loop, with a message that names the cause and the remedy;
2. the exponent is bounded, so nothing overflows. The backoff is **not** reset, so no faster IDENTIFYs than today;
3. op 9 on a session that was ready is a lost session, not a refused IDENTIFY, and READY resets `identify_failures`. "10 consecutive" becomes true;
4. the wait before an IDENTIFY may grow to 120 s instead of 60 s: at most 720 a day once it is reached, so one process stays below 1000. RESUME keeps 60 s.

Left after D: every wait from the 7th disconnect on stays 60 s; ten refusals in a row, about 6 minutes (367 s of waits), still end the bot, now with a true message; D2, D3 and D5 to D9. None of D has been prototyped.

**Recommendation: D, if the user grants the exception; the rest goes to OQ-011's epic**, as a note in that entry. Reasons: it removes both effects the CHANGELOG lists; and nobody can benefit from the rest before OQ-011, because the
cookbook's worker runs in another process and never sees an event (`docs/site/channels/discord.md` section 8; `discord.py:174`, `:336`), so a bot built from that page comes online but does not answer. OQ-011's epic reworks the same channel.
A is better if the user wants the channels settled before 0003 or wants T-0065 soon. The assumption behind this, that few people run a Discord bot on cantus now, is the first question below.

- **D is a larger exception than T-0060's.** T-0060 had a reviewed spec, and the user agreed that stage 3 does not run *again*. T-0066 has no spec behind it, so the ticket records the user's words.
- **OQ-027 under A or B.** The epic records where K2, K3, K4 and K7 go. Recommended: a ticket of their own for the user to set `pending` until epic 0005 is done, because they are about the TUI's client.
- **Afterwards.** A or B: spec and tickets go through `specs/0006-<slug>` (`workflow.md`, stage 4), and this file and `reports/T-0066/` move there. C: the user pauses the ticket (`pending`, four fields). This branch does not land before the choice.
- **Epic 0005** edits other files. Only the CHANGELOG is shared (inferred).

## Deliverable

Path D. The client ends its loop on the codes that say stop, with a message that names the cause; no count that adds up over the whole run takes a bot offline (ten refusals in a row still do); and what the pages say is true again
(`docs/site/channels/discord.md:76` and `:174`, the zh-tw mirror `:76` and `:172`, the docstrings at `_realtime.py:85` and `:127`), with a CHANGELOG `[Unreleased]` entry. The published 0.7.1 entry and the 0.4.6 guide stay as they are.

## Acceptance criteria

No spec stands behind these; they come from the user's decision and the design.

- **AC-1** After a close with 4004, 4010, 4011, 4012, 4013 or 4014, at any point of a session, the client connects no more, prints one message with the cause and the remedy, and `connect()` returns without an exception. The server keeps answering.
- **AC-2** No number of disconnects ends the client by itself or raises.
- **AC-3** The client stops after ten refused IDENTIFYs with no READY in between, with a message, and not for any other count. A session that was ready and is then invalidated is no refusal, and its id is not used again.
- **AC-4** One start sends fewer than 1000 IDENTIFYs in any 24 hours, whatever the gateway does.
- **AC-5** cantus itself puts the bot token in no message, exception text or `last_error`. Limit, as before: a gateway that sends the token back, for example in its close reason, can get it into the "unexpected error" WARNING or into `last_error`.
- **AC-6** Cancelling `connect()` propagates (ADR-0002). Exception, as before: a cancel that arrives while the end of a session awaits its cancelled heartbeat is absorbed. Besides, and `stop()` during a session or a wait still ends it, in a wait after that wait. A `stop()` during the opening handshake is lost today and is left out.
- **AC-7** The Discord page and its mirror say what now happens, and promise no log line that does not exist. The CHANGELOG has an `[Unreleased]` entry.

## 給使用者（zh-TW）

**做完之後的樣子。**

- bot token 填錯，或沒有開啟 bot 要求的 intent 時，cantus 會立刻停止連線，在終端機印一行原因與處理方式，不再一直重試。server 的其他功能照常運作。
- bot 不會再因為斷線次數累計太多而無聲離線。「拒絕登入 10 次就停止」改成真的連續 10 次才算，停止時會說明要先等一下，並確認沒有別的程式在用同一個 token。
- 同一次啟動在 24 小時內最多登入 726 次，低於 Discord 會重設 token 的 1000 次。
- Discord 作廢的連線，或以 `4007`、`4009` 要求重新開始的連線，會重新登入，不再嘗試續接。
- **你同意的行為改變**：Discord 每次都在登入成功後馬上作廢連線時，bot 不再於第 10 次停止，會一直重試（最長每 2 分鐘登入一次），每次印一行警告。
- 偶爾看到一次「there is no session to continue, so the bot logs in again」是正常的。斷線幾次之後，重連可能要一到兩分鐘。
- Discord 頁面（中英文）與 CHANGELOG 都已更新，0.7.1（含）以前的行為另外列出。
- **在你核准測試計畫之後才改的文字**，主要有兩處：頁面多了一個建議，找不到另一個使用 token 的程式時，就當作 token 已外洩並重設；`4014` 的訊息與頁面改成開啟「bot 所要求的 intent（預設是 MESSAGE CONTENT INTENT）」，原本一律叫人開啟 MESSAGE CONTENT INTENT。另外，頁面也寫明兩行新的 log 文字從哪個版本開始有。

**沒有改變的**：照教學頁做的 bot 仍然不會回話（OQ-011）；Discord 連上之後什麼都不說，或每次都在 bot 續接連線後要求重連時，bot 仍會無聲離線；真的 Discord 沒有測過，都是用本機的模擬 gateway。

### 決定之前的說明（保留作紀錄）

**現況。** Discord bot 的連線程式有兩個毛病，發版前的安全審查評為低風險：

1. bot token 填錯，或沒在 Discord 後台開啟 MESSAGE CONTENT INTENT 時，它會一直重試，大約 17 小時後才無聲停止。Discord 的文件說這兩種情況不該重連，也說 24 小時內登入滿 1000 次會重設 token；token 填錯的登入算不算在內，文件沒寫。
2. 斷線次數從啟動後一路累加，連線成功也不歸零，所以正常的 bot 也可能離線，直到重新啟動 server：累計第 1025 次斷線，或累計第 10 次被 Discord 拒絕登入或作廢連線。前者發生時 log 完全沒有訊息，`/health` 仍回報 `ok`。另外，第 7 次斷線之後，每次重連都要等 60 秒。

連線行為是用模擬的 gateway 在本機實測（略過等待時間），沒有連到 Discord；1000 次的規則來自 Discord 的文件。

**你在 2026-12-24 選了問題 2 的 D，以及問題 3、4 的建議；只承諾行為、不加設定（問題 5 的建議）。** 問題 1 還沒有回答，問題 6 到 8 留給之後的 epic。以下是當時的說明。

還有一件事會影響急不急：**照目前教學頁做出來的 Discord bot 會上線，但不會回話**，因為教學裡的 worker 跑在另一個程式，收不到訊息。這是已知的另一個問題（OQ-011），排在後面的 epic。只修重連，不會讓它開始回話。

#### 先決定這三題

**問題 1：現在或下學期，有學生或老師用 cantus 跑 Discord bot 嗎？**
有的話，問題 2 建議選 D，盡快修。沒有的話，D 和 C 都合理。

**問題 2：這張票走哪條路？**
- D（建議）：你特別同意走簡化流程，現在只修四點：該停的時候停下並說明原因、累計次數不再讓 bot 無聲離線、「連續 10 次被拒絕登入」改成真的連續才算、重新登入的間隔最長拉到 2 分鐘，讓同一次啟動在 24 小時內不會登入滿 1000 次。不寫 spec，也不做四方審查，但測試計畫、程式審查、安全審查、實際執行驗證都照做。其餘問題留給之後處理 channel worker 的 epic。代價是做法沒有獨立審查；而且如果 Discord 連續約 6 分鐘都拒絕登入，bot 還是會停下（會有清楚的訊息）。T-0060 例外時已有審查過的 spec，這張沒有，所以這次例外的幅度比較大。
- A：開一個小 epic，連同 T-0065（限制 LINE 與 Discord webhook 請求的大小，中風險）一起，走完整流程，把重連行為一次整理好。預估 3 到 4 張票，但上一個 epic 預估 2 張、最後是 7 張。你要親自下各階段的指令，並逐一核准。
- B：只為這張票開一個 epic。流程幾乎和 A 一樣長，T-0065 仍要另外處理。
- C：先不修，併入之後的 epic。最省事，但問題會再留幾個月。

如果選 A，另外有兩件事要你分別決定（選 B 也一樣）：
- 這個 epic 排在 0003-async-core 之前，可以嗎？（建議可以）
- 「`cantus tui` 可能把密碼送給別的程式」那四個已知問題（K2、K3、K4、K7），依先前的約定，0.7.1 之後第一個開始的 epic 要決定放哪裡。建議另開一張票，等正在進行的 TUI epic（0005）完成再做，可以嗎？

**問題 3：token 或 intent 設定錯誤時，bot 要怎麼做？**
- A（建議）：立刻停止重連，在終端機印一次清楚的錯誤，寫出原因、要去哪裡改、改完要重新啟動。server 的其他功能照常運作。Discord 列為「不要重連」的六個代碼都這樣處理。
- B：連同整個 server 一起結束。最顯眼，但其他 channel 和工具也會跟著停。
- C：先重試幾次再停。Discord 的文件說不該重試，而且重試可能會用掉登入次數。

#### 選 D 時，這兩題照建議就能動工

**問題 4：bot 停止之後，要在哪裡看得到？**
- A（建議）：只寫在終端機的 log。寫在 server 同一個程式裡的程式碼，也能從 `discord_channel.last_error` 讀到最後的錯誤。`/health` 不變，它只表示 server 還活著。
- B：另外在 `/introspection` 加一個欄位，顯示連線中、重試中或已停止。比較完整，但這是公開介面，以後要一直維護；`cantus tui` 也要跟著改才看得到，而 epic 0005 正在改它。
- C：讓 `/health` 回報異常。不建議，用它判斷 server 死活的工具可能會誤把 server 重開。

附帶一點：教學頁說啟動後會印出連線進度，其實正常時什麼都不印。建議改正頁面；也可以改成連上時印一行。

**問題 5：哪些東西算是對外承諾、以後不能隨意改？**
- A（建議）：只承諾行為：哪些代碼會停止、停止後 server 照常運作、停止時 log 會說明原因。log 的確切文字不承諾，也不新增設定。CHANGELOG 會寫清楚行為改變。
- B：再加一個設定，讓使用者調整重試方式。目前沒有人需要，而且調錯可能害 token 被重設。

#### 只有選 A 或 B 才需要，可以等 epic 開始時再答

**問題 6：斷線之後的等待時間，什麼時候恢復成從 1 秒開始？**
- A（建議）：連線維持一段時間之後（discord.py 約 34 分鐘；確切數字在 spec 決定）。
- B：登入成功就恢復。比較簡單，但如果 Discord 每次都在登入後馬上作廢連線，bot 會每 1 到 3 秒登入一次，一小時內就滿 1000 次。要搭配問題 7 的登入限速才安全。

**問題 7：重試次數還要不要有上限？**
- A（建議）：都不設上限，但限制「重新登入」的速度，讓同一次啟動在 24 小時內不會達到 1000 次。這會取消現在「10 次拒絕登入就停止」的規則。discord.py 也不設重連次數的上限。
- B：保留「連續 10 次拒絕登入就停止」，其他不設上限。Discord 連續約 4 分鐘拒絕登入時，bot 就要手動重啟。
- C：任何失敗到一定次數就停止。學校網路斷一晚，bot 隔天就要手動重啟。

自己反覆重新啟動，次數仍可能累加。Discord 有一個查詢剩餘次數的 API，可以在登入前先問，代價是多一個可能失敗的步驟；要不要用，建議留到 spec 決定。

**問題 8：同一個檔案裡其他不符合 Discord 文件的地方，修哪些？**
- A（建議）：修會浪費登入次數、漏訊息或卡住的：Discord 要求重連時用錯關閉方式（只影響某些安裝組合）、可以續接的連線卻重新登入、已失效的連線還一直嘗試續接、重新登入間隔太短，以及 Discord 沒有回應時會一直等下去。
- B：A 再加上改用 Discord 指定的續接網址。文件建議這樣做，可以減少斷線，但 bot token 會送到對方給的網址，所以必須先檢查網址確實屬於 Discord。
- C：全部都修，包含幾個影響很小的項目，以及 Google Chat 類似的計數問題。Google Chat channel 目前在 `cantus serve` 下根本不能送訊息，建議留給 OQ-011 的 epic。

**版本。** 選 D 可以和 epic 0005 的修正一起發。選 A 或 B 時，如果 0005 先完成，到時候要決定等不等。版號由你在發版時決定。

## Comments

- 2026-12-23: opened. The status is `processing` because the preparation is claimed and waits at a user gate; `todo` would put it on the frontier, and `pending` records a decision to pause that the user has not made.
- 2026-12-23: run by this session: the scripts in `reports/T-0066/` (`close_codes_and_google_chat.py` also with websockets 15.0.1, 16.0 and 17.4, `session_ends.py` also with 17.4, same result); `tests/serve/channels/test_realtime_gateway.py`, `test_realtime_lifecycle.py` and `test_googlechat_pubsub_loop.py` (30 passed). Read only: Discord's pages, the Google library, everything marked "read". Not run: Linux, Windows, the real Discord, an installed wheel.
- 2026-12-24: draft 3 takes the coordinating session's review of draft 2 (two agents that built and ran it). A new guard row and stricter boundaries; one WARNING for every disconnect that leaves nothing to resume.
- 2026-12-24: design and test plan, draft 2, after a second `harness-challenger` run (有條件). Put to the user by the coordinating session and approved the same day with its list of changes.
- 2026-12-23, `harness-challenger` (verdict "conditional"): it corrected statements in the first draft and changed the recommendation from A to D. Each objection and its disposition went to the coordinating session with the full report.
- 2026-12-24: the coordinating session confirmed draft 3 ("CONFIRMED: start with the tests"). Stage 5: `reports/T-0066/coverage-report.md`, `red.txt`, `mutations.txt`. Stage 6: `reports/T-0066/stage6.md`. Stage 7: `review/security-T-0066.md`, nothing above the threshold.
  Stage 8: `reports/T-0066/stage8/README.md`, the real `cantus serve` from the wheel of `ccd0398` with 0.7.1 from PyPI as the control.
- Left for a ticket of its own, whose id the coordinating session gives: the "Left out" list of the test plan as a note to OQ-011, with C-3 and P-2 of the security review and the comment at `cantus/serve/channels/googlechat.py:65`, which says that its backoff matches Discord's "exactly".
- Pull request #117, opened on 2026-12-24. The coordinating session's verification of `763dc55` found no P0; its P1 (a missing test) and the limits of AC-5 and AC-6 are taken in.
  The "Left out" list now also names the endless RESUME without a line, the echoed token and the absorbed cancel.
- The CHANGELOG text went through the sanitizer of `/tw-emoji-release-note` after every edit; it changed nothing.
