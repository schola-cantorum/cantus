# Spec: TUI availability

- Epic: `0005-tui-availability`
- Status: draft for review round 1
- Source of truth for rows and criteria: `traceability.md` (this spec is derived from it, and its
  section 1 defines the terms used here)
- Requirement: `requirement.md` (stage 1, confirmed 2026-12-22)
- Baseline: `main` `e4d6957`; the contract changes are stated against release 0.7.1
- Release: a release after 0.7.1. The user chooses the version when it is prepared (ADR-0013).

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
request has five seconds in all, every answer at most 1 MiB, and every list at most 1000 rows, with
a line saying how many are left out. Health and the Inspector say what went wrong in their own words:
timed out, too large, compressed. The Inspector shows the run that is selected, or that it is
loading, and never the previous run's steps under a new selection.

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
7. As a student who builds on `CantusTUI` or its client, I want the changed behaviour listed in the
   migration guide, so that I can adapt my code.

## Acceptance Criteria

T is the client's deadline. "Held" means that the test holds the answer back.

### Client: time

- **AC-01** Each of the three requests returns `TIMED_OUT` no earlier than T and no later than T + 1 s
  when the whole answer has not arrived by then, whether the server is silent, sends its headers or
  its body slowly, or never pauses for long; an answer complete before T is a normal result. T is
  5.0 s by default. (TR-01–05)
- **AC-02** A request that never got a connection by T, a refused connection, and a connection that
  breaks in mid-body are "unreachable" results: `error` is not `TIMED_OUT` and `status` is `None`.
  (TR-06–08)

### Client: size and encoding

- **AC-03** A body of 1,048,576 bytes is accepted and one of 1,048,577 bytes gives `TOO_LARGE` with the
  answer's status, for each request, with or without `Content-Length`, and for error answers and a
  404 trace too. The client counts what it receives, not what is declared, and stops reading: it
  answers in less than T/2 when the server then goes silent, and a server offering 100 MB cannot send
  20 MB of it. (TR-09–14)
- **AC-04** Each request asks for `Accept-Encoding: identity` only. An answer whose `Content-Encoding`
  names anything other than `identity` gives `COMPRESSED` with the answer's status, whatever that
  status is, without waiting for the body. (TR-15–18)

### Panes

- **AC-05** For all 25 pairs of traceability TR-19 the Health pane shows the texts of traceability 2.2,
  and `— down (server unreachable)` only when both requests were unreachable. A failed
  `/introspection` leaves the panes it feeds unchanged, except Health. (TR-19–20)
- **AC-06** Below the run's header the Inspector shows the text of traceability 2.2 for a trace that
  timed out, was too large, was compressed, or could not be fetched. (TR-21)

### Background work

- **AC-07** While any one request is held, at startup, after `r`, after a cursor move or after Enter,
  the keys `1` to `5`, `p` and `q` take effect, and `Down` moves the Sessions cursor. (TR-22–24)
- **AC-08** At most one refresh is in flight. `r` or a tick during it sends nothing, then or later;
  after it ends, the next one starts a new refresh. A held Inspector request does not stop the timer.
  While paused, a refresh in flight still draws, ticks send nothing, and `r` and selections work.
  (TR-25–29)

### Selection and the Inspector

- **AC-09** A selection sends one trace request and cancels the one in flight; an answer to an earlier
  selection is never drawn, also when two rows share an id. A rebuild is not a selection: a refresh
  asks once for the run under the cursor, or not at all when that run's request is still in flight,
  and draws no `(loading…)` for it. The cursor stays on its row while that row has the same id, and
  otherwise follows the id. (TR-29–37)
- **AC-10** As soon as another run is under the cursor, by a selection or because a refresh removed the
  old run, the Inspector shows that run's header with `(loading…)` and no line of the previous trace;
  Enter on the row already shown keeps its content until the new answer. A row without a usable id
  shows `?`, and no row at all `(no session selected)`, both without a request. (TR-38–43)

### Lists

- **AC-11** Sessions, Tools and Queue draw the first 1000 items in order and, when there are more, show
  `… N more not shown` with the exact N in the pane's bottom border, where the cursor cannot go.
  Health's counts and the `active` mark still use the whole list. (TR-44–48)
- **AC-12** `format_replay` and `format_dataflow` return at most the first 1000 lines and then the
  notice as one more line; dataflow counts node and edge lines together, and 1000 nodes sharing one
  id with 1000 edges take less than 1 s. No single value is shortened. (TR-49–52)

### Quitting and crashing

