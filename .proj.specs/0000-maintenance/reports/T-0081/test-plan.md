# T-0081 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0081-channel-pages-that-work.md` (lightweight path).
Status: **settled on 2026-12-29 by the committee that the user named (five models, 5 to 0), with six changes, all taken
in below. The user has not read this plan.** The coordinating session, which wrote the ticket's brief, collected the
answers and did not vote. It started the five members, as the user asked on 2026-12-28 and 2026-12-29. The brief gave the problem, the decided form, what to watch for and the limits.

Delegation: the user was asked on 2026-12-29 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」
and answered 「啟動，由委員會審定」; T-0081 was named in the same message (relayed by the coordinating session). Votes and answers:
`.proj.specs/_reports/committee-2026-12-29-test-plans/README.md`, section T-0081.

## Seams

- **S1, the page's script as a process.** The test takes the `# bot.py` block from the page, writes it to an empty
  folder and runs `python bot.py`, unchanged. A fake platform listens on loopback: `HTTPS_PROXY` leads every outbound
  HTTPS request of the script to it, and `SSL_CERT_FILE` makes the script trust its certificate. The proxy
  refuses every other host. Secrets are made up; the port is free and comes from `CANTUS_SERVE_PORT`.
- **S2, the text of the page** (shell blocks and sentences).
- **S3, `serve()` in process**, for what does not work today.

Discord at S1 needs one change from outside: the locked `websockets` 14.2 ignores `HTTPS_PROXY`, so a small starter
sets the gateway's address to the fake one before it runs the page's script. Without it a test would call
Discord. The published wheel's newer `websockets` needs no starter (stage 8).

## Changes by the committee

1. Row 8 differs per channel: LINE reads the whole request before it checks the signature, Telegram compares its secret
   header first. Every channel page that shows `cloudflared` is covered.
2. All code that handles one event stands inside the `try`. Row 3 adds an event with missing fields and an `answer()` that raises.
3. The script prints a fixed text and the kind of exception, not `repr(error)`. Row 3 puts a made-up secret in the exception and in the 400.
4. Row 4 also runs on Telegram, row 2 also on Discord.
5. A section on stage 8, below.
6. Windows: one run at stage 8, or the pages say that it was not tried and no longer say that the system does not matter.

The members would drop the `try`/`finally` in `main()` if rows 2 and 5 still pass; whether to do so was left to this ticket.

## Rows

As approved, with the changes taken in.

New file `tests/docs/test_channel_pages.py`, with its fake platform in a helper beside it. "Both" is LINE and Telegram.

| # | Kind | Seam | Test intent | Scope | Criterion | Boundary conditions |
|---|---|---|---|---|---|---|
| 1 | R | S1 | A signed webhook with a text message is answered at the platform's address, with the channel's token | both | 1 | two messages in turn; a webhook without a text message gets no reply; a wrong signature gets 401 and no reply |
| 2 | G | S1 | Ctrl-C ends the bot: status 0, no traceback, no secret in the output | both, Discord | 2 | POSIX signal; Windows is not covered. Mutation: do not catch `KeyboardInterrupt` |
| 3 | G | S1 | An event that cannot be answered is reported without its details, and the next one is answered | both, Discord | 2 | the platform answers 400; `answer()` raises; an event without its fields (LINE: in one batch with a good one); the exception and the 400 carry a made-up secret. Mutations: remove the `try`; print `repr(error)`; filter outside the `try` |
| 4 | G | S1 | The server answers while `answer()` is still at work; that message and the next then get their replies | both | 2 | the test's `answer()` waits for a file, not for a time. Mutation: call `answer()` without the thread |
| 5 | G | S1 | The start-up checks hold | both | 3 | no token: ends, names the variable; port in use: ends, says so, no traceback; `CANTUS_SERVE_AUTH_MODE=none`: `/health` still 401. Mutations: `Settings()` without the mode; the server started as a task and waited for |
| 6 | R | S1, S2 | The page's own `curl` block, run in `bash` beside the running bot, gets 200 and causes no request to the platform | both | 4 | a real message sent afterwards is the first request the platform sees, so no waiting time is needed; only the port is replaced |
| 7 | R | S2 | No shell block starts `scripts/worker.py`, nor `cantus serve` | LINE, Telegram, Discord; both languages | 1 | Google Chat keeps `cantus serve`: it is the only process there |
| 8 | R | S2 | Before the `cloudflared` command the page names the known issue as it applies to its channel and says to close the tunnel after class | every channel page with that command; both languages | 5 | order in the page, not only presence. LINE: reads it all before the signature, no size limit. Telegram: checks the secret header first; the sentence of LINE must not stand there |
| 9 | R | S1 with starter | An ordinary Discord message is answered; a bot's own message and a slash command cause no request | Discord | 1, 6 | fake gateway and fake REST endpoint |
| 10 | G | S3 | What the pages call broken is broken: Discord's handler answers type 5 and queues a payload without `interaction`; Google Chat's `send()` raises under `serve()` | Discord, Google Chat | 6 | the message of a failing test names the pages to correct. Mutation: assign `_app`; wrap the payload |
| 11 | R | S2 | The pages say it, and Google Chat's quotes the error the code raises | Discord, Google Chat; both languages | 6 | the quote is compared with the caught exception |
| 12 | G | S2 | Every page equals its zh-tw version in code and commands | all four | 8 | the existing `compare_pair_files`, which has not covered these pages; they pass today. Mutation: change one zh-tw token |
| 13 | P | S2 | Wording: interim, no promise, students write the handling, "not verified" where only the platform could tell | all four, both languages | 5, 6, 7 | stage 6 |

