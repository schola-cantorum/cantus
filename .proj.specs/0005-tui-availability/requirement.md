# Epic 0005 — TUI availability: converged requirement (stage 1)

**Status: confirmed.** The user chose a separate small epic for T-0049, accepted D1–D8, and after the
`harness-challenger` gate (verdict: conditional) accepted M1–M10 and confirmed the whole requirement,
all on 2026-12-22. M1–M9 answer the gate; M10 and the open question came from the coordinating session.
This file is the input to `/to-spec`; where an M item differs from a D item, the M item holds.

## Goal

`cantus tui` stays responsive whatever a server does with time and size: the keyboard works, memory
and drawing stay bounded, and the Inspector shows the run that is selected.

Origin: `../0002-serve-hardening/review/security-T-0041.md` (C6, C7, C11, N2) and
`../0002-serve-hardening/reports/T-0041/stage6.md` (F2, F3, F16). All low severity.

## Evidence (measured 2026-12-22 on `3ee8efd`, macOS, Python 3.13, Textual 8.2.8, httpx 0.29.0)

`cantus/tui/client.py`, `app.py` and `widgets.py` are identical on `main` `e4d6957`.

| # | Observation | Surface |
|---|---|---|
| E1 | Server sending 1 byte/s: `q` still unhandled after 15 s during startup, `r`, row highlight and row select. The server's log shows the slow request in flight. Control with a fast server: 0.5 s | real `cantus tui` in tmux |
| E2 | The same slow server during an automatic poll only: `q` exits in 0.5 s. The timer callback runs in the timer's own task | real `cantus tui` in tmux |
| E3 | 292 kB of gzip is accepted as a 300 MB body | client against a loopback server |
| E4 | A `MemoryError` raised by the client during a poll ends the app. Injected; real memory was not exhausted | headless app |
| E5 | 1000 nodes with one id and 1000 edges (45 kB) give 1,001,000 lines, 10 MB | `format_dataflow` |
| E6 | Row B selected while a poll for row A is waiting: the late answer puts A back. Also with two rows that share an id | headless app |
| E7 | Longest UI freeze while drawing: 0.4–0.8 s for 1 MB and 1.7–3.7 s for 4 MB of realistic items | headless app |
| E8 | 2-byte items (`[0,0,...]`) freeze far longer: 1.3 s for 50 kB, 6.5 s for 250 kB, 27 s for 1 MB. A byte limit alone does not bound drawing | headless app |
| E9 | One value or list filling about 1 MB (a cell, 90,000 argument names, 170,000 routes, a node label, a step summary): freeze 0.16–0.40 s. A length limit per value is not needed | headless app |
| E10 | 1000 rows in every list, 200-character values, 1.25 MB in all: freeze 0.30 s | headless app |
| E11 | With the cursor on the third row, every poll asks for the same workflow three times: redrawing the table fires highlight events | headless app |

`cantus serve` keeps 100 runs (`SessionTracker.DEFAULT_MAX_ENTRIES`) and does not compress. It has no
limit on tools or on the steps of a run, so an honest server can reach any limit in principle.

## Decisions

- **D1 No network wait in a message handler.** Startup, `r`, highlight and select start background
  work and return. At most one refresh is in flight; `r` during a refresh does not queue a second.
- **D2 Overall deadline per request: 5 s,** from sending to the last byte, the value of today's
  per-read timeout. A request over it counts as unreachable, so Health says so. Not a CLI flag.
- **D3 Body limit: 1 MiB,** counted while reading, for error answers too. Over it the answer is
  dropped and Health (or the Inspector) says that the response is too large.
- **D4 No compressed answers.** The client asks for `identity` and rejects any other
  `Content-Encoding`: httpx expands a whole chunk before a limit can count it.
- **D5 Row limit: 1000 per list,** in every table and text pane, then a line saying how many are not
  shown. Dataflow's 1000 lines count nodes and edges together, which also bounds E5.
- **D6 The latest selection wins.** Each selection gets a sequence number; an answer is drawn only if
  its number is current. Row ids are not compared, because ids can repeat.
- **D7 `MemoryError` is not caught.** D3–D5 keep the client well below it, and code that runs after a
  real one is unreliable.
- **D8 The Inspector shows that it is loading** once a new run is selected, never the previous trace.

## Amendments (after the challenger gate)

- **M1 (D6, D8) What a selection is.** Only the user moving to, or pressing Enter on, a row. The
  table restoring its cursor after a poll is not one: it sends no request, draws no "loading", and a
  poll asks for the selected run once. With repeated ids the cursor stays on its row if that row
  still has the same id.
- **M2 (D1, D6) One Inspector request at a time.** A new selection cancels the one before it.
- **M3 (D1) The timer shares the single refresh** with startup and `r`: a tick during a refresh is
  skipped.
- **M4 (goal) A number.** Against any server within D2–D5, a key press takes effect within 1 s on the
  machine that runs stage 8; the record names the machine. Slower machines are not promised a number.
- **M5 (D2) A timeout has its own text** in Health and the Inspector, not "unreachable" and not "no
  recorded steps". A server that cannot be connected to stays "unreachable".
- **M6 (D4) A rejected encoding has its own text.** Before the spec freezes, one probe through a real
  tunnel shows whether `identity` is honoured; if it is not, D4 comes back to the user.
- **M7 (D5) How a list is cut.** The first 1000 entries are kept, production stops there, and the
  notice is not a selectable row.
- **M8 (D7) Shutdown and secrets.** `q` during a request exits with status 0 and no traceback, on
  Python 3.10 too; no new code keeps a token in a local variable, because Textual prints locals.
- **M9 (D3) An honest size.** The spec records the size of a real roll-up with many tools, as the
  basis for 1 MiB.
- **M10 (D2) A basis for 5 s.** The tunnel probe of M6 also records the size and the total time of a
  real roll-up. If the time comes close to 5 s, D2 goes back to the user.

Stated plainly for D7: if a real `MemoryError` happens, the app still ends. E4 was injected.

## Open question for the user

The version that carries this epic is not decided (0.7.2 or another; 0.8.0 belongs to epic 0003 and
waits for Colab). The user decides at release time.

## Contract surface

Two releases in a row change the same surface: 0.7.1's migration guide (T-0042) covers
`FetchResult.error` and `FetchResult.status`, and this epic then changes the items below.

New texts in Health and the Inspector, truncated lists, new `FetchResult.error` values,
`IntrospectionClient(timeout=)` meaning the whole request instead of each read, and `CantusTUI`
mounting before its first fetch has finished (subclasses and headless tests may rely on it). CHANGELOG
and migration entries wait until T-0042 has landed; the release after 0.7.1 carries this epic.

## Out of scope

- Server-side limits or paging in `cantus serve`.
- CPU or memory use of the terminal itself.
- The display items T-0041 dropped (C1–C5, N3).

## Trust boundary

A hostile, broken or slow server, or anything between it and the TUI, controlling the timing, size and
content of every response.

## Expected tickets

T-0049 (time and selection: D1, D2, D6, D8) and one more (size: D3, D4, D5, D7). Both touch the same
files, so they run one after the other. Splitting by file instead would rewrite `_get` once, not
twice. Stage 4 decides. New ticket ids start at T-0051 and are requested from the coordinating session.