- **AC-13** `q` with a held request ends the app with return code 0, cancels the request, then closes the
  client once, and sends nothing afterwards. Cancelling a client call in mid-body raises
  `CancelledError` within 1 s and closes the connection, on every Python version CI runs. (TR-53–54)
- **AC-14** A `MemoryError` from the client still ends the app with a non-zero return code. When the app
  crashes while a body is being read or decoded, the printed traceback, which includes a
  `cantus/tui/client.py` frame with its local variables, does not contain the token, for `bearer`
  and `api-key`. A run whose output has no such frame proves nothing and counts as not verified.
  (TR-55–56)

### Documentation and records

- **AC-15** The TUI page and its zh-tw mirror quote the new Health and Inspector lines exactly as drawn,
  say what to do about each, and state the three limits and that a server over 1 MiB cannot be shown;
  the explanation of `— /health unreachable` no longer says that the endpoint did not answer. The
  page checks pass. (TR-57–60)
- **AC-16** The CHANGELOG and a migration guide name every item under "Contract surface" below. They are
  written after T-0042 is on `main`. (TR-61)

### Real terminal (stage 8, ticket build)

The harness is `reports/stage8-probe/`. The machine is named in the record, and slower machines are
promised no number. A scenario is **not verified** when the `control` scenario did not pass in the
same run, when the server's log lacks the request the scenario is about, or when the text or notice
that the criterion names never appeared. "Handled within 1 s" is each single press, over at least 20
digit presses per scenario at the default poll interval, plus `q`.

- **AC-17** Against a server sending one byte a second, at startup (`/introspection` and `/health`),
  after `r`, after a cursor move and after Enter, every press is handled within 1 s, and once the
  deadline has passed the timed-out text of the slow request appears. (TR-62)
- **AC-18** Against 1 MB of two-byte sessions, the 1000 × 1000 dataflow with its tab open, and lists and
  a trace just under 1 MiB, every press is handled within 1 s, and the first two show their notice.
  Against a gzip answer and one of 1 MiB + 1 byte the same holds, and Health shows the text for it.
  (TR-63–64)
- **AC-19** With the first trace of run r0 three seconds late, selecting r1 never ends on r0. `q` during
  a slow request exits with status 0 within 1 s without a traceback, on Python 3.13 and 3.10. Against
  a real `cantus serve` with auth `bearer` every tab shows its data, each of two recorded runs shows
  its own trace, and `q` exits with status 0. (TR-65–67)

## Implementation Decisions

- **Client.** The three requests share one path that streams the body: check the encoding on the
  headers, count raw bytes, then parse. One overall deadline covers the call. Whether the request had
  a connection when the deadline passed decides between "timed out" and "unreachable", not which of
  two equal timers fired first; httpx's `trace` extension gives that fact (checked in the probe).
- **Deadline primitive.** It must work on Python 3.10, which has no `asyncio.timeout`, and never
  swallow a cancellation from outside, which `asyncio.wait_for` is reported to do there. anyio, which
  httpx already depends on, passed both checks in the probe; if it is imported directly, the `tui`
  extra declares it.
- **App.** Message handlers start background work and return. There are two slots: the refresh (one at
  a time, a second is dropped) and the Inspector request (a new selection replaces it). A refresh does
  not replace an Inspector request for the same run: with a trace slower than the poll interval, each
  poll would otherwise cancel the last and nothing would ever be shown. Each Inspector request carries
  a sequence number, and only the current one may draw.
- **Two requests in one refresh stay sequential,** as today. A server that is slow on both therefore
  takes up to 10 s to be reported; the keyboard works meanwhile.
- **Rebuilds are silent.** The Sessions table posts no highlight event while it rebuilds; any other
  cursor movement, including `move_cursor` called by a subclass, is a selection.
- **Errors in background work** are not caught more widely than in 0.7.1: an unforeseen exception or a
  `MemoryError` still ends the app (D7).
- **Lists.** Panes and helpers stop producing at 1000 and work out N from lengths, without building
  the rest. Table panes show the notice in the bottom border, so the Tools pane gets a border like
  the Dashboard's. The notice holds only a number and fixed words, so the border's markup parsing
  meets no server text.
- **Secrets.** New code keeps no token, header mapping or request object in a local variable, because
  Textual prints locals when it crashes.

### Contract surface (Charter item 2), against 0.7.1

0.7.1 has `FetchResult.status`, the `error` values `HTTP <status>[: <detail>]`, `invalid JSON`,
`invalid run id` and `<exception>: <message>`, and `FetchResult` equality that includes `status`.
This epic changes:

