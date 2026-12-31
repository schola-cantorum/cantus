# Spec: TUI availability

- Epic: `0005-tui-availability`
- Status: revised after review round 1 (`review/round-1.md`), for round 2
- Source of truth for rows and criteria: `traceability.md` (this spec is derived from it, and its
  section 1 defines the terms used here)
- Requirement: `requirement.md` (stage 1, confirmed 2026-12-22)
- Baseline: `main` `e4d6957`; the contract changes are stated against release 0.7.1
- Release: a release after 0.7.1. The user chooses the version when it is prepared (`requirement.md`,
  open question); the release passes ADR-0013's gates.

## Problem Statement

A teacher or student watches a `cantus serve` with `cantus tui`. The server, or something between it
and the TUI, can be slow, broken or hostile, and today the TUI suffers with it. If an answer arrives
one byte at a time, no key works, not even `q`, at startup, after `r`, and while moving through
Sessions. A small compressed answer can expand to hundreds of megabytes. 45 kB of dataflow can
become a million lines, and 250 kB of tiny items freeze the screen for seconds. While a refresh is
waiting, selecting another run can end with the Inspector showing the first one again. All were
measured (`requirement.md`, E1–E11; `reports/stage8-probe/`).

## Solution

`cantus tui` stays usable whatever a server does with time and size. Keys work while it waits. Every
request has five seconds in all, every answer at most 1 MiB, and every table and text pane at most
1000 rows or lines, with the number left out beside the pane's title. Health and the Inspector say
what went wrong in their own words: timed out, too large, compressed. The Inspector shows the run that is selected, or that it is
loading, and never the previous run's steps under a new selection. A token that cannot be sent is
reported plainly, and neither that nor a crash prints it.

## User Stories

1. As a teacher watching a slow server, I want every key to keep working, so that I can switch tabs,
   pause or quit without killing the terminal.
2. As a student whose tunnel is slow, I want to be told that a request timed out rather than that the
   server is unreachable, so that I look for the right problem.
3. As a teacher connecting to a student's server, I want oversized and compressed answers refused
   with a clear message, so that no server can use up my computer's memory.
4. As a user of a server with very long lists, I want the first 1000 entries and a count of the rest,
   so that the screen stays quick and I know that something is missing.
5. As a user moving through Sessions, I want the Inspector to follow my latest selection and to say
   when it is loading, so that I never read one run's steps as another's.
6. As a user, I want `q` to leave cleanly even in the middle of a request, so that my terminal is not
   left with an error.
7. As a student who pasted a wrong token, I want a clear message and a failing exit status, so that I
   can fix it without showing the token to anyone.
8. As a student who builds on `CantusTUI` or its client, I want the changed behaviour listed in the
   migration guide, so that I can adapt my code.

## Acceptance Criteria

T is the client's deadline: 2 s in tests of the client, 4 s where a criterion speaks of T/2. "Held"
means that the test holds the answer back; "at once" is defined in traceability section 1.

### Client: time

- **AC-01** Each of the three requests returns `TIMED_OUT` no earlier than T and no later than T + 1 s
  when it was connected and the whole answer has not arrived by then, whether the server is silent,
  sends its headers or its body slowly, or never pauses for long, and on a reused connection too; an
  answer complete before T is a normal result. T is 5.0 s by default, and a `timeout` that is not a
  finite number above 0 raises `ValueError`. (TR-01–05, TR-69–70)
- **AC-02** A request that was not connected by T returns by T + 1 s with an `error` that starts with
  `ConnectTimeout: `, through an HTTP proxy too. That result, a refused connection and a connection
  that breaks in mid-body have `status` `None` and are shown as unreachable. (TR-06–08, TR-68)

### Client: size and encoding

- **AC-03** A body of 1,048,576 bytes is accepted and one of 1,048,577 bytes gives `TOO_LARGE` with the
  answer's status, for each request, with or without `Content-Length`, and for error answers and a
  404 trace too. The client counts what it receives, not what is declared, and stops reading: it
  answers in less than T/2 when the server then goes silent, and a server offering 100 MB cannot send
  20 MB of it. It keeps no cookies. (TR-09–14, TR-71)
