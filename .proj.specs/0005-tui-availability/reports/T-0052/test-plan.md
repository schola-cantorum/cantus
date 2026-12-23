# T-0052 test plan

Ticket: `.proj.tickets/0005-tui-availability/T-0052-one-deadline-per-request.md`.

**Adopted on 2026-12-22** by the main session under the user's delegation of the same day (「授權一路做到 v0.7.1 結束
中間所有都可以自己做」), after the `harness-challenger` gate (verdict: conditional; conditions met below) and a round of
measurements (`design-probes.md` in this folder). The user has not read this table yet; it is shown with the PR.

Seams, all confirmed at `/to-spec`: `IntrospectionClient` against a loopback server that controls timing and
bytes (S4); `CantusTUI` through Textual's pilot with an injected client; the TUI page; `pyproject.toml`; the
installed command in a terminal (stage 8). T is 2 s, as the spec says. New files:
`tests/tui/loopback.py` (server, HTTP proxy, a certificate made at test time) and `tests/tui/test_client_deadline.py`.
Every test there has an outer limit of its own, because today's client can wait for ever, and clears the proxy
variables.

| # | Kind | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|
| 1 | R | A connected server that has not answered in full by T gives `TIMED_OUT`, `ok` False, `data` and `status` None, between T and T + 1 s | AC-01; TR-01, TR-02, TR-04 | snapshot, health, workflow; silent, headers slowly, body slowly without a pause over T/2 |
| 2 | R | Connecting counts: 0.75 T for the connection and 0.75 T for the answer is `TIMED_OUT` between T and T + 1 s | K2-11 | through a slow proxy |
| 3 | G | A late answer is `TIMED_OUT` whatever status its headers had | C2-5 | 200, 401, 404 (trace), 500. Mutation: keep the status |
| 4 | G | An answer that is complete before T is the normal result although its pauses add up | AC-01; TR-03 | 0.75 T. Mutation: half the deadline |
| 5 | G | Without `timeout` the deadline is 5 s; with 6 it is 6 s | AC-01; TR-05 | run together. Mutations: another default; httpx's own 5 s left on |
| 6 | R | `timeout` has to be a finite number above 0, else `ValueError` | AC-01; TR-70, C2-17 | None, 0, -1, infinity, NaN, `httpx.Timeout(5)`, True, "5", 10**400; 1 and 0.5 are accepted |
| 7 | R | A proxy that never answers `CONNECT`: `ConnectTimeout: …` by T + 1 s, `status` None | AC-02; TR-68 | - |
| 8 | G | The same for an unanswered TLS handshake, direct and behind a proxy, and for a name lookup that hangs | AC-02; TR-07, TR-68, C2-6 | `httpx.ConnectTimeout` from the library too (respx). Mutation: always `TIMED_OUT` |
| 9 | G | Refused, a name that does not resolve and a connection that breaks in mid-body are errors that are not `TIMED_OUT` and have no status | AC-02; TR-06, TR-08, C2-6 | mutations: every library error is a timeout; it carries a status |
| 10 | G | The second of two requests to a server that then goes silent is `TIMED_OUT` | AC-01; TR-69 | mutation: never `TIMED_OUT` |
| 11 | R | After 120 unfinished requests through a proxy the next one succeeds, and the proxy saw all their connections close within 1 s | R2-3 | cancelled in the handshake; timed out in it; handshake with a peer that speaks no TLS. The proxy counts more than 100 answered `CONNECT`, else the test fails |
| 12 | G | Two requests at once each get their own result | R2-3 | one connected to a silent server, one in a handshake that is never answered; one cancelled while the other is answered. Mutation: "connected" kept on the client |
| 13 | R | Cancelling the caller raises `CancelledError` within 1 s and the peer sees the connection close within 1 s, with garbage collection off | AC-13; TR-54 | direct handshake (red today), handshake behind a proxy (red today), before the headers, in mid-body. Mutations: catch the cancellation; do not close the stream |
| 14 | G | A cancellation that falls on the instant of the deadline is still a cancellation | AC-13 | the loop is blocked past the deadline. Mutation, on Python 3.10: no task of its own |
| 15 | R | `aclose` with a request under way ends within 1 s; the caller gets an error result; the server gets no request afterwards, even when it completes the handshake later; a later call gives an error and sends nothing | C2-15 | direct handshake, handshake behind a proxy, before the headers, in mid-body over TLS |
| 16 | R | Health says `{path} timed out`, with the other endpoint's own line; `— down` only for unreachable × unreachable | AC-05; TR-19 (timed out) | timed out × ok, unreachable, refused, invalid JSON, timed out, both ways: 9 pairs |
| 17 | R | The Inspector says `timed out` below the run's header | AC-06; TR-21 (timed out) | - |
| 18 | R | Every third-party module that `cantus/tui/` imports is declared by the `tui` extra | AC-15; TR-84, V2-3 | read from the source; red today: `rich`. `TIMED_OUT` is in `__all__` (C2-13) |
| 19 | R | Both pages quote `/introspection timed out`, and `timed out` for the Inspector, exactly as drawn | AC-15; TR-57, TR-60 | extends `tests/docs/test_tui_page.py` |
| 20 | P | Page: what to do about a timeout; 5 seconds per request; the `unreachable` and `down` rows are true and say nothing about the other endpoint; "no recorded steps" can also mean that the connection broke | TR-57 to TR-59, C2-14, R2-7 | both languages; no new block that runs; the remote example keeps `--auth-mode bearer`; no `pip install cantus[` |
| 21 | P | Docstrings are true; no new local variable holds a token, headers or a request | AC-14 (part) | the `trace` callback reads the method only |

