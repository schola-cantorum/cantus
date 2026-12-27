# T-0067 design and test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0067-discord-large-event.md` (the user's exception of 2026-12-24; AC-1 to AC-5). **Approved by the user on 2026-12-24**, see below. Written before any test or product code in this checkout.
Code: `cantus/serve/channels/_realtime.py`, class `GatewayClient`, at `ec8de4c`. Nothing else in `cantus/` changes.

"Tried out" below means: run in a throwaway copy with the design and a draft of the tests, websockets 14.2 and 17.4, macOS, Python 3.13. That copy is no part of the ticket; the tests are written again, red first, after the approval.

### The approval

The coordinating session asked the user on 2026-12-24: 「要核准 T-0067 的測試計畫，並維持 16 MiB 上限嗎？」 The user: 「核准，維持 16 MiB」 (relayed by that session). The plan was the one at `48aa82a`; only the statements about its approval have changed since.

Shown with the question: the message text; a summary of the rows; that the new line replaces the old one; that an event which takes more than about 20 to 40 s to arrive still leads to reconnects and is left alone here; and that the changed rows had not been run.
A row that has to expect something else than written here goes back to the user.

## Design

1. `_MAX_EVENT_BYTES: Final[int] = 16 * 2**20`, and `connect(self._gateway_url, max_size=_MAX_EVENT_BYTES)`. A message of exactly 16 MiB is accepted, one byte more is refused (rare edges below). It counts the bytes of the JSON text after decompression.
2. When a session ends because of that limit, one WARNING takes the place of the "unexpected error" line. Everything else in that branch stays: `last_error`, the session id, `attempts`, the wait.
3. No change: the retry, the counts, what stops the client. Dropping the session at such an end was rejected: it is not "as today", it costs an IDENTIFY, and a new login makes no event smaller.

### How the client knows that its own limit was the cause

**No close code was received, and the one sent is 1009:** `exc.rcvd is None and exc.sent is not None and exc.sent.code == 1009` on a `ConnectionClosed`.

Run with `own_limit.py`, output in `own_limit.txt`, websockets 13.1 (the lowest allowed), 14.2, 15.0.1, 16.0 and 17.4:

| End | `rcvd` | `sent` | `__cause__` |
|---|---|---|---|
| above the limit, also when the gateway closes with 4004 right behind it or sends it instead of HELLO | none | 1009 | 17.4: `PayloadTooBig`; **the others: none** |
| the gateway closes with 1009 itself | 1009 | 1009 | none |
| the gateway closes with 4000 | 4000 | 4000 | none |
| connection lost | none | none | none; 17.4: `EOFError` |
| the client closes for another reason, for example a missed heartbeat or ping | none | 1011 | not in `own_limit.py`; row 4 covers it |

- `__cause__` cannot be the test: only 17.4 fills it. The library's text is not used either; it differs with compression.
- After the client refuses a message it reads nothing more, so a stop code that comes behind it is not seen. The client meets it at the next login, as after op 7 (T-0066).
- **Both halves of the condition matter.** Without `sent.code == 1009` every lost connection, or every missed heartbeat, would be called a too large event. Row 4 guards that.
- **Known edge, not handled:** with compression, 14.2, 15.0.1 and 16.0 can cut a message that is one byte too long to exactly the limit instead of refusing it (it depends on the content; not seen with 2 to 11 bytes too many, 14.2, a sweep that is not archived here). The text is then no valid JSON, and the old
  "unexpected error" line comes. The client retries all the same. So the test of the exact byte runs without compression.
- **Known edge, not handled:** a compressed message of exactly 16 MiB that comes in pieces can be refused, because its last, empty piece still has a byte (`own_limit.txt`). The line then says "larger", which is off by that byte.
- **Known edge, not handled:** 17.4 also closes with 1009 when one message comes in more than 4096 pieces. The new line would then name the wrong cause.

### The message

Level WARNING, once per try, because `cantus serve` never shows INFO:

> `Discord Gateway: Discord sent an event larger than 16 MiB, the most that cantus accepts, so the bot cannot receive it. The bot reconnects and tries again. While this line keeps coming back, the bot misses events.`

- The only value in it is the limit. No text of the library, of the gateway or of the event goes in, and no token.
- It names no remedy.
- As with T-0066, the wording is not promised. The page quotes the start, and row 7 ties the two together.
- In the code the branch ends with its own `attempts += 1` and `continue`, so the old line keeps its place and indentation: tried out, with the old line in an `else` one mutation of T-0066 becomes a syntax error and proves nothing.

## Test plan

