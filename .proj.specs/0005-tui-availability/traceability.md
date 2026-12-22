# Traceability: TUI availability

This file is the single source of truth for the epic. `spec.en.md` is derived from it: every
acceptance criterion (AC) there is reached from at least one row here, and every row reaches an AC.
Decisions come from `requirement.md` (D1–D8, M1–M10; an M item wins over a D item) and the seam
confirmation at `/to-spec` (S1–S4) and after review round 1 (S5–S9), both in the spec's Further Notes. Where this file and the
spec disagree, fix this file first.

## 1. Terms used in this epic

| Term | Meaning in this epic |
|---|---|
| **Request** | One GET by `IntrospectionClient`: `/introspection`, `/health`, or the trace of one run (`/introspection/workflows/{run_id}`). |
| **Deadline** | `IntrospectionClient(timeout=)`, default 5.0 s, measured over the whole request: from the call until the last byte of the body, including connecting. |
| **Connected** | The request itself has begun to be sent: the connection exists, including the TLS handshake for `https`. A reused connection is connected from the start. A `CONNECT` sent to a proxy is not the request. |
| **Body limit** | 1 MiB = 1,048,576 bytes of body, counted without chunk framing and before any content decoding. |
| **Row limit** | 1000. |
| **Refresh** | One `/introspection` request, then one `/health` request, then drawing. Started by startup, `r` or the timer. It ends when it has drawn, failed or been cancelled. The Inspector request it may start afterwards is not part of it. |
| **Inspector request** | One request for the trace of the run under the Sessions cursor. |
| **Selection** | The Sessions cursor moving to another row for any reason except a rebuild; or Textual reporting the row under the cursor as selected (Enter, or a click on the cell the cursor is on). A click in another column of the row under the cursor, or on the header, is not a selection. |
| **Rebuild** | The Sessions table replacing its rows in a refresh, including the first time, and putting the cursor in place. Never a selection. |
| **Usable id** | A run id that is a string or a whole number (0.7.1 behaviour). The client may still refuse a string that cannot be in a URL (`INVALID_RUN_ID`). |
| **Line notice** | `… N more not shown`, where N is the exact number of lines left out, in plain digits. The last line that `format_replay` and `format_dataflow` return. |
| **Title notice** | `{title} · N hidden` in a pane's top border, in place of `{title}`. |
| **At once** | When the app has handled the messages already posted, with the request still held. |
| **Unusable token** | A token with a character outside U+0020–U+007E, or with a space at either end. |
| **Slow server** | One that sends a valid status line and headers, then one body byte per second. |
| **Ticket build** | ADR-0018's ticket build. |

## 2. Interface shapes

### 2.1 Client results

`FetchResult` keeps its four fields. Three new exported constants in `cantus.tui.client`, used as
values of `error` in the way `INVALID_RUN_ID` already is:

| Constant | `error` value | `ok` | `data` | `status` |
|---|---|---|---|---|
| `TIMED_OUT` | `timed out` | `False` | `None` | `None`, even when headers had arrived |
| `TOO_LARGE` | `response too large` | `False` | `None` | the answer's status |
| `COMPRESSED` | `compressed response` | `False` | `None` | the answer's status |

Order of checks on one answer: `Content-Encoding` as soon as the headers are in; the size while the
body is read; then the status and the JSON as in 0.7.1. The deadline applies throughout; whichever
of size and deadline is reached first decides. The three values take precedence over the status, so
a 404 for a trace that is too large or compressed is an error, not "no trace".

A deadline that passes while the request is not connected gives an `error` that starts with
`ConnectTimeout: `, `status` `None`, whichever timer ended it. The other values of 0.7.1 stay.

`timeout` is a finite number of seconds above 0; anything else (`None`, 0, an `httpx.Timeout`) raises
`ValueError` from the constructor. An unusable token does too; the message names the environment
variable and never the token.

### 2.2 Texts

`{path}` is `/health` or `/introspection`. A line about `/health` starts with `— `, as in 0.7.1.

| Result | Health pane | Inspector, below the run's header |
|---|---|---|
| timed out | `{path} timed out` | `timed out` |
| too large | `{path} sent a response that is too large` | `response too large` |
| compressed | `{path} sent a compressed response` | `compressed response` |
| not connected, or the connection broke | `{path} unreachable` (0.7.1) | `(no recorded steps for this run)` (0.7.1) |
| no result yet for this run | — | `(loading…)`, exported as `cantus.tui.widgets.LOADING_TEXT` |