- **AC-04** Each request asks for `Accept-Encoding: identity` only. An answer whose `Content-Encoding`
  names anything other than `identity` gives `COMPRESSED` with the answer's status, whatever that
  status is, in less than T/2 when the body is slow. (TR-15–18)

### Panes

- **AC-05** For all 49 pairs of traceability TR-19 the Health pane shows the texts of traceability 2.2
  and of 0.7.1, the same for every status, and `— down (server unreachable)` only when both requests
  were unreachable. A failed `/introspection` leaves the panes it feeds unchanged, except Health.
  (TR-19–20, TR-72)
- **AC-06** Below the run's header the Inspector shows the text of traceability 2.2 for a trace that
  timed out, was too large, was compressed or was unreachable, the same for every status. (TR-21, TR-72)

### Background work

- **AC-07** While any one request is held, at startup, after `r`, after a cursor move or after Enter,
  the keys `1` to `5`, `p` and `q` take effect; after `r` and after a cursor move `Down` also moves the
  cursor of the focused Sessions table. At startup Health shows `(connecting…)`. When the first
  `/introspection` fails, no trace is asked for and the next refresh fills the panes. (TR-22–24, TR-73)
- **AC-08** At most one refresh and one Inspector request are in flight. `r` or a tick during a refresh
  sends nothing; after the refresh ended, in whatever way, the next one starts a new refresh. A held
  Inspector request does not stop the timer. While paused, a refresh in flight still draws, ticks send
  nothing, and `r` and selections work. A subclass's own exclusive workers do not disturb either.
  (TR-25–29, TR-74)

### Selection and the Inspector

- **AC-09** A selection sends one trace request and cancels the one in flight; an answer to an earlier
  selection is never drawn, also when two rows share an id. Enter opens the Inspector tab. A rebuild is
  not a selection: after a refresh one request is sent for the run under the cursor, or none when that
  run's request is still in flight, and no `(loading…)` is drawn for it. The cursor stays on its row
  while that row has the same id, and otherwise follows the id. The header always shows the values of
  the row under the cursor. (TR-29–37, TR-75–76)
- **AC-10** At once when another run is under the cursor, by a selection or a rebuild, the Inspector
  shows that run's header with `(loading…)` and no line of the previous trace, and one request is sent;
  Enter on the row already shown keeps its content until the new answer. For a row without a usable id
  it shows `?`, and for no row at all `(no session selected)`, both without a request. (TR-38–43)

### Lists

- **AC-11** Sessions, Tools and Queue draw the first 1000 items in order. When there are more, the pane's
  title in its top border ends with ` · N hidden` with the exact N, readable without scrolling on a
  terminal of 140×40 and of 80×24, and it goes when the reason goes. Health's counts and the `active`
  mark still use the whole list. (TR-44–48, TR-77)
- **AC-12** `format_replay` and `format_dataflow` return at most the first 1000 lines and then
  `… N more not shown` as one more line, and the title of their pane shows the same N as in AC-11;
  dataflow counts node and edge lines together. In an edge line the edge's label and the target are cut
  to 80 characters; no other value is shortened. The worst cases of traceability TR-51, TR-80 and
  TR-81 take less than 1 s each on the CI runner, and TR-78's output stays under 1.1 million
  characters. (TR-45, TR-49–52, TR-77–81)

### Quitting and crashing

- **AC-13** `q` or `ctrl+q` with a held request ends the app with return code 0, cancels the request, then
  closes the client once, and sends nothing afterwards. Cancelling a client call before the TLS
  handshake ends, before the headers or in mid-body raises `CancelledError` within 1 s and closes the
  connection within 1 s, on every Python version CI runs. (TR-53–54)
- **AC-14** An unforeseen exception or a `MemoryError` from the client still ends the app, with return
  code 1, and `cantus tui` then exits with status 1. The traceback printed for a crash while connecting,
  sending, reading or decoding does not contain the token, for `bearer` and `api-key`; the run counts
  only if the output has a `cantus/tui/client.py` frame with local variables and the control of TR-56
  does print the token. An unusable token makes the command
  print the message of traceability 2.4 and exit with status 1, and makes the client raise `ValueError`;
  neither shows the token. (TR-55–56, TR-82–83)

### Documentation and records

