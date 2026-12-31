# T-0085 test plan (settled by the committee)

Ticket: `.proj.tickets/0006-token-recipient/T-0085-client-keeps-its-token.md`. Base: `68e8193`, with T-0080 in it. Rules: `../../ticket-rules.md`; readings are its section 2. The challenger's objections to draft 1 and the answers: `challenger.md`.

**Who settles it:** the committee. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table with 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, relayed by the coordinating session; T-0079). What the brief to the author held: the epic, the committee's decisions of 2026-12-29 and "its test plan first"; no design and no row of this plan. **The user has not read it.**

**Settled 2026-12-29 at `37d1ad0`:** approved 1 (Opus), approved with changes 4 (Astra, Sol, Neon, Sonnet); record: `.proj.specs/_reports/committee-2026-12-29-t-0085/`. The four changes are in the text below:

1. The report goes through `App.exit(self, …)` itself, past an `exit()` that a subclass overrides, and `_leaving` is not set: point 2, row 12b.
2. Rows 9 and 10 cover every place of TR-37: the HTTP client made at a request; TLS handshake, write and read.
3. Row 14: no variable and no colour in the report of a CSS mistake.
4. The guard of `error_console` acts only when Textual prints: point 3, row 17b. So nothing public changes beyond the spec.

Of the three open points: the thirteenth way stays a named risk (3 to 2), which T-0089 names to the user; the lost text of `set_styles()` is accepted (5 to 0).

## What changes

1. **The token.** `IntrospectionClient` reads its variable once, in the step that checks it, and builds the header from that one value. A small private object holds it; its `repr` has no token. Requests no longer look at the environment for it, so a request can no longer raise because the variable went bad.
2. **The report.** `CantusTUI` makes the report in place of Textual's `_fatal_error`: Rich's traceback without variables, turned into text when it is made (reading 13), and handed over through Textual's public `App.exit(self, result, 1, report)`, not through `self.exit`, which a subclass can override; `_leaving` stays as it is. Of Textual's private names only `_fatal_error` is needed. A result that the app has already is passed on.
   An exception with `__rich__`, which Textual hands to `panic()`, takes the same way. For Textual's own errors that draw themselves the drawing follows as plain text (reading 11). The terminal rings as before.
3. **The last line of defence.** `App.error_console`, a public attribute, is where Textual prints at the end. The app puts a console of its own there. **It acts only when Textual itself calls it,** which it sees from the module of its caller: Textual's reports at the end are the only thing that Textual prints there. Then it prints what the app itself has put in line (its report, the texts of `panic()` and `exit(message=)`),
   told apart by identity, and for everything else LEFT-OUT, on one line whatever the width. An error while it prints does not leave `run()`. What a program prints there itself is printed as before.
4. **The note** of Textual about more errors reads `NOTE: 1 of 2 errors shown.` (reading 20: without `textual run --dev`).
5. **Textual's log:** an error that a pane catches is logged by its type only.

Not changed: how exceptions leave the client (`_without_values`), and `_Kept`. Masking and escaping are T-0088's, so until then a token that a **server** sent can stand in a message, as in 0.7.2.

**Interface.** The spec and the readings were approved by the user with #136. Nothing public changes beyond them.

## Measured before this plan

- `probes/hooks.py.txt`, Textual 8.0.0 and 8.2.8, thirteen ways to end, a small app built as above: errors in the app's own handler, in a callback, a timer, a worker and two workers; `panic("…")` and `exit(message=)`; two mistakes in CSS; a report that Textual queues past us; our method gone; `_close_messages_no_wait` gone. **Every one ends with its status and without variables**; the last two but one give LEFT-OUT.
  **The thirteenth does not:** if a later Textual handed a report of its own to the public `panic()`, the variables would be printed ("Risks").
- A wrong value in a stylesheet leaves `<textual.css.stylesheet.StylesheetErrors object at 0x…>` as its message. That is what reading 11 is for.
- `probes/stderr.py.txt`, on 0.7.2: when stderr cannot take the report, `UnicodeEncodeError` or `OSError` leaves `app.run()`.
- On 0.7.2 two runs with **the same** token print different reports, because of the address of an object among the variables.
- `../probe/baseline.txt`: the crash cases and `k5-two-clients` fail on 0.7.2, `real-server` and `control` pass.

## Rows

New files: `tests/tui/test_token_kept.py` (K) and `tests/tui/test_crash_report.py` (C). "In a process": a program of its own through `run()` of `test_crash.py`, `app.run(headless=True)`, 200 columns. **Canary:** a random word in the path of the URL, which the client's `repr` shows, so 0.7.2 prints it with `self` in every report with a frame of the client; a frame of the app or of a client of one's own gets a local variable with it.