By hand, once: the client's tests on httpx 0.27.0 with Python 3.10 (C2-17). Existing tests have to pass unchanged.

## Design

- **A task and a cancel scope per request.** The deadline, the caller's cancellation and `aclose` act on that scope
  only. Without a task of its own a cancellation at the instant of the deadline is lost on Python 3.10.
- **An httpx client per request,** sharing one SSL context. httpcore keeps a pool slot for a request that ended
  between `CONNECT` and the end of the handshake; with a client of its own no request can take another's slot.
- **The stream of a cancelled handshake is closed explicitly.** httpcore forgets it, and the socket stayed open until a
  garbage collection.
- httpx's `trace` extension tells whether the request itself began to be sent. The extra therefore asks for
  `httpcore>=1.0.9` (before 1.0.3 they fail with a SOCKS proxy, before 1.0.6 a bad certificate raises a bare `ssl.SSLError`, and 1.0.9 is the
  first that asks for a repaired h11), and declares `anyio>=4.16` and `rich`.

**What this costs.** No connection is reused: each request connects anew, with a handshake for `https`. TR-69's "kept-alive
connection" no longer exists; AC-01 is read as "also for a second request" (row 10). The tunnel measurements of
stage 1 were made that way (median 0.07 s). Behind an `https://` proxy each request costs about 10 ms of CPU.

## Stage 8

On the ticket build, with the harness of T-0051: `control`, `real-server`, and a new scenario `poll-slow`: an automatic
poll meets `/introspection` at one byte a second; `/introspection timed out` is on tab 1 6.5 s after the request
began, every digit key works meanwhile, `q` ends with status 0. On the baseline it fails for the missing text.

## The challenger's objections

| Id | Taken? |
|---|---|
| CH-1 socket of a cancelled direct handshake | yes, confirmed by measurement: rows 13, 15 |
| CH-2 `aclose` during a request | yes; the earlier probe cancelled the request itself and proved nothing: row 15 |
| CH-3 K2-11 has no row | yes: row 2 |
| CH-4 retired clients never closed | gone with the design: there are none |
| CH-5 "connected" per request | yes: row 12 |
| CH-6 wrong R marks | yes: rows 3, 5, 8, 10 are G with mutations |
| CH-7 rebuilding too often | gone with the design; the shared SSL context keeps a dead server cheap (0.6 ms a poll) |
| CH-8 lost cancellation on 3.10 | yes, confirmed: row 14 |
| CH-9 second mutations | yes: rows 9, 13 |
| CH-10, CH-11, CH-12, CH-13 | yes: no silent skip, a count against a vacuous pass, outer limits, patched name lookup |
| CH-14 contract list | yes: in the ticket's Comments |
| CH-15 five 0.7.1 pairs untested | T-0053 completes the 49 pairs |
| CH-16 test time | rows run their cases at the same time; measured in the coverage report |

## Not covered

A proxy that is a real product; Windows; system proxy settings that change (an environment variable stands in for them). A
connection that the peer resets while it is being made can stay open until a garbage collection, through asyncio itself; 0.7.1 does
the same.

## Notes added during the work (2026-12-22)

- T was 1 s at first; the stage-6 review pointed at the spec's 2 s.
- Row 10 named a mutation that cannot fail it; row 12 is the row that fails for it.
- Rows added by the reviews, red first except where noted: a proxy setting that becomes unusable is a failed request; the client keeps no token (green on `60371a8` too, because httpx masks the header; it was red against an
  earlier draft of this ticket, which kept the token itself); a
  defect or an unusable token while a request is set up is not taken for a proxy (its `MemoryError` case was green before); a second cancellation still waits for the connection
  to close. Row 11 also cancels and times out in `CONNECT`.
- `anyio` below 4.16 left more sockets open in this design than in 0.7.1 when a cancellation met a connection being made, so the floor
  was set after all.

## Rows added after the independent verification of pull request 100 (2026-12-23)

All G: the shipped code was right, and no test would have noticed a change. `mutations.txt` has the mutation of each.

| # | Test intent |
|---|---|
| v1 | A server whose certificate is not trusted is refused, and gets no request |
| v2 | A request that timed out after it had been sent closes its connection |
| v3 | `aclose` ends every request under way, not only one |
| v4 | `cantus tui` leaves the deadline at the default of the client |
| v5 | `client closed` is the text; `aclose` returns after the requests have ended, and after half a second at most; an answered request leaves no connection and nothing in the client; the extra keeps its floors of anyio and httpcore |