`— down (server unreachable)` stands only when both requests were unreachable. `update_health` keeps its
parameters; `reachable=False` now means exactly that.

### 2.3 Limits on screen

| Pane | More than 1000 rows or lines |
|---|---|
| Sessions, Tools, Queue | the first 1000 rows, and the title notice |
| Dataflow, Inspector | the first 1000 lines, the line notice, and the title notice with the same N |

Tools, Dataflow and Inspector get a border, so that their title is drawn. In a dataflow edge line
the edge's label and the target (its label, or the text that stands in for it) are each cut to their
first 80 characters as shown, never inside an escape, followed by `…` when something was cut. Node
lines and every other value are shown in full.

### 2.4 The command

| `cantus tui` ends | stderr | Exit status |
|---|---|---|
| with an unusable token | `cantus tui: error: <variable> holds a character that cannot be sent in an HTTP header`, before anything is drawn | 1 |
| after a crash | Textual's traceback | 1 |
| through `q` | nothing | 0 |

`run_tui` raises `SystemExit` with that status in the first two cases and returns `None` in the third.

## 3. Matrix: {type × field × boundary} → expected behaviour → AC

"Loopback server" is seam S4, a small HTTP server in the test that controls timing and bytes. "Pilot"
is the app driven through Textual's pilot with an injected client.

### 3.1 Deadline (boundary: `IntrospectionClient` against a loopback server)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-01 | each of the 3 requests | slow server | deadline T | returns `TIMED_OUT` no earlier than T and no later than T + 1 s | AC-01 |
| TR-02 | request | connects, then sends nothing; or sends header bytes one per second | before the headers end | as TR-01 | AC-01 |
| TR-03 | request | whole answer arrives before T, with pauses each shorter than T | below the deadline | the normal result | AC-01 |
| TR-04 | request | whole answer would take longer than T, no single pause longer than T/2 | per-read against overall | `TIMED_OUT`: the pause between bytes does not matter | AC-01 |
| TR-05 | constructor | no `timeout` given | default | the deadline is 5.0 s | AC-01 |
| TR-06 | request | refused port | never connected | an error that is not `TIMED_OUT`, `status` `None` (unreachable) | AC-02 |
| TR-07 | request | `https` URL, server accepts TCP and never answers the handshake; `httpx.ConnectTimeout` raised (respx) | deadline reached while not connected | `error` starts with `ConnectTimeout: `, `status` `None`; no later than T + 1 s | AC-02 |
| TR-68 | request | through a loopback HTTP proxy that accepts `CONNECT` and never answers it; that answers it and then never the handshake | proxy is not the server | as TR-07 | AC-02 |
| TR-69 | request | the second request on a kept-alive connection, server silent | reused connection | `TIMED_OUT` | AC-01 |
| TR-70 | constructor | `timeout` of `None`, 0, -1, infinity, NaN, `httpx.Timeout(5)` | not a number of seconds | `ValueError` | AC-01 |
| TR-08 | request | the connection closes in mid-body | connected, broken | as TR-06 (0.7.1 behaviour) | AC-02 |

### 3.2 Size and encoding (boundary: `IntrospectionClient` against a loopback server)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-09 | each of the 3 requests | valid JSON body of exactly 1,048,576 bytes | at the limit | the normal result | AC-03 |
| TR-10 | each of the 3 requests | 1,048,577 bytes, with `Content-Length` and chunked | over the limit | `TOO_LARGE` with the answer's status | AC-03 |
| TR-11 | request | 1,048,577 bytes sent at once, then silence with the connection open | reading stops | `TOO_LARGE` in less than half of T | AC-03 |
| TR-12 | request | server offers 100 MB | reading stops | `TOO_LARGE`; the server's writes fail before it has sent 20 MB | AC-03 |
| TR-13 | request | `Content-Length` of 10 MB, slow body | declared size is not used | `TIMED_OUT` | AC-03 |
| TR-14 | answer | statuses 401, 404 (trace) and 500 with a body over the limit | error answers | `TOO_LARGE` with that status | AC-03 |
| TR-15 | each of the 3 requests | request header | what is asked for | `Accept-Encoding: identity` and no other coding | AC-04 |
| TR-16 | answer | `Content-Encoding` absent, empty, `identity`, `Identity`, `identity, identity`, the header twice with `identity` | accepted | the normal result | AC-04 |
| TR-17 | answer | `gzip`, `br`, `deflate`, `zstd`, an unknown word, `identity, gzip`; statuses 200, 401, 404 (trace), 500 | rejected | `COMPRESSED` with that status | AC-04 |
| TR-18 | answer | `gzip` headers, then a slow body | rejected on the headers | `COMPRESSED` in less than half of T | AC-04 |
| TR-71 | client | 12 answers with 3000 new `Set-Cookie` headers each | what is kept between requests | no request carries a `Cookie` header | AC-03 |