| # | Kind | Test intent | Where | AC, TR, finding | Boundary conditions, control or mutation |
|---|---|---|---|---|---|
| 1 | R | Two clients, the variable changed in between: each server gets its own token, whatever the order of the requests | K, loopback servers that keep the head | AC-05, TR-30, 32, 34 | `bearer`, `api-key`; A, B, A; all three calls; then the variable removed, emptied, and made one that cannot be sent |
| 2 | R | A client made without a token never sends one | K | AC-05, TR-31 | variable unset, empty, set afterwards. Green today: mode `none`. No header of either mode |
| 3 | R | The variable is read once | K | AC-05, TR-33 | an environment that gives another value each time: what was checked is what is sent. 0.7.2 reads three times before the first request |
| 4 | G | A token that cannot be sent is refused when the client is **made**, with the line of 0.7.2 | exists: `test_crash.py`, REASONS; `test_no_secret.py`, nine forms, two modes | AC-05, TR-33, 64 | Mutation: the check moves to the first request |
| 5 | G | Proxy settings are read at every request to another computer | K | AC-05, TR-35 | the name `server.invalid`; a proxy set later gets the request. The existing test uses `127.0.0.1` and ends with T-0086. Mutation: the HTTP client is made once |
| 6 | R | `CantusTUI(url=…)` uses the token of the moment it runs, and keeps it | K, headless | AC-05, reading 16, C2-5 | two apps made with two tokens and run one after the other (green today); changed while one runs (red) |
| 7 | G | `timeout` behaves as in 0.7.2 | exists: `test_client_deadline.py` | reading 16, C2-6 | Mutation: the check of `timeout` comes after the token |
| 8 | G | Neither `repr(client)`, `str`, `repr(vars(client))` nor the `repr` of any value there, one level down, has the token | K | AC-06, TR-36, V2-19 | the token `~`, and 32 characters with `+ / = ' " \ . ~`, also as `repr` and percent-encoded. Mutation: the header is kept in a plain `dict` |
| 9 | R | A report has the type, the place and no variable, and no URL | C, in a process | AC-06, TR-37, reading 19, K2-11 | every point of `CRASHES` in `test_crash.py` with its modes, and the HTTP client made at a request, TLS `do_handshake`, `write` and `read` (the injections of `test_no_secret.py`); built in and with an `IntrospectionClient` as `client=`; the app's own code; a client of one's own. No canary, no host, no path. **Control:** Textual's report (our method and console taken away) has the canary |
| 10 | R | Two runs that differ in the token only, in the login of the URL only, or in that of a proxy only, print the same report | C, in a process | AC-06, TR-37, reading 14, K2-6 | tokens as row 8; every place of row 9; `poll_interval` 60 and the break before `r`, so that the same request fails; the same port. **Red for the variables, not for the token** ("Measured"). **Control, which is the proof for the token and the login:** with `_without_values` switched off and an exception of the library that carries them, the two runs differ |
| 11 | R | When Textual prints a report of its own, LEFT-OUT stands there on one line, status 1 | C, in a process | AC-06, TR-38, V2-13 | our method gone; there and not called; Textual queues a drawing past it; with 200 and with 80 columns |
| 12 | R | When our report cannot be made, LEFT-OUT, status 1, and the program ends | C, in a process | AC-06, TR-53 | Rich's `extract` raises; `__notes__` is `5`, which fails when the report is drawn; each in the app and in a worker. An exception whose `str` raises gets a report: Rich copes with it |
| 12b | G | A subclass whose `exit()` does not call `super()` still gets the report, status 1, and the program ends | C, in a process | AC-06 | in the app and in a worker. The committee asked for a red row; it is green today, because Textual does not call `exit()` for a crash. Mutation: the report goes through `self.exit` |
| 13 | R | An exception with `__rich__` of the student's own gets our report, not its drawing | C | AC-06, TR-54 | raised in the app: red; in a worker: the drawing is not printed today either, red for the variables |
| 14 | G | A mistake in CSS still says what is wrong and where | C | TR-54, reading 11, R2-2 | the table below; no canary and no colour code. Mutations: only the message, which gives an object's address; the error is handed to `panic()` directly |
| 15 | G | The place where an exception was raised first is in the report also when a worker failed | C | TR-54 | both groups of workers. Mutation: the report is made from the exception that Textual hands over |
| 16 | R | A crash before `on_mount` | C | AC-06, TR-55 | in `compose()`, with and without `client=`. (A mistake in `CSS` is row 14) |
| 17 | G | What a subclass prints with `panic("…")` and `exit(message=…)` is printed as before | C | AC-06, TR-39 | a text, a Rich `Text`, a Rich `Traceback` of its own; the status. Mutation: only our report is let through |
| 17b | G | What a program prints to `app.error_console` itself is printed as before | C | TR-39 | a `str`, a Rich `Text`, a Rich `Traceback` with variables; before the run, while it runs, in `on_unmount`, after it. Mutation: the caller is not looked at |
| 18 | R | More errors than one: the first report and the note above | C | TR-56, reading 20 | two of ours; a `panic()` text and an error. The number stands there today (`test_background.py`, `1 of 2 errors shown`), red is `textual run --dev` |
| 19 | G | Ctrl+C from outside ends as before | C, in a process | TR-57 | a real SIGINT, compared with `main` before this ticket; without variables. POSIX. Mutation: `KeyboardInterrupt` is caught in the app |
| 20 | R | A program that puts a plain Rich console into `error_console` gets the same report without variables | C | AC-06, TR-58 | Mutation: the variables are taken out by our console and not by the report |
| 21 | R | stderr that cannot take the report: status 1, and nothing leaves `run()` | C, in a process | reading 13, C2-10 | a stream that raises `OSError`; ASCII with `strict`; closed (green today) |
| 22 | G | `run_test()` raises the first exception itself | exists: `test_background.py`, `test_client_deadline.py` | reading 13, C2-10 | the docstring says that its message is as it was. And a result that the app had before the crash stays, as today. Mutations: our method skips Textual's bookkeeping; the result is dropped |
| 23 | R | What a pane's failure writes to Textual's log has the type and not the message | C, with a log handler | AC-08, TR-52 | the message holds a random word. The line "while leaving" stays |
| 24 | G | An answer nested 3000 deep does not keep a crash from ending the app | exists: `test_crash.py` | AC-06 | Mutation: Textual's report **and** no `_Kept`; from Python 3.12 on the app then does not end. Its last assertion ("no `FetchResult(`") goes, because it cannot fail any more |
| 25 | R | The pages have LEFT-OUT in the table of lines and say what a report holds from 0.7.3 on; the advice for 0.7.2 and 0.7.1 stays | `tests/docs/test_tui_page.py` | AC-10, TR-70, 76, R2-1 | en, zh-tw; the line is compared with the program |
| 26 | P | the texts below | - | AC-10 | - |

