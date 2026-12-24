# T-0066 design and test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0066-discord-reconnect.md` (path D, the user's exception of 2026-12-24; AC-1 to AC-7). **Approved by the user on 2026-12-24** (「三題都照建議」), on the condition below. Written before any test or code; what was built and where it departs from this text: `coverage-report.md`.
Draft 1 went to `harness-challenger` on 2026-12-24 (有條件); draft 2 took its objections. Two independent agents of the coordinating session then built and ran
draft 2 and found the design right and the rows too weak in places; draft 3 takes that session's list of 2026-12-24.
Code: `cantus/serve/channels/_realtime.py`, class `GatewayClient`, at `8ac8e1a`. Nothing else in `cantus/` changes.

### The approval

The coordinating session put three questions to the user in a table, each with a recommendation, and asked 「三題都照建議嗎？」; the user: 「三題都照建議」 (relayed by that session on 2026-12-24).

1. The test plan, 「含上述補強」 (draft 2 with that session's list of changes: three holes in the rows and the text fixes), recommendation 「核准」. It said 「核准第 1 題也表示同意一個行為改變」: ten sessions that Discord ends right after a successful login no longer stop the bot; it goes on, with a warning
   that asks to check for another program with the token. It also said that a connection on which Discord says nothing still waits in silence.
2. 4007 and 4009 (N2), outside the four points, recommendation 「一起修」. **So N2 is included.**
3. How the 2 minutes count (N1), recommendation 「從上一次登入算起」. **So N1 is the interval between logins.**

**Condition.** The user has not seen draft 3 itself. The coordinating session compares it with its list, and tests start only when it confirms. Anything beyond the list goes back to the user.
**Met on 2026-12-24:** that session read draft 3 at `95525d7`, found every MUST and SHOULD in it and wrote "CONFIRMED: start with the tests". It decided that the points below add no behaviour and need not go back to the user, and that it tells the user about
the new WARNING also coming for 1000, 1001 and op 7 before READY.
In draft 3 and not literally on the list: the RESUMED gateway is in row 10b instead of row 10, because it is green before slice 10; the guards (c) and (d) of row 8 (no second WARNING, none at a normal stop); on the page, the split into three points and the clause that other programs need the new token too (the design reviewer's note N-h).

## Design

### State

| Name | Where today | Grows | Resets |
|---|---|---|---|
| `attempts` | local to `start()` | by 1 at every session that ends or fails to open | **never** (as today; path D) |
| `identify_failures` | local to `start()`, becomes an attribute | by 1 at a **refusal** | to 0 at every READY |
| `_session_id`, `_seq` | attributes | set by READY and by dispatched events | dropped when Discord has ended the session (table below) |
| `_ready` (new) | attribute | true when READY arrives in this connection | false when a connection starts |
| `_last_identify_at` (new) | attribute, monotonic clock | set just before an IDENTIFY is sent | never |

**A refusal** is op 9 `false` on a connection that sent IDENTIFY and got no READY. **Consecutive** means: no READY since the last refusal. Lost networks or other close codes in between neither count nor reset.

### What each end of a session does

| End | Session id | Counts as refusal | Then |
|---|---|---|---|
| close code 4004, 4010 to 4014, received (instead of HELLO, after IDENTIFY, after RESUME, after READY, or crossing the client's close after a missed heartbeat) | not relevant | no | **stop**, message below |
| op 9 `false` after IDENTIFY, no READY | none | **yes** | wait and IDENTIFY; at the tenth **stop**, message below |
| op 9 `false` after READY in the same connection | **dropped** (kept today) | **no** (yes today) | wait and IDENTIFY |
| op 9 `false` after RESUME | dropped (as today) | no | wait and IDENTIFY |
| 4007, 4009 | **dropped** (kept today; N2) | no | wait |
| everything else (1000, 1001, other codes, no code, op 7, op 9 `true`, missed heartbeat, bad frames, connection refused) | as today | no | wait |

A stop code that crosses the client's own close after op 7 or op 9 is not seen; the client logs in again and meets it there. Whenever the next login will be an IDENTIFY, one WARNING says so ("Messages").

The code is read from the close frame **received** (`exc.rcvd`), never from the one sent. In websockets 13.1, 14.2, 16.0 and 17.4 a received 4004 arrives as `ConnectionClosedError` with `rcvd.code == 4004` whether it meets the client waiting for HELLO, sending, or in the frame loop (`received_close_code.txt`).

### Waits

`growth = 2 ** min(attempts - 1, 7)` (1, 2, 4 … 128), so nothing overflows.

- Before every reconnect: `min(60, growth)`, as today.
- If the next login will be an IDENTIFY and one was sent before: at least so long that `min(120, growth)` seconds lie **between the two IDENTIFYs**.

**N1: the interval between two logins, not a longer wait.** The user was told that the interval between logins grows to 2 minutes, and this is that, literally. After hours online a bot's next IDENTIFY waits 60 s as today.
A plain cap of 120 s on the wait is just as safe and needs one attribute and one clock less, but makes every such bot wait 120 s instead of 60; with websockets 14.2 an op 7 can lead there. The user chose the interval.

### Fewer than 1000 IDENTIFYs in 24 hours

`attempts` never resets, and each IDENTIFY needs at least one more attempt than the one before, so the gap after the k-th IDENTIFY is at least `min(120, 2 ** (k-1))`: 1, 2, 4, 8, 16, 32, 64, then 120.
The first eight IDENTIFYs take at least 127 s. After that at most one per 120 s: `8 + floor((86400 - 127) / 120) = 8 + 718 = 726` in the first 24 hours, and no more in any later window, because its gaps are not shorter.
RESUMEs, connections that fail and good sessions in between only lengthen the gaps or skip short ones; a good session resets no wait.

- **Discord invalidates every session right after READY**: each is a new IDENTIFY and none is a refusal, so the client goes on for ever, at most 726 a day, with a WARNING each time. **Today it stops at the tenth; that stop goes away.** Two copies with one token would reach 1452 a day together, so the WARNING names that cause. The user is told so with this plan.
- **A machine that sleeps:** macOS and Linux stop the clock during sleep, so real gaps only get longer; Windows counts sleep, so they match (macOS run by the reviewer, the others read).
- **Not covered:** restarts by hand, a second channel object or process with the same token, code that calls `connect()` again, or other programs using the token.

Checked with the design as a throwaway patch (`design_prototype.patch`, N2 included) and a simulated clock over three days: `design_simulated_day.py` and its output. websockets 14.2 and 17.4 give the same numbers. A scenario ends early above 1000.

| The gateway, every time | Design | Today (`8ac8e1a`) |
|---|---|---|
| READY, then op 9 `false` | 726, goes on | 10, stops after 0.2 h |
| the same, 30 s after READY | 725, goes on | 10, stops after 0.4 h |
| 4000 before READY | 726, goes on | 1025, `OverflowError` after 17.0 h |
| READY, op 7, then the RESUME is refused | 723, goes on | 513, `OverflowError` after 17.0 h |
| READY, then 4009 | 726, goes on (N2) | 1, then RESUME until `OverflowError` |
| READY, lost, RESUMED, then op 9 `false` | 723, goes on | 513, `OverflowError` after 17.0 h |
| op 9 `false` to every IDENTIFY | 10, stops after 367 s of waits | 10, stops after 243 s of waits |
| random ends, four seeds | at most 405, goes on | stops after 3.5 to 6.5 h |

The existing channel tests pass on that patch with both versions (`design_existing_tests.txt`, 169 each). What the terminal shows on it, in real `cantus serve` processes: `design_terminal.txt`.
A reviewer's own simulator, 2500 random gateways and a greedy one, found nothing above 726 either.

### A session id that Discord has ended

Needed for the four changes, and in: op 9 `false` after READY drops the id. Without it the next connection wastes a RESUME.

**N2 (approved): 4007 and 4009 drop the id too.** This is part of D5, which path D listed as left for later. Discord's table says of 4007 "Reconnect and start a new session" and of 4009 "Reconnect and start a new one"; the client sends RESUME with the same id instead.
After 4009 the documented answer is op 9 `false`, which drops the id. For 4007 the documentation names no such way out, so the bot could stay offline while the client goes on trying. That is inferred: nobody has seen it. One condition in the code, one test row.
4003 stays with D5, left out: its row does not ask for a new session.

### Messages

One line each, level ERROR, on the terminal through Python's default handler, once. `{code}` is the number; no text from the gateway goes in. The wording is not promised; the page quotes only the start, and row 15 ties it to the code.
Each reads `Discord bot stopped: <cause> The rest of cantus keeps running. <remedy>`:

| When | Cause | Remedy |
|---|---|---|
| 4004 | `Discord refused the bot token (close code 4004).` | `On the Bot tab of the Discord Developer Portal, press Reset Token, put the new token where you set the old one (CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN or bot_token=), then restart cantus.` |
| 4014 | `the bot asks for an intent that is not enabled for it (close code 4014).` | `On the Bot tab of the Discord Developer Portal, turn on MESSAGE CONTENT INTENT, and any other privileged intent you ask for, then restart cantus.` |
| 4013 | `the intents value is not valid (close code 4013).` | `Correct intents= of DiscordRealtimeChannel, then restart cantus.` |
| 4011 | `the bot is in more Discord servers than one connection may serve (close code 4011).` | `Remove the bot from some of them, then restart cantus.` |
| 4010, 4012 | `Discord does not accept how cantus connects (close code {code}).` | `Upgrade cantus-agent, then restart cantus.` |
| tenth refusal | `Discord refused the login 10 times in a row (op 9).` | `Wait about ten minutes, make sure that no other program uses this bot token, then restart cantus.` |

Discord shows a token only once, so 4004 cannot say "copy it again". "Restart cantus", not "the server", because Discord calls its communities servers.

"About ten minutes" is a round figure, not one from Discord: it names no wait. A restart begins again at 1, 2 and 4 s.

**One new line, WARNING**, whenever a disconnect leaves no session to resume, so that no login loop is invisible:
`Discord Gateway: there is no session to continue, so the bot logs in again. If this keeps happening, make sure that no other program uses this bot token.`

- It comes with every end that is logged at INFO only today: op 9 `true`, op 9 `false` after READY or after RESUME, and 1000, 1001 or op 7 before READY. One rule in one place (the branch for resumable ends: no session id left), not a list of ends.
- Ends that print a WARNING already (`unexpected error`, `IDENTIFY rejected (n/10)`) get no second one. A normal stop prints nothing.
- op 9 `false` after READY no longer prints `IDENTIFY rejected (n/10)`, which would be false.
- The existing INFO line stays. All other log lines stay.

### `last_error`, the task, cancellation, the token

- **`last_error`** keeps its type and meaning: the last exception a session ended with. After a stop on a close code it is the `ConnectionClosedError` with that code; after ten refusals the `_IdentifyRejectedError`. The channel copies it when `connect()` ends, as today.
- **The task.** At a stop `start()` returns, `connect()` returns, and the lifespan's task ends without an exception. With the bounded exponent no known path raises out of `start()` except cancellation.
- **ADR-0002.** No new handler names a base-tier exception. The close code is read inside the existing `except Exception`; `except asyncio.CancelledError: raise` stays. A cancel during a wait or a session propagates, as today, with the exception that the code's own comment names: one that arrives while a session's end awaits its cancelled heartbeat is absorbed (`_realtime.py:323-327`); the lifespan has set the stop flag by then, so the loop still ends.
- **`stop()` during a wait** is noticed only after it, up to 120 s with N1 (60 s today). Under `cantus serve` this delays nothing: the lifespan cancels the task right after `disconnect()` (`app.py:200-204`). It matters only to code that awaits `connect()` itself. If a 4004 arrives just as the user presses Ctrl-C, the stop message can appear during shutdown; harmless.
- **Token.** It goes into the IDENTIFY and RESUME frames only. No message above contains input. (Not changed: with DEBUG logging switched on for the `websockets` library, that library prints frames, token included. cantus never switches it on. Read.)
- **Both websockets versions.** 14.2 closes with 1000 after op 7, which ends the session by Discord's documentation; 17.4 closes with 1011. So with 14.2 an op 7 may cost a refused RESUME and an IDENTIFY. Neither the stop, the counts nor the 726 depend on it.

### Left out

A single 4004 stops the bot even if Discord sent it by mistake (what the documentation asks for, and the user's choice). The backoff never goes back to 1 s: from the 7th disconnect on a reconnect takes 60 s, and about 2 minutes when a RESUME is refused first; the close code of op 7 (D2); op 9 `true` drops the session (D3); 4003 keeps the id (D5; the RESUME then gets op 9 `false`, inferred); first waits below 5 s (D6);
`resume_gateway_url` and Get Gateway (D7); heartbeat jitter and `$` names (D8); frames above 1 MiB (D9); no timeout for HELLO, so a gateway that never sends it still hangs the bot in silence;
`stop()` during the opening handshake is lost, and the client then logs in and runs on (exists today; run by the reviewer; `cantus serve` hides it by cancelling the task); Google Chat's loop. All of it goes as a note to OQ-011 on a ticket of its own (`workflow.md`, "One branch, one ticket").

**Added on 2026-12-24 after the verification of the pull request; not part of the approved text.** Three more limits, for the same note:

- A RESUME that never succeeds because the gateway ends it with op 7, 1000 or 1001 each time is tried again once a minute, and nothing is printed. It was silent before too, but ended at the 1025th disconnect; now it never ends.
- A gateway that sends the bot token back, for example in its close reason, can get it into the "unexpected error" WARNING or into `last_error`. As before.
- A cancel that arrives while a session's end awaits its cancelled heartbeat is absorbed. As before.

## Test plan

**gw** = `GatewayClient` against the fake gateway of `tests/serve/channels/test_realtime_gateway.py`, waits skipped and recorded through `_backoff_sleep`; new file `tests/serve/channels/test_realtime_reconnect.py`.
**app** = `serve()` with a real `DiscordRealtimeChannel`, `cantus.serve.channels.discord.GatewayClient` replaced by one that points at the fake gateway. (Patching `_DEFAULT_GATEWAY_URL` has no effect: it is a bound default.) The channel's `connect` is wrapped to record how it ends.
**Never Discord:** in the new file a fixture that is always active replaces `_realtime.connect` with one that fails unless the parsed host is `127.0.0.1`. **docs** = tests that read files.
**Clock:** the code reads `monotonic` as a module name of `_realtime`; it arrives with slice 10. Rows 10 and 11 first replace it with `raising=False`, so that they fail for their reason and not for the missing name; once slice 10 is in, `raising=False` is removed, so that a code path that calls the clock another way fails.
**Timeouts** of 50 s or more: rows 5, 10 and 10b open thousands of loopback connections and are slow when several test runs share the machine.
Slices run in the order of the rows, each seen red first. The coordinating session's reviewer wrote rows 1 to 11b of draft 2 in a throwaway copy: red and green as stated, on `main` and on the prototype. The boundaries added since are checked in `design_row_boundaries.py`: the design passes them with websockets
14.2 and 17.4, and each of nine wrong implementations is caught (`design_row_boundaries.txt`), among them all that survived draft 2 and are marked † below, except where noted.

| # | Kind | Seam | Test intent | Scope | AC | Boundary conditions and mutations |
|---|---|---|---|---|---|---|
| 1 | R | gw | each of the six codes in answer to IDENTIFY: one connection, no wait, `start()` returns, `last_error` is the `ConnectionClosedError` with that code | change 1 | AC-1 | red: a second connection. Mutation: each code taken out in turn |
| 2 | R | gw | 4004 instead of HELLO, in answer to RESUME, and after READY stops as well | change 1 | AC-1 | red. Mutation: the code counts only before the first READY |
| 3 | G | gw | 4000 to 4003, 4005, 4006, 4007 to 4009, 4015, 1000, 1001 and a connection lost without a code reconnect | change 1 | AC-1, AC-2 | 4006 and 4015 are not in Discord's table. Mutations: every code from 4000 on stops; 4006 stops; a missing close frame stops |
| 3b | R | gw | closes that cross, built as exceptions because the timing cannot be forced: received 4004 with sent 1011 stops; received 1011 with sent 4004, and nothing received, do not | change 1 | AC-1 | red (first case). Mutation: `exc.sent` read instead |
| 4 | R | gw | one ERROR record per stop, with cause and remedy: 4004 "Reset Token", 4014 "MESSAGE CONTENT INTENT", 4013 `intents=`, 4011 "Remove the bot", 4010 and 4012 "Upgrade"; **no other record of cantus at WARNING or above**; a reason text sent by the gateway is in none of them | change 1 | AC-1 | red. Key words, not whole sentences. Mutations: 4004 and 4014 exchanged; the old "unexpected error" line printed as well |
| 5 | R | gw | 1100 sessions that reach READY or RESUMED and then end: still running, and the waits are **exactly** 1, 2, 4, 8, 16, 32, then 60 every time | change 2 | AC-2 | red: `OverflowError` at the 1025th. Mutations: exponent not bounded; the wait reset at RESUMED †; a wrap to 1 s at the 1024th |
| 6 | R | gw | (a) nine refusals, one READY whose session then ends with op 9 `false`, nine refusals: still running; the next refusal stops with one ERROR record that says "Wait" and "no other program". (b) nine refusals, READY, connection lost, **RESUME refused**, nine refusals: still running; the next stops | change 3 | AC-3 | red: stops at the tenth in all. Mutations: no reset at READY; the reset only where op 9 follows READY †; a refused RESUME counts †; stop at 9; stop at 11 |
| 7 | G | gw | after each of nine refusals one of: connection lost, 1000, 4000, op 7, op 9 `true`: still running; the tenth stops. And Discord closing right after op 9 (1000, 4000, 4009, connection lost): still a refusal, the tenth stops | change 3 | AC-3 | green today, except that waits differ. Mutations: op 9 `true` counts †; a resumable end resets †; another close code or a lost connection resets; a lost connection counts |
| 8 | R | gw | (a) op 9 `false` after READY: the next login is IDENTIFY, no RESUME, no `IDENTIFY rejected`; then nine refusals go on and the tenth stops. (b) exactly one WARNING, with the key words "logs in again" and "no other program", for each of: op 9 `true` after IDENTIFY, op 9 `false` after READY, op 9 `false` after RESUME, 1000 and op 7 before READY. (c) one WARNING, the old one, for 4000 before READY. (d) none for op 7 after READY, and none when `stop()` ends a session | change 3 | AC-3 | red: (a) RESUME and `IDENTIFY rejected (1/10)`; (b) none or the wrong one. (c) and (d) are green, guards. Mutations: the id is kept; it counts as a refusal (then the ninth stops); INFO instead of WARNING; the WARNING also at a stop |
| 9 | R | gw | N2: 4007 and 4009, each **right after READY** and each **in answer to RESUME**: the next login is IDENTIFY | N2 | AC-3 | red: RESUME. Mutation: the id dropped only after a RESUME † |
| 10 | R | gw | replaced clock, 26 simulated hours, the client still runs and no 24 hours hold more than 726 IDENTIFYs. 4000 before READY: gaps **exactly** 1, 2, 4, 8, 16, 32, 64, 120, 120. READY then op 9 `false`, and the same with sessions of 30 s: gaps at least these | change 4 | AC-4 | red when its turn comes, after slices 1 to 9: about 1445, 964, 1445 a day. Mutations: spacing 60; spacing 80 (above 1000); 120 s from the fourth attempt on; the wait reset at READY. The test ends as soon as a day holds more than 1000 |
| 10b | G | gw | the same clock, **counts only**: READY, op 7, a refused RESUME; **READY, connection lost, RESUMED, then op 9 `false`**; random ends with four fixed seeds: still running, at most 726 | change 4 | AC-4 | green when its turn comes: 723 and 723, with the design as with spacing 60. Mutations: the wait reset at READY (1001 within 0.8 h, first gateway); at RESUMED † (1001 within 0.8 h, second gateway) |
| 11a | R | gw | N1: many attempts, session gone, last IDENTIFY 30 s ago: the wait is 90 s | N1 | AC-4 | red: 60. Mutation: spacing 60 |
| 11b | G | gw | N1: the wait is 60 s when the last IDENTIFY was 10 h ago, when there is a session to resume, and when **a RESUME was refused just now and the last IDENTIFY was 10 h ago** | N1 | AC-4 | mutations: a plain cap of 120; a RESUME recorded as a login † |
| 12 | G | gw | a distinctive token is in no record of cantus's loggers at any level and in no `str` or `repr` of `last_error`, for every end in rows 1 to 9 | security | AC-5 | mutation: a message that includes the token |
| 13 | G | gw | a cancel during a wait and in the frame loop raises `CancelledError` out of `start()`; `stop()` in a session ends it without an exception, and in a wait after that wait. Not the opening handshake ("Left out") | ADR-0002 | AC-6 | mutation: the wait swallows the cancel. `test_exception_policy.py` runs unchanged |
| 14 | R | app | 4004: `connect()` returns, no exception, `channel.last_error` carries 4004; the bodies of `/health` and `/introspection` are the same as with a healthy bot; shutdown is clean | change 1 | AC-1, AC-6 | red: `connect()` runs on. Mutation: the stop raises instead of returning |
| 15 | R | docs | the page and its mirror promise no "IDENTIFY → READY" output; the pitfall names 4004, 4014, Reset Token and a restart of cantus, and which release brings the stop; retrying, the tenth `IDENTIFY rejected` in all and the 1025th loss stand only in the part about 0.7.1 and earlier; the quoted start of the message equals the one in the code | pages | AC-7 | red. The page also quotes the 0.7.1 log text, `Discord Gateway unexpected error: received 4004`, and the start of the new WARNING. Mutation: the start of a quoted message changed in the code |
| 16 | P | docs | both texts are true and read naturally in both languages; docstrings of `_realtime.py` | pages | AC-7 | judged at stage 6 against the code |
| 17 | P | docs | CHANGELOG `[Unreleased]`: an entry through `/tw-emoji-release-note`, which also says that a bot whose sessions Discord keeps ending no longer stops, and that a reconnect can take one to two minutes after several disconnects; it does not say "never offline", because a missing HELLO still hangs; the published 0.7.1 entry is unchanged | pages | AC-7 | judged at stage 6; `tests/docs/test_release_records.py` runs |
| S8-1 | S8 | process | wheel of the ticket commit in two fresh venvs outside every checkout, websockets 14.2 and 17.4; real `cantus serve`, the client replaced as in **app**: 4004, 4014, ten refusals, READY then op 9, op 9 `true`, 1100 short sessions, a healthy one, and **four refusals with real waits** (1, 2, 4 s) and the unchanged `_backoff_sleep`; terminal, `/health`, exit at Ctrl-C | all | AC-1 to AC-3, AC-5 | control: `cantus-agent==0.7.1` from PyPI, expected to retry and to go silent. The record names the skipped waits and the changed address. ("S8" marks a stage 8 run, not a test row.) |

**Existing tests.** None is expected to change. **websockets.** CI installs all extras and so 14.2; `tests/serve/channels` is also run by hand with 17.4 and recorded in the coverage report.

### Page text

The site follows `main`, and people on 0.7.1 read it. As on the TUI page since T-0052, the new behaviour is marked "the release after 0.7.1", and the advice for earlier versions stays. Only the pitfall and line 76 change.

Line 76, first sentence: "Once it starts, the bot flips from offline to online in your Discord client. cantus prints nothing when that works; if the bot token or the intent is wrong, it prints the close code (see [Common pitfalls](#_9-common-pitfalls))."

> - **The bot stays offline and the log says `Discord bot stopped`**: cantus stopped connecting; the rest of it keeps running. `4004` means that the bot token is wrong: Discord shows a token only once, so press **Reset Token** on the **Bot** tab and use the new one, also in any other program that uses the old one. `4014` means that MESSAGE CONTENT INTENT is not enabled on that tab. Fix the cause, then restart cantus. If the line says that Discord refused the login 10 times in a row, make sure that no other program uses this bot token, wait about ten minutes, then restart cantus once. Do not restart over and over: Discord resets the bot token after 1000 IDENTIFY calls (the bot's login request) in 24 hours, and cantus does not know about logins from earlier starts.
> - **The log keeps saying `there is no session to continue, so the bot logs in again`**: now and then this is normal, and the bot can be offline for one to two minutes. If it goes on, check whether another program uses the same bot token, and stop one of the two: their logins add up towards the 1000.
> - **You run cantus 0.7.1 or earlier, and the log repeats `Discord Gateway unexpected error: received 4004` or `received 4014`**: the causes are the ones above, but these versions do not stop. They retry both about once a minute, so stop cantus yourself; Discord's documentation does not say whether calls with a wrong token count towards the 1000. They also count from the start, whether or not the bot connected in between: after the 10th `IDENTIFY rejected`, or without any message after the 1025th lost or failed connection, the bot stays offline until you restart cantus. Stopping on `4004` and `4014` comes with the release after 0.7.1.

That a second program causes this line is not known; the page asks the reader to check and gives the reason that is certain.

zh-tw，第 76 行第一句：「啟動後，bot 在 Discord client 上會從 offline 變成 online。連線成功時 cantus 不會印任何訊息；bot token 或 intent 設定錯誤時，會印出關閉代碼（見[常見坑](#_9-常見坑)）。」

> - **bot 一直 offline，log 出現 `Discord bot stopped`**：cantus 已停止連線，其他功能照常運作。`4004` 代表 bot token 錯誤：Discord 只會顯示 token 一次，所以請到 **Bot** tab 按 **Reset Token**，改用新的 token；其他用到舊 token 的程式也要一起換。`4014` 代表 **Bot** tab 沒有開啟 MESSAGE CONTENT INTENT。改正原因之後，重新啟動 cantus。如果這一行說 Discord 連續 10 次拒絕登入，請先確認沒有別的程式在用這個 bot token，等大約十分鐘，再重新啟動一次。不要反覆重新啟動：24 小時內 IDENTIFY（bot 連上 Discord 時的登入請求）達到 1000 次時，Discord 會重設 bot token，而 cantus 不知道先前幾次啟動時登入過幾次。
> - **log 一直出現 `there is no session to continue, so the bot logs in again`**：偶爾出現是正常的，bot 可能會 offline 一到兩分鐘。如果一直出現，請檢查是不是有別的程式在用同一個 bot token，有的話停掉其中一個，因為兩邊的登入次數會一起算進那 1000 次。
> - **你用的是 0.7.1（含）以前的版本，log 重複出現 `Discord Gateway unexpected error: received 4004` 或 `received 4014`**：原因和上面相同，但這些版本不會停下來。這兩種情況大約每分鐘重試一次，請自己停掉 cantus；token 錯誤的登入算不算在 1000 次之內，Discord 的文件沒有寫。這些版本的計數也從啟動開始累計，中間連上過也不會歸零：第 10 次 `IDENTIFY rejected` 之後，或斷線或連不上累計 1025 次之後（沒有任何訊息），bot 會一直 offline，直到你重新啟動 cantus。遇到 `4004` 與 `4014` 就停止，是 0.7.1 之後的版本才有的行為。

The two anchors are checked against the built site.

## Not verified by any row

The real Discord (OQ-001): what it sends for a wrong token, whether such a login counts towards the 1000, what follows 4007. Windows. Waits of real length (recorded or simulated, not waited out). A `websockets` newer than 17.4.