### 3.3 What the panes say (boundary: pilot, injected results)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-19 | Health pane | `/health` result × `/introspection` result, each one of: ok, unreachable, refused (401 with a detail), invalid JSON, timed out, too large, compressed | all 49 pairs | first line from `/health`, rest from `/introspection`, texts of §2.2 and 0.7.1; `— down (server unreachable)` for unreachable × unreachable only | AC-05 |
| TR-72 | Health pane, Inspector | too large and compressed, with status 200, 401, 404 and 500 | status and text | the same text for every status | AC-05, AC-06 |
| TR-20 | other panes | `/introspection` timed out, too large, compressed after a good refresh | last good data | Sessions, Tools, Permissions, Dataflow and Queue are unchanged, notices included | AC-05 |
| TR-21 | Inspector | trace result timed out, too large, compressed, unreachable | texts | header of the run, then the text of §2.2 | AC-06 |

### 3.4 Background work (boundary: pilot, a client whose answers the test holds back)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-22 | startup | held `/introspection`; held `/health` | first refresh in flight | `1`–`5`, `p` and `q` each take effect while it is held; Health shows `(connecting…)` and the other panes what 0.7.1 shows before its first answer | AC-07 |
| TR-73 | startup | the first `/introspection` fails | nothing to select | no trace request; the panes stay as in TR-22 except Health and the Inspector, which shows `(no session selected)`; the next refresh fills them | AC-07 |
| TR-23 | `r` | held `/introspection`; held `/health` | refresh in flight | as TR-22 for the keys | AC-07 |
| TR-24 | cursor move; Enter | held trace | Inspector request in flight | as TR-22 for the keys; after a cursor move, with Sessions focused, `Down` moves the cursor again | AC-07 |
| TR-25 | `r`, timer | either one during a refresh started by startup, `r` or the timer | single flight | the count of `/introspection` requests stays 1 while the refresh is held, and for 0.5 s after it ended when no tick is due | AC-08 |
| TR-26 | `r`, timer | the first one after a refresh has ended: with success, with failure, cancelled by a subclass through `workers.cancel_all()` | flight over | a new refresh | AC-08 |
| TR-74 | subclass | its own `run_worker(..., exclusive=True)` in the default group while a refresh and a trace are held | others' background work | both held requests go on and are drawn | AC-08 |
| TR-27 | timer | an Inspector request held across several ticks | the two are separate | refreshes go on at their interval | AC-08 |
| TR-28 | `p` | paused while a refresh is in flight; then ticks; then `r`; then a selection | pause | the refresh in flight still draws; ticks send nothing; `r` and the selection work | AC-08 |
| TR-29 | any | with every answer held: `Down`, `r`, tick, `Down`, Enter, `r`, tick, `Up` | upper bound | never more than one refresh request and one Inspector request unanswered and not cancelled | AC-08, AC-09 |