**Row 14, what has to be in the report** (Textual 8.2.8, read):

| Mistake | in `CSS` or `DEFAULT_CSS` | in `set_styles()` |
|---|---|---|
| unknown property, wrong value | the class, the line and column, the line of CSS, Textual's sentence (`StylesheetParseError`, which has a drawing) | the name of the property and Textual's sentence: a `DeclarationError` has no drawing, so its message. **Less than today:** the text given to `set_styles()` was a variable |
| a `{` too much | as above (`TokenError`) | the same; also when it happens in a worker |

### Tests of 0.7.2 that change on purpose

| Test | Now | Because of |
|---|---|---|
| `test_crash.py::test_a_crash_prints_its_traceback_without_a_secret` | the assertion "with its variables" goes; row 9 takes its place | D9 |
| `test_crash.py::test_without_the_replacement_the_same_crash_prints_the_secrets` | its secrets came from variables. It becomes the control of row 10 | D9 |
| `test_crash.py::test_an_answer_that_cannot_be_printed…` | its last assertion goes (row 24) | D9 |
| `test_crash.py::test_the_app_ends_with_the_reason…[later]` (6) | removed; rows 1 and 6 have the new behaviour | D6, TR-34 |
| `test_no_secret.py::test_a_token_that_can_no_longer_be_sent_is_refused` (6), `test_a_reason_that_cannot_be_put_into_words_shows_nothing[True]`, `test_client_deadline.py::test_a_token_that_becomes_unusable…` (3) | removed, as above | D6, TR-34 |

The controls of `test_no_secret.py` stay. They print every variable with a tool of their own (`leaks.shown`) and guard what other tools print, such as a notebook. Two of them want the token in a frame of httpx while the client is made, so the step that tries the URL goes on building a request with the header. A test that is not named here and breaks is a finding: it is named, with the row, before it is changed.

### Mutations for the R rows, after they are green

The token is read at each request (1, 3); a missing token is looked up later (2); the holder's `repr` shows it (8); `show_locals=True` (9, 20); the report has the client's URL (9); LEFT-OUT with status 0 (11, 12); identity becomes type (11); the report is drawn at the end and not when it is made (12); an error of the console is let through (21); the message is logged (23). Each names the assertion that has to fail. All run again after review fixes.

## Texts (row 26)