These tests run on Linux with Python 3.10 to 3.12 in CI, and on macOS here. They do not run on Windows.

## Stage 8

The scripts and the `curl` blocks are taken unchanged from the final pages and run outside the checkout, in a clean environment
with the published `cantus-agent[serve]==0.7.2`, against the fake platform: LINE and Telegram reply and self-test,
Discord replies without the starter. The record names the installed versions. `CANTUS_DOCS_BOT_PYTHON` names the
interpreter of that environment to the tests of rows 1 to 6 and 9. Windows: see change 6.

## Choices in the draft, all accepted 5 to 0

1. **The loop's task is created just before `server.serve()`**, not after the server has started. It finds an empty
   queue until then, because only the server's own route fills it. The literal order (start the server as a task,
   wait for `server.started`, then start the loop) was tried: with a port in use it ends in a long traceback.
2. **One file, an empty `Registry()`.** No `mytools/app.py`, no `PYTHONPATH`, no `cantus serve`. The tunnel then
   publishes no tool. The student's agent calls its tools itself.
3. **Discord loses its tunnel, interactions URL and `/ping` steps.** They lead only to what does not work, and
   ordinary messages need no tunnel, so the page would open a port for nothing. A section says what is missing.
4. **`bearer` stands in the script,** so an environment variable cannot switch it off.
5. The LINE and Telegram pages ask for 0.7.2, the version the form was tried with (now 0.7.1).

## Departure found at stage 6 (2026-12-29)

- **What the plan and the committee had assumed:** Discord sends slash commands over HTTP only, so they do not work with
  0.7.2 (choice 3, rows 9 to 11).