### 3.5 Selection and the Inspector (boundary: pilot, a client whose answers the test holds back)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-30 | selection | cursor moves to run B while the request for run A is held | latest wins | A's request is cancelled, B's is sent; when A's answer comes anyway (a client that ignores cancellation) it is not drawn | AC-09 |
| TR-31 | selection | the same with A and B on rows that share one id but have different `source` | repeated ids | the Inspector's header ends with B's `source` | AC-09 |
| TR-32 | selection | Enter, and a click on the cell the cursor is on, with no request, and with its request, in flight | same run again | one new request; one in flight is cancelled; the Inspector tab opens | AC-09 |
| TR-33 | refresh | cursor on row 0, on the third row, on a row with a repeated id | rebuild is not a selection | one trace request after each refresh, for the run under the cursor; no `(loading…)` | AC-09 |
| TR-75 | selection | a click in another column of the row under the cursor; on the header; on another row | clicks | nothing is sent and nothing changes in the Inspector; the same; as a cursor move, without opening the tab | AC-09 |
| TR-34 | refresh | ends while the Inspector request for the same run id is in flight | no starvation | that request goes on and no second one is sent; its answer is drawn | AC-09 |
| TR-35 | refresh | `/introspection` fails | rows kept | still one trace request for the run under the cursor (0.7.1 behaviour) | AC-09 |
| TR-36 | rebuild | the row at the cursor's index has the same id as before, or neither has a usable id | cursor stays | the index is unchanged, also when an earlier row has the same id | AC-09 |
| TR-37 | rebuild | that row has another id or none that is usable; the old id is on another shown row | cursor follows | the first shown row with that id; no `(loading…)` | AC-09 |
| TR-38 | rebuild | none of TR-36 and TR-37 holds: the old id is on no shown row (gone, or past the row limit), or the old row had no usable id and the row at its index now has one | run replaced | the cursor is on the first row; the request for the old run is cancelled; then as TR-41 for the first row | AC-10 |
| TR-76 | rebuild | the row under the cursor keeps its id and its `status` or `source` changes: with no request, and with a request for that id, in flight | header is current | the header shows the new values at once; the lines below it stay until an answer; an answer is drawn under the values of the row under the cursor at that moment | AC-09 |
| TR-39 | selection | cursor moves to another row, trace held | loading | at once the header of the new run and `(loading…)`; no line of the previous trace | AC-10 |
| TR-40 | selection | Enter on the row whose trace is shown | not a new run | the content stays until the new answer | AC-10 |
| TR-41 | rebuild | the first rows arrive, trace held; first row with, and without, a usable id | first run | with: the run's header and `(loading…)`, one request; without: as TR-42 | AC-10 |
| TR-42 | selection, rebuild | the run under the cursor becomes a row without a usable id; a row that is not an object | nothing to ask | `?` below the header at once, no `(loading…)`; the request in flight is cancelled. A string that cannot be in a URL shows the same once the client has refused it | AC-10 |
| TR-43 | rebuild | the list becomes empty, or is not a list | nothing selected | `(no session selected)`; the request in flight is cancelled | AC-10 |

### 3.6 Row limit (boundary: pane widgets in the pilot, exported format helpers)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-44 | Sessions, Tools, Queue | 999, 1000, 1001 and 500,000 items | row limit | the first min(n, 1000) in order; the title notice with n − 1000 when n > 1000 and the plain title otherwise | AC-11 |
| TR-45 | the five panes of §2.3 | over the limit, then: within it; not a list; an update that raises | notice goes | the plain title | AC-11, AC-12 |
| TR-77 | the five panes of §2.3 | over the limit, terminal of 140×40 and of 80×24, nothing scrolled | notice is seen | the drawn screen holds `· 1 hidden`, and `· 499000 hidden` | AC-11, AC-12 |
| TR-46 | Sessions | over the limit, cursor to the end | notice is not a row | the cursor stops at the 1000th session | AC-11 |
| TR-47 | items | not an object, among the first 1000 and after | malformed | counted like any item; a row of `?` when shown | AC-11 |
| TR-48 | Health | 1001 sessions; a running session past the limit | whole-list values | Health's counts and the Tools pane's `active` mark still use the whole list (0.7.1 behaviour) | AC-11 |
| TR-49 | `format_replay` | 0, 1000, 1001 steps; summaries of any length | row limit | at most the first 1000 lines, each in full, then the line notice as one more line | AC-12 |
| TR-50 | `format_dataflow` | nodes only; edges that take the total to 1000 and 1001; a node whose edges cross the limit | nodes and edges together | the first 1000 lines of the 0.7.1 output with edge lines cut as in §2.3, then the line notice as one more line | AC-12 |
| TR-51 | `format_dataflow` | 1000 nodes with one id and 1000 edges on it | product of nodes and edges | 1001 lines, the last `… 1000000 more not shown`; a call takes less than 1 s | AC-12 |
| TR-78 | `format_dataflow` | one node with a label of 900,000 characters and 999 edges to it; 500 nodes with one id and one edge whose label, and whose unknown target, has 900,000 characters | product of a value and lines | 1000 lines, less than 1.1 million characters in all | AC-12 |
| TR-79 | `format_dataflow` | edge label and target of 79, 80, 81 characters; a cut that would fall inside an escape; a target without a label, and one that is no node | where a value is cut | as §2.3 | AC-12 |
| TR-80 | `format_dataflow` | 32,000 nodes with the integer ids `(2**61 - 1) * i`; the ids `1` and `"1"` on two nodes | ids that collide | a call takes less than 1 s; the two nodes stay apart | AC-12 |
| TR-81 | `format_replay`, `format_dataflow` | 500,000 steps, nodes or edges that are the number 0 | production stops | at most 1001 lines; a call takes less than 1 s | AC-12 |
| TR-52 | values | one long cell, many argument names, many `gated_routes` | no limit per value | shown in full (E9); the two values in a dataflow edge line are the only exception | AC-12 |