- **AC-15** The TUI page and its zh-tw mirror hold the lines and statements listed in traceability TR-57
  to TR-59, the quoted ones exactly as drawn, which `tests/docs/test_tui_page.py` checks. Every
  third-party module that `cantus/tui/` imports is declared by the `tui` extra. (TR-57–60, TR-84)
- **AC-16** `CHANGELOG.md` under `[Unreleased]`, and the migration guide in `docs/migrations/` from 0.7.1 to
  the release that carries this epic, name every item under "Contract surface" below. Both are written
  after T-0042 is on `main`, by the ticket stage 4 names for it; the epic does not close without them.
  (TR-61)

### Real terminal (stage 8, ticket build)

The harness is `reports/stage8-probe/`, on Python 3.13 unless a criterion says otherwise. The record
names the commit, the machine and the versions, and keeps the captured screens; slower machines are
promised no number. "Handled within 1 s" is each single press, over at least 20 digit presses per
scenario at the default poll interval, plus `q`.

A scenario is **not verified**, and stays open, when `control` did not pass in the same run or when the
server's log lacks the request the scenario is about (the harness prints `VACUOUS`). A text or a
notice that does not appear in a scenario that was verified is a **failure**.

- **AC-17** Against a server sending one byte a second, at startup (`/introspection` and `/health`),
  after `r`, after a cursor move and after Enter, every press is handled within 1 s, and the text of
  traceability TR-62 for the slow request is on the screen 6.5 s after that request began. (TR-62)
- **AC-18** Against each of the nine servers of traceability TR-63, every press is handled within 1 s and
  the notices named there are on the screen. Against a gzip answer and one of 1 MiB + 1 byte the same
  holds, and Health shows the text for it. (TR-63–64)
- **AC-19** With the first trace of run r0 three seconds late, no captured screen shows r0 after one has
  shown r1. `q` in each of the four `quit-` scenarios exits with status 0 within 1 s without a
  traceback, on Python 3.13 and 3.10. Against a real `cantus serve` the five tabs show what traceability
  TR-67 lists, with each of two different runs showing its own steps. An unusable token ends as in
  traceability 2.4. (TR-65–67, TR-85)

## Implementation Decisions

- **Client.** The three requests share one path that streams the body: check the encoding on the
  headers, count raw bytes, then parse. One overall deadline covers the call. Whether the request had
  a connection when the deadline passed decides between "timed out" and "unreachable", not which of
  two equal timers fired first; httpx's `trace` extension gives that fact (checked in the probe). It also
  reports a proxy's `CONNECT`, which does not count. The client's cookie store refuses every cookie.
- **Deadline primitive.** It must work on Python 3.10, which has no `asyncio.timeout`, and never
  swallow a cancellation from outside, which `asyncio.wait_for` is reported to do there. anyio, which
  httpx already depends on, passed both checks in the probe; if it is imported directly, the `tui`
  extra declares it.
- **App.** Message handlers start background work and return. There are two slots: the refresh (one at
  a time, a second is dropped; the slot is free again however the refresh ended) and the Inspector
  request (a new selection replaces it). A refresh does not replace an Inspector request for the same run: with a trace slower than the poll interval, each
  poll would otherwise cancel the last and nothing would ever be shown. Each Inspector request carries
  a sequence number, and only the current one may draw. Both run in worker groups of their own, so that
  a subclass's exclusive workers in the default group leave them alone.
- **Two requests in one refresh stay sequential,** as today. A server that is slow on both therefore
  takes up to 10 s to be reported; the keyboard works meanwhile.
- **Rebuilds are silent.** The Sessions table posts no highlight event while it rebuilds; any other
  cursor movement, including `move_cursor` called by a subclass, is a selection.