1. New `error` values and exported constants `TIMED_OUT`, `TOO_LARGE`, `COMPRESSED`. A read timeout was
   `ReadTimeout: …`; it is now `timed out`. A too large or compressed 404 for a trace is an error.
2. `IntrospectionClient(timeout=)` limits the whole request instead of each read.
3. `IntrospectionClient` asks for `identity` and refuses encoded answers and bodies over 1 MiB.
4. `CantusTUI` is mounted before its first refresh has finished, and `action_refresh` returns before
   its refresh has. Subclasses and headless tests that read a pane right after either must wait for it.
5. A table rebuild sends no `RowHighlighted` message, and a refresh asks for one trace instead of up to
   three.
6. New texts in Health and the Inspector, and the exported `LOADING_TEXT`.
7. At most 1000 rows per table; `format_replay` and `format_dataflow` return at most 1001 lines.
8. The Tools pane has a border.

## Testing Decisions

- Tests assert what a caller, a user or the server can see: results, requests received, pane text,
  cursor position, exit codes. They do not read workers, sequence numbers or private attributes.
- Seams, highest first: the installed command in a real terminal (stage 8); `CantusTUI` through
  Textual's pilot with an injected client that can hold its answers; pane widgets and the exported
  format helpers; `IntrospectionClient`. The client keeps its respx tests for statuses and headers, and
  gets one new seam, a loopback HTTP server that controls timing and bytes, because respx delivers an
  answer whole.
- Client timing tests use a T well under 5 s; one test checks the default. Pilot tests hold answers with
  events, not sleeps.
- Existing tests that rely on item 4 or 5 of the contract list change with it; no other existing
  assertion should need to.
- Prior art: `tests/tui/test_client.py`, `test_app.py`, `test_failed_answers.py`,
  `test_malformed_data.py`, `tests/docs/test_tui_page.py` (lines quoted by the page), and T-0041's
  stage-8 harness.
- Stage 8 runs the probe's harness on the ticket build (ADR-0018). Its misbehaving server is a stub,
  because a real `cantus serve` cannot be made to misbehave this way; AC-19 adds the real one.

## Out of Scope

- Limits or paging in `cantus serve`, and compression in it.
- The CPU and memory use of the terminal program itself.
- The display items T-0041 dropped (C1–C5, N3).
- Command-line flags or settings for the limits.
- A length limit for a single value (E9: not needed).
- A responsiveness number for slower machines, other terminals or a shorter poll interval than the
  default.
- Surviving a real `MemoryError`.

## Further Notes

- **Seams confirmed by the user at `/to-spec`, 2026-12-22:** S1 three exported constants as `error`
  values, no new `FetchResult` field; S2 the notice in the table's bottom border, with a border for
  Tools; S3 the exported format helpers cut their own output; S4 the loopback test server.
- **Settled while writing this spec,** within the confirmed requirement and for the reviewers and the
  user to check: the Inspector request is separate from the refresh and a refresh does not restart it
  (TR-27, TR-34); a refresh that removes the selected run counts as a new run for `(loading…)`
  (TR-38); Enter keeps the shown trace while it reloads (TR-40); a compressed or oversized 404 is an
  error (TR-14, TR-17); the declared `Content-Length` is not used (TR-13).
- **An honest size (M9).** A roll-up with 100 runs and 200 Tools of three arguments is 191 kB, about
  15 kB plus 0.9 kB per Tool; 1 MiB is reached at about 1,100 such Tools
  (`reports/tunnel-probe/`). A server beyond that cannot be shown at all, and Health says why.
- **A cost accepted with D4.** Through a tunnel that would compress, the TUI now receives the full size
  on every poll: 191 kB instead of 9 kB in the 200-Tool measurement.
- **A basis for 5 s (M10).** The slowest whole answer through the tunnel took 0.53 s.
- **Trust boundary.** A hostile, broken or slow server, or anything between it and the TUI (a proxy or
  a tunnel), controls the timing, size, encoding and content of every answer. Anyone who can call the
  server's Tools controls the number of runs and, in part, the content of a trace. What is protected:
  the keyboard, the memory and the CPU of the user's machine, the token in the environment, and which
  run the user believes they are reading.
- **Order of work.** Until T-0042 is on `main`, this epic leaves alone the files that ticket changes,
  among them the CHANGELOG and the migration guides (AC-16). Whether product changes may merge before
  0.7.1 is tagged is for the user to decide at stage 4.