### 3.7 Quitting and crashing

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-53 | pilot, `q` and `ctrl+q` | refresh request held; Inspector request held; both | work in flight | the app ends with return code 0; the client's `aclose` is called once, after the held calls were cancelled; no call follows it | AC-13 |
| TR-54 | client | the awaiting task is cancelled while the server is silent before the TLS handshake ends, before the headers, and in mid-body, on every Python that CI runs | cancellation | `CancelledError` within 1 s, and the server sees the connection close within 1 s | AC-13 |
| TR-55 | pilot | the client raises `MemoryError`, and `RuntimeError`, in a refresh; in an Inspector request | not caught | the app ends with return code 1, as in 0.7.1 | AC-14 |
| TR-56 | app in a subprocess, 200 columns, auth `bearer` and `api-key`, a token of 12 letters | `MemoryError` raised by the library while connecting, sending the headers, reading the body, and decoding the JSON | crash output | the traceback has a frame of `cantus/tui/client.py` with its local variables, and the token is nowhere in stdout or stderr. Control: the same crash with the exception let through unchanged at "sending" prints the token | AC-14 |
| TR-82 | client; `CantusTUI` in a subprocess | an unusable token (`天` inside, a newline at the end, a space at the end), `bearer` and `api-key` | refused early | `ValueError` naming the variable; no request; the token is not in the message nor in the app's crash output | AC-14 |
| TR-83 | `run_tui` | an unusable token; a crash; `q` | exit status | §2.4 | AC-14 |

### 3.8 Documentation and release records (boundary: repository files)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-57 | pages | `docs/site/tui.md` and its zh-tw mirror | new lines | quote, for `/introspection`, the three new Health texts exactly as drawn, and `(loading…)`; say for timed out: the server or the network is slow, for too large: the server holds more than the TUI can show, for compressed: something between the two compresses, connect without it; say that the Inspector uses the short forms, and quote them | AC-15 |
| TR-58 | pages | the same | limits | state 5 seconds per request, 1 MiB per response, 1000 rows per table and 1000 lines in Dataflow and the Inspector, `· N hidden`, that a server over 1 MiB cannot be shown, that `p` keeps a long list from jumping back while it is read, and that after `q` the shell prompt can take until a pending host name lookup ends | AC-15 |
| TR-59 | pages | the same | statements made false | the `— /health unreachable` row says that no whole answer came from that endpoint because the connection failed or broke, and says nothing about the other one; `r` refreshes at once unless a refresh is already running; Tools shows the first 1000 | AC-15 |
| TR-60 | checks | `tests/docs/test_tui_page.py`, extended | tooling | it compares each quoted line with the drawn one on both pages and passes. The page runner, the parity check and `docs/api/` do not cover this page | AC-15 |
| TR-84 | package | third-party modules imported under `cantus/tui/` | `tui` extra | each one is declared by the extra | AC-15 |
| TR-61 | records | `CHANGELOG.md` (through `/tw-emoji-release-note`) and a migration guide, after T-0042 is on `main` | contract surface | name every item of the spec's "Contract surface" list | AC-16 |

### 3.9 Real terminal (stage 8, ticket build)