- `docs/site/tui.md` and its mirror: the paragraph on a crash and the list "These can still be in it" (a password in `--url` leaves it; a token that a server sent stays until T-0088), LEFT-OUT, "from version 0.7.3 on" with what holds for 0.7.2 beside it; the warning about tokens, item "On the screen", where it speaks of a crash; Python: set the variable first, make a new client for a new token; two dashboards in one program (reading 16).
- Docstrings: `client.py` (the module: "never stored on the client"; `_without_values`: "Textual prints them all"), `IntrospectionClient` (when the token is read; no `ValueError` at a request for it), `app.py` (`_Kept`, `on_unmount`), `CantusTUI` (the report, `error_console` and that a console of one's own there is not guarded in later versions of Textual, `run_test()`), `run_tui`.
- The contract list in the ticket's Comments: items 3 and 9 of section 4, LEFT-OUT, the note, a CSS mistake without colour, the text of `set_styles()`, the log.

## Stage 8

The ticket build, in the three environments of the matrix, section 5, with `2580608` as the control: the cases that `ticket-rules.md`, section 3, gives to this ticket. By hand, once with the oldest Textual (V2-12): rows 11 to 21 with 12b and 17b.

## Risks and what stays open

- **A later Textual 8.x** that no longer calls `_fatal_error`: LEFT-OUT, safe but useless for finding a mistake. One that hands a report of its own to the public `panic()` or `exit(message=…)`, or prints through another console than `error_console`: the variables are printed, and 0.7.3 is the last release for Python 3.10 and 3.11. Holding that back would also hold back a `Traceback` that a student prints on purpose (TR-39), so it is named and not built. The weekly run with new packages (T-0072) would show both.
- A client of one's own whose `aclose()` raises while the app ends still replaces the report with its own exception, as in 0.7.2.
- A student who changes `CantusTUI` no longer sees the values of variables. Decided (Q5); the page says how to get one: catch the exception and print it.
- T-0080's rows on "one whole traceback" and on SIGINT (`tests/tui/test_leaving.py`) are run with this ticket's code before stage 6.

## Changes since the approval

No row went. The rows as approved stand above; what differs, found while writing them or by the reviews (`stage6.md`, `../../review/security-T-0085.md`):

- **"What changes", point 2:** beside `_fatal_error` one more of Textual's private names is used: `_exit_renderables` is read, so that the words of `panic()` are known; without it they become LEFT-OUT.
- **Point 3:** "calls it" leaves out what Textual calls for a program (callbacks, thread workers) and looks past Rich's own frames. `log()` is guarded as well.
- **The thirteenth way** ("Measured", "Risks") is as the committee left it, a named risk. The first code refused every report that Textual hands to `panic()`, and with it a student's text from `call_later` or a thread. Now `panic()` looks for an exception and not for its caller. The way is used today: when the thread that reads the keyboard fails, Textual 8.2.8 hands a traceback to `panic()` through a callback. It has no variables, and the status is 0 as in 0.7.2. The same risk holds for `exit(message=…)`, and for a report that is printed through `call_later()` or a thread.
- **Rows 5 and 7:** the mutations are the approved ones since the reviews; before, others stood in their place.
- **Row 7:** a wrong `timeout` and a wrong token together had no test. It has one.
- **Row 9:** every place with a client that was given, but for the four in the constructor, where there is no client to give; and a client of one's own that fails.
- **Row 10:** the pairs run with `api-key` only; row 9 has the modes.
- **Row 14:** the first tests did not look for the line, the column and Textual's sentence, and their check for colours could not fail. Both repaired.
- **Row 19:** the approved mutation cannot be made on Python 3.13, where no `KeyboardInterrupt` arrives. In its place the app takes the signal itself and ends with another status.
- **Row 26:** the item "On the screen" of the page speaks of 0.7.1 only and is still right; not changed.

- **Row 10:** the exception of the library carries the token and the logins in every pair, not only in the control. Without that, a client that lets the exception out survived (mutation). Both runs of a pair differ in everything at once: the token (`~`, and 32 characters), the login of the URL and that of the proxy.
- **Row 10:** the test waits until the app is idle before it breaks something. With a fixed wait another request failed now and then, and the reports differed by its place.
- **Row 12:** "Rich's `extract` raises" is done to our report only. Textual asks Rich for its log before it calls us; when Rich fails there, the worker never ends, as in 0.7.2.
- **Row 18:** with `TEXTUAL=debug` as planned, in a test of its own.
- **Row 19:** a comparison with the same app without our report, in every run; Python 3.13 ends with status 0. The test sets the usual handler of SIGINT itself: a shell starts background jobs with the signal ignored, their children inherit that, and then the app never hears of it.
- **Row 21, closed stderr:** the first run of that test did not end after four minutes and was stopped by hand; more than 80 later runs were clean, 60 of them in a row after the reviews, and it has not come back. The cause is not known, so it stays a risk: a crash with a closed stderr might not end. The test now ends by itself after 20 s and prints where every thread stands.
- **Row 22:** a test for a result from before the crash is new (`test_a_result_from_before_the_crash_stays`).
- **Row 24:** with the variables put back and `_Kept` gone, the app still ends, with LEFT-OUT. So the danger that this test was made for is over; the mutation is caught by the missing report.
- Two sentences of the page are quoted by `tests/docs/test_version_sentences.py`; they keep their words.