**gw** = `GatewayClient` against the fake gateway, in `tests/serve/channels/test_realtime_reconnect.py`, with its fixture that refuses every host but 127.0.0.1. `Outcome` gets two more fields: `events`, filled by `on_event`, and the `seq` and session id of every RESUME. The existing tests do not change.
**docs** = `tests/docs/test_discord_page.py`. Slices run in the order of the rows.

- Sizes are written out in the tests (`16 * 2**20`), never read from the code. Row 5 alone replaces the limit with a small one, so that 26 simulated hours do not send gigabytes.
- A test compares the type, length and a hash of a large event, never the event itself in an `assert`: pytest would print all of it in the CI log when the test fails.
- The event type is made up (`TEST_EVENT`), its content one long string.
- **Every session in a script ends by itself** (`LOST` or op 7) after the large event. Otherwise a wrong implementation that accepts the event waits for the 60 s timeout.
- Rows 1 to 3 run with and without compression. Without: `limit` and `limit + 1`. With: `limit` and `limit + 1 KiB` (the edge above).

| # | Kind | Seam | Test intent | Scope | AC | Boundary conditions and mutations |
|---|---|---|---|---|---|---|
| 1 | R | gw | READY, one event, op 7, for 2 MiB and for exactly 16 MiB: the event reaches `on_event` unchanged, one login, nothing at WARNING or above | limit | AC-1 | red: only READY arrives. Mutations: no `max_size`; a limit just below 2 MiB; one byte lower |
| 2 | G | gw | too large, too large again after RESUME, then the RESUME is refused (op 9 `false`), then READY and a small event: exactly four connections, logins IDENTIFY, RESUME, RESUME, IDENTIFY, waits exactly 1, 2, 4, 8, both RESUMEs with the same session id and `seq`, `events` is READY, READY and the small event | retry | AC-2 | green today, because the default limit refuses it too. Mutations: `max_size=None`; one byte higher; the client stops; the session is dropped; the wait does not grow; `seq` moves on at the refusal ‡ |
| 3 | R | gw | too large twice: **exactly one** record of cantus at WARNING or above per try, level WARNING, with "larger than 16 MiB", "cannot receive it" and "tries again", and without "1009"; `last_error` is the `ConnectionClosedError` with 1009 sent and nothing received; at any level, neither the token nor a piece of the event is in a record, its arguments, or `str` and `repr` of `last_error` | message | AC-3, AC-4 | red: the old line. Mutations: the old line instead; both lines; INFO; the token in the line; the library's text in the line ‡; `last_error` not set ‡; `max_size=None` |
| 4 | G | gw | three other ends print the old line and not the new one: the gateway closes with 1009; the connection is lost without a code; the client itself closed with 1011 and received nothing (built as an exception, as in T-0066's row 3b) | message | AC-3 | green today. Mutations: only the sent code is looked at; `sent.code == 1009` left out ‡; only "nothing received" is looked at ‡ |
| 5 | G | gw | simulated clock, 26 hours, limit 1000 bytes, READY itself too large every time: still running, **exactly** 726 IDENTIFYs in the fullest 24 hours, and `events` is empty | retry | AC-2 | 726 when tried out. Needs the name `_MAX_EVENT_BYTES`, so it is written after slice 1. Mutations: no `max_size` ‡; it counts as a refused login (stops at the tenth) |
| 6 | G | gw | T-0066's tests and its `mutations.py` against the new code | retry | AC-2 | tried out: its tests pass with 14.2 and 17.4; with 14.2, 63 of 63 mutation and test pairs are caught and every replacement still matches. In that run the control had two failures, both in an early draft of row 5; stage 5 needs a clean one |
| 7 | R | docs | page and mirror have exactly one point whose heading quotes the start of the line, `Discord sent an event larger than 16 MiB`, as the client prints it; it says that it comes with the release after 0.7.1, and names `sent 1009` for earlier versions | pages | AC-5 | red: no such point. Mutation: the start of the message changed in the code. T-0066's page tests stay green |
| 8 | P | docs | both texts are true and read naturally in both languages; the comments and docstrings of `_realtime.py` | pages | AC-5 | judged at stage 6 against the code |
| 9 | P | docs | CHANGELOG: one entry under `[Unreleased]`, "Fixed", through `/tw-emoji-release-note`; **only added**: the diff of the file has no removed line | pages | AC-5 | judged at stage 6; `tests/docs/test_release_records.py` runs |
| S8-1 | S8 | process | wheel of the ticket commit in two fresh venvs outside every checkout, websockets 14.2 and 17.4; real `cantus serve`, real waits; two new modes that send, after READY, (a) an event of 2 MiB and (b) one of 16 MiB + 1 KiB, again after every RESUME; and the mode `healthy` | all | AC-1 to AC-4 | control: `cantus-agent==0.7.1` from PyPI, expected to reconnect in both. ("S8" marks a stage 8 run, not a test row.) |

**Mutations.** They are added to the list in T-0066's `mutations.py`; its output goes to `reports/T-0067/mutations.txt`, so T-0066's record stays. An earlier draft of rows 1 to 5 was tried out with 14 mutations: all caught, on both versions, and the unmutated control passed. **Changed since, and not run yet:** rows 2 to 5 as they stand here, and the mutations marked ‡. They are run, with the control, in stage 5.
"The wait does not grow" is asked of row 2 only: in row 5 it never ends. The three scripts of T-0066 grow; its recorded outputs stay as they are and belong to the scripts as of `9e476b2`.

**Stage 8.** `stage8_bot.py` gets the modes `large-event` and `too-large-event`, and notes each event that arrives with its size. `stage8_drive.py` takes mode names as optional arguments and prints the arrivals. Without arguments it runs all modes. Outputs and record: `reports/T-0067/stage8/`.
Expected for the ticket build: (a) one login, the event arrives, no line; (b) five logins in about 15 s, one new line each. Both: `/health` answers 200, exit status 0 after Ctrl-C, no token in the output. In 0.7.1: five logins and the old line in both.

**websockets.** CI installs all extras and so 14.2. `tests/serve/channels` and the page test are also run by hand with 17.4, which a fresh `cantus-agent[serve]` gets, and recorded in the coverage report. **Existing tests:** none is expected to change.

### Page text

One new point in "Common pitfalls", **after** the one that begins "You run cantus 0.7.1 or earlier": that one speaks of "the two points above", and a point in between would make it false without any test failing.

> - **The log keeps saying `Discord sent an event larger than 16 MiB`**: one event is too large for cantus to receive. The bot keeps reconnecting, and as long as the line keeps coming back it misses events. The cause is not in your code, and cantus has no setting for this limit. The line comes with the release after 0.7.1. cantus 0.7.1 and earlier versions already keep reconnecting at a smaller event, and their log repeats `Discord Gateway unexpected error: sent 1009`; upgrade once that release is out.

> - **log 一直出現 `Discord sent an event larger than 16 MiB`**：有一個事件太大，cantus 收不下。bot 會一直重新連線；只要這一行還在出現，bot 就會漏收事件。這不是你的程式寫錯，cantus 也沒有可以調整這個上限的設定。這行 log 是 0.7.1 之後的版本才有的。0.7.1 與更早的版本遇到比較小的事件就會一直重新連線，log 會重複出現 `Discord Gateway unexpected error: sent 1009`；新版發佈後請升級。

CHANGELOG, for the skill to finish (the number comes with the pull request):

> - **Discord bot 收到較大的單一事件時，不再一直重新連線**：單一事件太大時，bot 會一直重新連線，也收不到之後的事件。現在單一事件最多可以收 16 MiB；超過時 bot 仍會繼續重試，並印出一行警告說明原因。

## Beyond the two decisions, or close to it

No contract surface changes: no public symbol, setting, CLI flag, endpoint or event field. `_MAX_EVENT_BYTES` is private. What the user should know when approving:

1. **The new line replaces the old one** for this case; it does not come in addition. A script that looks for `sent 1009` in the log no longer finds it.
2. **More memory for a large event.** Measured by the coordinating session on macOS: with an event of 15 MiB the process grows from 60 to about 157 MB at its peak and the event loop stands still for about 80 ms. The script is not archived here. The event then stays in the channel's queue until your code reads it.
3. **On a slow connection a large event still does not arrive.** An event that takes more than about 40 s to arrive, and perhaps one that takes more than 20 s, still leads to reconnects, with the old line. For 16 MiB that is a connection below about 3.4 to 6.7 Mbit/s (computed). The same holds today for smaller events on slower connections. A cure would be a third decision.

## Not covered

- **A slow connection** (point 3 above). `websockets` pings every 20 s and gives up when no answer comes within 20 s, and the answer waits behind the event. Run with both times scaled to 1 s: an event that takes 1.5 s arrives, one that takes 4 s ends with `sent 1011 … keepalive ping timeout`. The script is not archived here.
- The real Discord (OQ-001): how large its events get, whether it compresses them, and whether it really sends the same event again after RESUME, as its Gateway page says ("Resuming": missed events come again in order; read by the reviewer on 2026-12-24). Linux and Windows apart from CI.
- A gateway that does not close the connection after the client's 1009: the next try may start later (read, not run).
- An event above 16 MiB stays out of reach, by decision.