The harness is `reports/stage8-probe/`; its README holds the baseline run and the controls. The names
are its scenarios.

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-62 | terminal | `startup`, `startup-health`, `refresh`, `highlight`, `select` | slow server | every digit key and `q` handled within 1 s; on tab 1 `/introspection timed out` for `startup` and `refresh`, `— /health timed out` for `startup-health`; on tab 5 `timed out` for `highlight` and `select`; each seen 6.5 s after the slow request began | AC-17 |
| TR-63 | terminal | `tiny`, `product`, `label`, `collide`, `chunks`, `informational`, `wide`, `wide-inspector`, `wide-cell` | largest and densest answers | as TR-62 for the keys; `499000 hidden` on tab 1 for `tiny`, `1000000 hidden` on tab 4 for `product`, `31000 hidden` on tab 4 for `collide` | AC-18 |
| TR-64 | terminal | `gzip`, `toolarge` | rejected answers | as TR-62 for the keys; `/introspection sent a compressed response` and `/introspection sent a response that is too large` on tab 1 | AC-18 |
| TR-65 | terminal | `late-answer` | poll against selection | no captured screen shows r0 after one has shown r1, for 4.5 s after the key | AC-19 |
| TR-66 | terminal | `quit-poll`, `quit-startup`, `quit-refresh`, `quit-trace`, on Python 3.13 and 3.10 | quitting | exit status 0 within 1 s, no `Traceback` in the screen or its history | AC-19 |
| TR-67 | terminal | `real-server`: a real `cantus serve` with auth `bearer`, one Tool, one run that worked and one that failed | honest server | tab 1 `runs 2`, tab 2 the Tool's description, tab 3 `auth_mode: bearer`, tab 4 the Tool's node, tab 5 each run with its own steps; `q` as TR-66 | AC-19 |
| TR-85 | terminal | `bad-token` | unusable token | §2.4, no `Traceback`, no token | AC-19 |

## 4. Coverage check

Row numbers are permanent; TR-68 to TR-85 were added after review round 1.

| AC | Rows |
|---|---|
| AC-01 | TR-01, TR-02, TR-03, TR-04, TR-05, TR-69, TR-70 |
| AC-02 | TR-06, TR-07, TR-08, TR-68 |
| AC-03 | TR-09, TR-10, TR-11, TR-12, TR-13, TR-14, TR-71 |
| AC-04 | TR-15, TR-16, TR-17, TR-18 |
| AC-05 | TR-19, TR-20, TR-72 |
| AC-06 | TR-21, TR-72 |
| AC-07 | TR-22, TR-23, TR-24, TR-73 |
| AC-08 | TR-25, TR-26, TR-27, TR-28, TR-29, TR-74 |
| AC-09 | TR-29, TR-30, TR-31, TR-32, TR-33, TR-34, TR-35, TR-36, TR-37, TR-75, TR-76 |
| AC-10 | TR-38, TR-39, TR-40, TR-41, TR-42, TR-43 |
| AC-11 | TR-44, TR-45, TR-46, TR-47, TR-48, TR-77 |
| AC-12 | TR-45, TR-49, TR-50, TR-51, TR-52, TR-77, TR-78, TR-79, TR-80, TR-81 |
| AC-13 | TR-53, TR-54 |
| AC-14 | TR-55, TR-56, TR-82, TR-83 |
| AC-15 | TR-57, TR-58, TR-59, TR-60, TR-84 |
| AC-16 | TR-61 |
| AC-17 | TR-62 |
| AC-18 | TR-63, TR-64 |
| AC-19 | TR-65, TR-66, TR-67, TR-85 |

| Decision | Rows |
|---|---|
| D1 | TR-22 to TR-24, TR-62, TR-73 |
| D2, M5, M10 | TR-01 to TR-08, TR-19, TR-21, TR-68 to TR-70 |
| D3, M9 | TR-09 to TR-14, TR-71, TR-72 |
| D4, M6 | TR-15 to TR-18, TR-72 |
| D5, M7 | TR-44 to TR-52, TR-77 to TR-81 |
| D6, M1, M2 | TR-29 to TR-37, TR-65, TR-75, TR-76 |
| D7, M8 | TR-53 to TR-56, TR-66, TR-82, TR-83, TR-85 |
| D8 | TR-38 to TR-43 |
| M3 | TR-25 to TR-28, TR-74 |
| M4 | TR-62 to TR-64, TR-66 |