- **What was found:** Discord sends them over HTTP when the application has an Interactions Endpoint URL, and otherwise over the
  bot's own connection as `INTERACTION_CREATE`; the two exclude each other
  (<https://docs.discord.com/developers/interactions/receiving-and-responding>, read 2026-12-29). cantus puts every event of
  the connection on the queue, and `send()` has the form for the first answer. With the 0.7.2 wheel and the fake gateway,
  Python 3.13 and 3.10, `/ping` was answered. Over HTTP it stays broken. Nothing was run against Discord.
- **What changed:** the page names both ways and says to leave the URL empty. Row 11 checks that text. Row 9 gains a guard: a
  slash command over the gateway can be answered; it uses its own `handle()`, because the page does not teach it. Choice 3 stays with a
  corrected reason: ordinary messages need no tunnel, and the way that needs one is broken.
- **Decided by** the coordinating session on 2026-12-29, as an application of the committee's resolution that the page says exactly what
  works and what does not; no new vote. It checked the code itself and reports this to the user.

Added without a question, because they only check more: row 1 sends a sticker; rows 4, 5 (no token, port in use) and the
`python -c "import bot"` line of the pages also run for Discord; row 9 checks the bot's login; row 10 also pins that Google Chat's channel has no `queue_depth()`.

Added on 2026-12-29 at the request of the coordinating session, after it had verified the pull request: row 3, a LINE request whose list of events cannot be read (R);
row 11, Google Chat's step 8 promises no reply (G); and, as rows of their own, LINE's step 1 (R), the desktop quickstart's sentence on webhooks (R) and the variable
names on the four pages (G).

## Settled by the user, not by this plan

**OQ-026, K10** (a student's route without `require_auth` answers remote requests) reopens when "cantus offers a way to run a student's agent or
worker in the server". This plan had proposed to read it as not met; the committee's members read it as met, 3 to 2. **Answered by the user on 2026-12-29**
(「核准合入，九題都照建議」, relayed by the coordinating session): the condition is met, the risk was looked at again and is accepted. T-0079 writes that into
OQ-026. The pages keep the sentence that a route the student adds needs `Depends(require_auth)`.

## What was tried before this plan (2026-12-29, macOS arm64, local)

The published `cantus-agent[serve]` 0.7.2 with uvicorn 0.58.0 and FastAPI 0.170.1, real processes, drafts of the scripts,
the fake platform of S1 with no starter:

| Case | Result |
|---|---|
| LINE, Python 3.13 and 3.10 | two messages, two replies; wrong signature 401; Ctrl-C: status 0 in 0.3 s, no traceback |
| LINE, platform answers 400 once | one line printed, the next message answered |
| LINE, `answer()` takes 2 s | the server answers another request in 0.01 s; Ctrl-C waits for `answer()`, and that message gets no reply |
| LINE, port in use / no token | ends with status 3 and "address already in use" / status 1 and the variable's name |
| LINE, webhook without a message | 200, no connection to the platform |
| Telegram, Python 3.13 | answered; wrong secret 401; Ctrl-C: status 0 |
| Discord, Python 3.13 | an ordinary message answered, a bot's message not; Ctrl-C closes the gateway with 1000; a slash command gets `{"type":5}` and nothing else |
| Google Chat, in process | `send()` raises `RuntimeError` under `serve()` |

Not tried: Windows, Linux, a real platform, a real tunnel, a real agent in `answer()`.

# Coverage report

On `50239c7`, 72 tests in `tests/docs/test_channel_pages.py`. Mutations: `mutations.txt`, 34 run, 34 caught, every control clean.

| Row | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|
| 1 | 2 | red first: no block `# bot.py` on the page | 1 | images and stickers are skipped, not answered |
| 2 | 3 | mutation on three pages: Ctrl-C not caught | 2 | Windows. An earlier run was vacuous, see `stage6.md`, L12 |
| 3 | 10 | red first: LINE's list of events that cannot be read; mutations: errors not caught (three pages), `repr(error)` printed (three), the filter outside the `try` (LINE, Telegram), the list outside the `try` | 2 | `StopIteration` from `answer()` on Python 3.10 and 3.11 (`stage6.md`, L10 of the review after the verification) |
| 4 | 3 | mutation on three pages: no thread | 2 | |
| 5 | 8 | mutations on three pages: `Settings()` without the mode; the server started as a task | 3 | a refused non-loopback host: `serve()` checks it, and its own tests cover it |
| 6 | 5 | red first: the made-up message reached the platform | 4 | |
| 7 | 6 | red first: no `python bot.py`; `cantus serve` and `worker.py` on the pages | 1 | commands in brackets or quotes |
| 8 | 8 | red first; mutation: LINE's sentence on the Telegram page | 5 | |
| 9 | 2 | red first; mutations: answers bots too; another callback address | 1, 6 | Discord itself |
| 10 | 2 | mutations in `cantus/`: the payload wrapped; an app set on Google Chat's channel | 6 | "`send()` has no form for the later reply" |
| 11 | 6 | red first, for Discord twice (the departure); mutation: Google Chat's step 8 promises a reply | 6 | |
| 12 | 4 | mutation on every page | 8 | prose: row 13 |
| 13 | - | stage 6, both axes and seven reviews of the fixes | 5, 6, 7 | |
| LINE's step 1 | 2 | red first; mutation: the channel is made in the console | - | whether the steps work: nobody clicked through them |
| desktop quickstart, webhooks | 3 | red first; mutation: hands the URL to a webhook | - | |
| variable names | 8 | mutation: a misspelt name | - | |
