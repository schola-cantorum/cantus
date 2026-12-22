# Traceability: TUI availability

This file is the single source of truth for the epic. `spec.en.md` is derived from it: every
acceptance criterion (AC) there is reached from at least one row here, and every row reaches an AC.
Decisions come from `requirement.md` (D1–D8, M1–M10; an M item wins over a D item) and the seam
confirmation at `/to-spec` (S1–S4, 2026-12-22, in the spec's Further Notes). Where this file and the
spec disagree, fix this file first.

## 1. Terms used in this epic

| Term | Meaning in this epic |
|---|---|
| **Request** | One GET by `IntrospectionClient`: `/introspection`, `/health`, or the trace of one run (`/introspection/workflows/{run_id}`). |
| **Deadline** | `IntrospectionClient(timeout=)`, default 5.0 s, measured over the whole request: from the call until the last byte of the body, including connecting. |
| **Connected** | The connection the request is sent on is established, including the TLS handshake for `https`. A reused connection is connected from the start. |
| **Body limit** | 1 MiB = 1,048,576 bytes of body, counted without chunk framing and before any content decoding. |
| **Row limit** | 1000. |
| **Refresh** | One `/introspection` request, then one `/health` request, then drawing. Started by startup, `r` or the timer. The Inspector request is not part of it. |
| **Inspector request** | One request for the trace of the run under the Sessions cursor. |
| **Selection** | The Sessions cursor moving to another row for any reason except the table's own rebuild in a refresh; or Enter, or a click, on the row it is on. |
| **Rebuild** | The Sessions table replacing its rows in a refresh, including putting the cursor back. Never a selection. |
| **Usable id** | A run id that is a string or a whole number (0.7.1 behaviour). The client may still refuse a string that cannot be in a URL (`INVALID_RUN_ID`). |
| **Notice** | `… N more not shown`, where N is the exact number of rows or lines left out, in plain digits. |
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

### 2.2 Texts

`{path}` is `/health` or `/introspection`. A line about `/health` starts with `— `, as in 0.7.1.

| Result | Health pane | Inspector, below the run's header |
|---|---|---|
| timed out | `{path} timed out` | `timed out` |
| too large | `{path} sent a response that is too large` | `response too large` |
| compressed | `{path} sent a compressed response` | `compressed response` |
| not connected, or the connection broke | `{path} unreachable` (0.7.1) | `(no recorded steps for this run)` (0.7.1) |
| no result yet for this run | — | `(loading…)`, exported as `cantus.tui.widgets.LOADING_TEXT` |

`— down (server unreachable)` stands only when both requests were unreachable.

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
| TR-07 | request | `https` URL, server accepts TCP and never answers the handshake; `httpx.ConnectTimeout` raised (respx) | deadline reached while not connected | as TR-06 | AC-02 |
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
| TR-16 | answer | `Content-Encoding` absent, empty, `identity`, `Identity` | accepted | the normal result | AC-04 |
| TR-17 | answer | `gzip`, `br`, `deflate`, `zstd`, an unknown word, `identity, gzip`; statuses 200, 401, 404 (trace), 500 | rejected | `COMPRESSED` with that status | AC-04 |
| TR-18 | answer | `gzip` headers, then a slow body | rejected on the headers | `COMPRESSED` in less than half of T | AC-04 |

### 3.3 What the panes say (boundary: pilot, injected results)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-19 | Health pane | `/health` result × `/introspection` result, each one of: ok, unreachable, timed out, too large, compressed | all 25 pairs | first line from `/health`, rest from `/introspection`, texts of §2.2; `— down (server unreachable)` for unreachable × unreachable only | AC-05 |
| TR-20 | other panes | `/introspection` timed out, too large, compressed after a good refresh | last good data | Sessions, Tools, Permissions, Dataflow and Queue are unchanged, notices included | AC-05 |
| TR-21 | Inspector | trace result timed out, too large, compressed, unreachable | texts | header of the run, then the text of §2.2 | AC-06 |

### 3.4 Background work (boundary: pilot, a client whose answers the test holds back)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-22 | startup | held `/introspection`; held `/health` | first refresh in flight | `1`–`5`, `p` and `q` each take effect while it is held; Health shows `(connecting…)` | AC-07 |
| TR-23 | `r` | held `/introspection`; held `/health` | refresh in flight | as TR-22 for the keys | AC-07 |
| TR-24 | cursor move; Enter | held trace | Inspector request in flight | as TR-22 for the keys; `Down` moves the cursor again | AC-07 |
| TR-25 | `r`, timer | either one during a refresh started by startup, `r` or the timer | single flight | no request is sent for it, then or later; the count of `/introspection` requests stays 1 until the refresh ends | AC-08 |
| TR-26 | `r`, timer | the first one after a refresh has ended, with success or failure | flight over | a new refresh | AC-08 |
| TR-27 | timer | an Inspector request held across several ticks | the two are separate | refreshes go on at their interval | AC-08 |
| TR-28 | `p` | paused while a refresh is in flight; then ticks; then `r`; then a selection | pause | the refresh in flight still draws; ticks send nothing; `r` and the selection work | AC-08 |
| TR-29 | any | selections, `r` and ticks in any order | upper bound | never more than one refresh request and one Inspector request unanswered and not cancelled | AC-08, AC-09 |

### 3.5 Selection and the Inspector (boundary: pilot, a client whose answers the test holds back)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-30 | selection | cursor moves to run B while the request for run A is held | latest wins | A's request is cancelled, B's is sent; when A's answer comes anyway (a client that ignores cancellation) it is not drawn | AC-09 |
| TR-31 | selection | the same with A and B on rows that share one id but have different `source` | repeated ids | the Inspector's header ends with B's `source` | AC-09 |
| TR-32 | selection | Enter on the row under the cursor, with no request, and with its request, in flight | same run again | one new request; one in flight is cancelled; the Inspector tab opens | AC-09 |
| TR-33 | refresh | cursor on row 0, on the third row, on a row with a repeated id | rebuild is not a selection | one trace request per refresh, for the run under the cursor; no `(loading…)` | AC-09 |
| TR-34 | refresh | ends while the Inspector request for the same run id is in flight | no starvation | that request goes on and no second one is sent; its answer is drawn | AC-09 |
| TR-35 | refresh | `/introspection` fails | rows kept | still one trace request for the run under the cursor (0.7.1 behaviour) | AC-09 |
| TR-36 | rebuild | the row at the cursor's index has the same id as before, or neither has a usable id | cursor stays | the index is unchanged, also when an earlier row has the same id | AC-09 |
| TR-37 | rebuild | that row has another id; the old id is on another shown row | cursor follows | the first shown row with that id; no `(loading…)` | AC-09 |
| TR-38 | rebuild | the old id is on no shown row (gone, or past the row limit) | run replaced | the cursor is on the first row; the request for the old run is cancelled; `(loading…)` for the new run and one request | AC-10 |
| TR-39 | selection | cursor moves to another row, trace held | loading | at once the header of the new run and `(loading…)`; no line of the previous trace | AC-10 |
| TR-40 | selection | Enter on the row whose trace is shown | not a new run | the content stays until the new answer | AC-10 |
| TR-41 | startup | first rows arrive, trace held | first run | the first run's header and `(loading…)`; one request | AC-10 |
| TR-42 | selection | a row without a usable id; a row that is not an object | nothing to ask | `?` below the header at once, no `(loading…)`; the request in flight is cancelled. A string that cannot be in a URL shows the same once the client has refused it | AC-10 |
| TR-43 | rebuild | the list becomes empty, or is not a list | nothing selected | `(no session selected)`; the request in flight is cancelled | AC-10 |

### 3.6 Row limit (boundary: pane widgets in the pilot, exported format helpers)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-44 | Sessions, Tools, Queue | 999, 1000, 1001 and 500,000 items | row limit | the first min(n, 1000) in order; the pane's bottom border shows the notice with n − 1000 when n > 1000 and nothing otherwise; the Tools pane has a border | AC-11 |
| TR-45 | Sessions, Tools, Queue | over the limit, then a refresh within it | notice goes | no notice | AC-11 |
| TR-46 | Sessions | over the limit, cursor to the end | notice is not a row | the cursor stops at the 1000th session | AC-11 |
| TR-47 | items | not an object, among the first 1000 and after | malformed | counted like any item; a row of `?` when shown | AC-11 |
| TR-48 | Health | 1001 sessions; a running session past the limit | whole-list values | Health's counts and the Tools pane's `active` mark still use the whole list (0.7.1 behaviour) | AC-11 |
| TR-49 | `format_replay` | 1000, 1001 steps; summaries of any length | row limit | at most the first 1000 lines, each in full, then the notice as one more line | AC-12 |
| TR-50 | `format_dataflow` | nodes only; edges that take the total to 1000 and 1001; a node whose edges cross the limit | nodes and edges together | the first 1000 lines of the 0.7.1 output, then the notice as one more line | AC-12 |
| TR-51 | `format_dataflow` | 1000 nodes with one id and 1000 edges on it | product | 1001 lines, the last `… 1000000 more not shown`; a call takes less than 1 s | AC-12 |
| TR-52 | values | one long cell, many argument names, many `gated_routes` | no limit per value | shown in full (E9) | AC-12 |

### 3.7 Quitting and crashing

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-53 | pilot, `q` | refresh request held; Inspector request held; both | work in flight | the app ends with return code 0; the client's `aclose` is called once, after the held calls were cancelled; no call follows it | AC-13 |
| TR-54 | client | the task awaiting a request to a slow server is cancelled, on every Python that CI runs | cancellation | `CancelledError` within 1 s, and the server sees the connection close | AC-13 |
| TR-55 | pilot | the client raises `MemoryError` in a refresh; in an Inspector request | not caught | the app ends with a non-zero return code, as in 0.7.1 | AC-14 |
| TR-56 | app in a subprocess, auth `bearer` and `api-key` | an exception raised while a body is being read, and while its JSON is decoded | crash output | the traceback has a frame of `cantus/tui/client.py` with its local variables, and the token is nowhere in stdout or stderr | AC-14 |

### 3.8 Documentation and release records (boundary: repository files)

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-57 | pages | `docs/site/tui.md` and its zh-tw mirror | new lines | quote, for `/introspection`, the three new Health texts exactly as drawn, each with what to do; quote the three Inspector texts and `(loading…)` | AC-15 |
| TR-58 | pages | the same | limits | state 5 seconds per request, 1 MiB per response, 1000 rows per list and the notice, and that a server over 1 MiB cannot be shown | AC-15 |
| TR-59 | pages | the same | statement made false | the row for `— /health unreachable` no longer says "did not answer": it says that the endpoint could not be reached | AC-15 |
| TR-60 | checks | page runner, zh-tw parity, regenerated `docs/api/` | tooling | pass | AC-15 |
| TR-61 | records | `CHANGELOG.md` (through `/tw-emoji-release-note`) and a migration guide, after T-0042 is on `main` | contract surface | name every item of the spec's "Contract surface" list | AC-16 |

### 3.9 Real terminal (stage 8, ticket build)

The harness is `reports/stage8-probe/`; its README holds the baseline run and the control.

| Row | Type | Field / input | Boundary | Expected behaviour | AC |
|---|---|---|---|---|---|
| TR-62 | terminal | scenarios `startup`, `startup-health`, `refresh`, `highlight`, `select` | slow server | every press of a digit key and `q` handled within 1 s; the slow request's text of §2.2 appears once its deadline has passed | AC-17 |
| TR-63 | terminal | `tiny`, `product`, `wide`, `wide-inspector` | largest and densest accepted answers | as TR-62 for the keys; `tiny` and `product` show their notice | AC-18 |
| TR-64 | terminal | `gzip`, `toolarge` | rejected answers | as TR-62 for the keys; Health shows the text of §2.2 | AC-18 |
| TR-65 | terminal | `late-answer` | poll against selection | the Inspector never shows r0 after r1 was selected | AC-19 |
| TR-66 | terminal | `q` with a slow request in flight, on Python 3.13 and 3.10 | quitting | exit status 0 within 1 s, no `Traceback` on screen | AC-19 |
| TR-67 | terminal | a real `cantus serve` with auth `bearer`, one Tool and two recorded runs | honest server | all five tabs show their data, selecting each run shows its trace, `q` exits with status 0 | AC-19 |

## 4. Coverage check

| AC | Rows |
|---|---|
| AC-01 | TR-01, TR-02, TR-03, TR-04, TR-05 |
| AC-02 | TR-06, TR-07, TR-08 |
| AC-03 | TR-09, TR-10, TR-11, TR-12, TR-13, TR-14 |
| AC-04 | TR-15, TR-16, TR-17, TR-18 |
| AC-05 | TR-19, TR-20 |
| AC-06 | TR-21 |
| AC-07 | TR-22, TR-23, TR-24 |
| AC-08 | TR-25, TR-26, TR-27, TR-28, TR-29 |
| AC-09 | TR-29, TR-30, TR-31, TR-32, TR-33, TR-34, TR-35, TR-36, TR-37 |
| AC-10 | TR-38, TR-39, TR-40, TR-41, TR-42, TR-43 |
| AC-11 | TR-44, TR-45, TR-46, TR-47, TR-48 |
| AC-12 | TR-49, TR-50, TR-51, TR-52 |
| AC-13 | TR-53, TR-54 |
| AC-14 | TR-55, TR-56 |
| AC-15 | TR-57, TR-58, TR-59, TR-60 |
| AC-16 | TR-61 |
| AC-17 | TR-62 |
| AC-18 | TR-63, TR-64 |
| AC-19 | TR-65, TR-66, TR-67 |

| Decision | Rows |
|---|---|
| D1 | TR-22, TR-23, TR-24, TR-62 |
| D2, M5, M10 | TR-01 to TR-08, TR-19, TR-21 |
| D3, M9 | TR-09 to TR-14 |
| D4, M6 | TR-15 to TR-18 |
| D5, M7 | TR-44 to TR-52 |
| D6, M1, M2 | TR-29 to TR-37, TR-65 |
| D7, M8 | TR-53 to TR-56, TR-66 |
| D8 | TR-38 to TR-43 |
| M3 | TR-25 to TR-28 |
| M4 | TR-62 to TR-64, TR-66 |