- **Errors** are not caught more widely than in 0.7.1: an unforeseen exception or a `MemoryError` from the
  client still ends the app (D7), and one raised while a pane is drawn still stays in that pane as `?`
  (0002's AC-10). `run_tui` turns a crash into exit status 1, which leaves the CLI module alone.
- **Lists.** Panes and helpers stop producing at 1000 and work out N from lengths, without building
  the rest. The notice stands beside the pane's title, in the top border: Tools, Dataflow and Inspector
  are as high as their content, so their last line and bottom border are off the screen, and no key
  scrolls to them. The title holds only a number and fixed words, so its markup parsing meets no server
  text.
- **Products.** A value that is drawn once cannot exceed the body limit. The two values in a dataflow edge
  line can be drawn a thousand times each, so they are cut. The index of node ids does not hash integers
  chosen by the server: Python's integer hash is predictable, its string hash is not.
- **Secrets.** Textual prints local variables when it crashes, and the libraries' frames hold the headers.
  An exception that leaves the client therefore leaves without the libraries' frames (same type, no
  cause or context; checked: the token is gone, the type stays). New code keeps no token, header mapping
  or request object in a local variable; the `trace` callback receives the request and reads only its
  method. An unusable token is refused before a client exists.

### Contract surface (Charter item 2), against 0.7.1

0.7.1 has `FetchResult.status`, the `error` values `HTTP <status>[: <detail>]`, `invalid JSON`,
`invalid run id` and `<exception>: <message>`, and `FetchResult` equality that includes `status`.
This epic changes:

1. New `error` values and exported constants `TIMED_OUT`, `TOO_LARGE`, `COMPRESSED`. A read timeout was
   `ReadTimeout: …`; it is now `timed out`, with `status` `None` even when headers had arrived. A too
   large or compressed 404 for a trace is an error.
2. `IntrospectionClient(timeout=)` limits the whole request instead of each read, and accepts only a
   finite number above 0 (`None` and `httpx.Timeout` worked before).
3. `IntrospectionClient` asks for `identity`, refuses encoded answers and bodies over 1 MiB, keeps no
   cookies, and raises `ValueError` for an unusable token. An unforeseen exception from it no longer
   carries the libraries' frames.
4. `CantusTUI` is mounted before its first refresh has finished. `action_refresh` returns before its
   refresh has, and does nothing while one is running. Subclasses and headless tests that read a pane
   right after either must wait for it.
5. A table rebuild sends no `RowHighlighted` message, and a refresh asks for at most one trace instead of
   up to three. A `move_cursor` call in a subclass still counts as a selection.
6. After a refresh the cursor stays on its row while that row has the same id; before, it went to the first
   row with that id. When the selected run is gone, the Inspector shows `(loading…)` for the first row.
7. The app starts background workers of its own, so a subclass's `on_worker_state_changed` sees them and
   `workers.cancel_all()` ends them.
8. New texts in Health and the Inspector, and the exported `LOADING_TEXT`. `update_health(reachable=False)`
   now means that both requests were unreachable, not that nothing was answered in full.
9. At most 1000 rows per table; `format_replay` and `format_dataflow` return at most 1001 lines, and
   `format_dataflow` cuts the two values of an edge line to 80 characters.
10. Tools, Dataflow and Inspector have a border, and a pane's title can end with ` · N hidden`.
11. `cantus tui` exits with status 1 after a crash and for an unusable token; `run_tui` raises `SystemExit`
    then.
12. The `tui` extra declares anyio, if the code imports it.

An injected client must bring its own deadline: the app waits for it as long as it takes, and starts no
other refresh meanwhile.

## Testing Decisions

- Tests assert what a caller, a user or the server can see: results, requests received, pane text,
  cursor position, exit codes. They do not read workers, sequence numbers or private attributes.
- Seams, highest first: the installed command in a real terminal (stage 8); `CantusTUI` through
  Textual's pilot with an injected client that can hold its answers; pane widgets and the exported
  format helpers; `IntrospectionClient`. The client keeps its respx tests for statuses and headers, and
  gets one new seam, a loopback HTTP server that controls timing and bytes, because respx delivers an
  answer whole.
- One test checks the default T. Pilot tests hold answers with events, not sleeps.
- Existing tests that rely on item 4, 5, 6 or 10 of the contract list change with it, among them the two
  cursor assertions for repeated ids in `tests/tui/test_malformed_data.py`; no other existing assertion
  should need to.
- Prior art: `tests/tui/test_client.py`, `test_app.py`, `test_failed_answers.py`,
  `test_malformed_data.py`, `tests/docs/test_tui_page.py` (lines quoted by the page), and T-0041's
  stage-8 harness.
- Stage 8 runs the probe's harness on the ticket build. **This departs from ADR-0018,** whose table asks
  for `cantus tui` against a real `cantus serve`: AC-17, AC-18 and part of AC-19 use a stub, because a
  real one cannot be made to misbehave this way. AC-19 also runs the real one. T-0041 did the same.

## Out of Scope

- Limits or paging in `cantus serve`, and compression in it.
- The CPU and memory use of the terminal program itself.
- The display items T-0041 dropped (C1–C5, N3).
- Command-line flags or settings for the limits.
- A length limit for a value that is drawn once (E9).
- Scrolling Tools, Dataflow and the Inspector with the keyboard. It does not work in 0.7.1 either; the
  mouse wheel does. It is a separate change.
- `cantus tui` returning before a host name lookup that is already running has ended.
- A responsiveness number for slower machines, other terminals or a shorter poll interval than the
  default.
- Surviving a real `MemoryError`.

## Further Notes

- **Interfaces and seams confirmed by the user.** At `/to-spec`, 2026-12-22: S1 three exported constants as
  `error` values, no new `FetchResult` field; S2 the notice in a table's bottom border, replaced by S5;
  S3 the exported format helpers cut their own output; S4 the loopback test server. After review round
  1, the same day: S5 the notice beside the title in the top border, with borders for Tools, Dataflow and
  Inspector; S6 a repeated label in a dataflow edge line is cut to 80 characters; S7 an unusable token is
  reported and a crash exits with a failing status and without the token; S8 a pending host name lookup
  can delay the exit, stated on the page; S9 no cookies are kept.
- **S6 as written covers more than was put to the user:** the edge's own label is cut as well as the
  target's, because nodes that share an id repeat it in the same way (measured: 0.03 MB froze the
  screen for 2.6 s).
- **Where this spec departs from `requirement.md`.** M1: a cursor move by code counts as a selection, not
  only the user's; a poll sends no trace request while that run's is in flight; a rebuild that puts
  another run under the cursor does draw `(loading…)`. D5 and E9: S6. M7: S5. M8's `q` within 1 s: S8.
- **Settled while writing this spec,** open to review: the Inspector request is separate from the refresh
  (TR-27, TR-34); Enter keeps the shown trace while it reloads (TR-40); a compressed or oversized 404 is
  an error (TR-14, TR-17); the declared `Content-Length` is not used (TR-13).
- **An honest size (M9).** A roll-up with 100 runs and 200 Tools of three arguments is 191 kB, about
  15 kB plus 0.9 kB per Tool; 1 MiB is reached at about 1,100 such Tools (`reports/tunnel-probe/`). A
  server beyond that cannot be shown at all, and Health says why.
- **Costs accepted.** Through a tunnel that would compress, the TUI receives the full size on every poll:
  191 kB instead of 9 kB in the 200-Tool measurement, which needs about 0.3 Mbit/s to fit the deadline; a
  slower link that worked with 0.7.1 now only times out. An error page that a proxy compresses is
  reported as compressed, without its status. Good data waits for a slow `/health` before it is drawn,
  as in 0.7.1. When the selected run is dropped by a busy server, the first row is its oldest run and
  will be dropped next. Holding an arrow key opens and closes a connection per row (M2: no debounce).
- **Known limits.** One table cell of 900 kB beside 999 small rows froze the screen for 0.8 s in a headless
  run, and paging through such a list while paused took memory from 70 to 320 MB in eight pages; the
  estimate for all pages is about 1 GB. It is bounded, and AC-18 measures the time (`wide-cell`).
- **A basis for 5 s (M10).** The slowest whole answer through the tunnel took 0.53 s.
- **Trust boundary.** A hostile, broken or slow server, or anything between it and the TUI (a proxy or a
  tunnel), controls the timing, size, encoding, headers and content of every answer. Anyone who can call
  the server's Tools controls the number of runs and, in part, the content of a trace; with an argument
  name of about 1 MB they can make their own run's trace too large to inspect. What is protected: the
  keyboard, the memory and the CPU of the user's machine, the token in the environment, and which run
  the user believes they are reading. The token finding corrects C8 of T-0041's security review.
- **Order of work.** Until T-0042 is on `main`, this epic leaves alone the files that ticket changes,
  among them the CLI module, the CHANGELOG and the migration guides (AC-16). Whether product changes may
  merge before 0.7.1 is tagged is for the user to decide at stage 4.
