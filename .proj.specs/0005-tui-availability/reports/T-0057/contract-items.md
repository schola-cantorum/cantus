# T-0057: every contract item of epic 0005 and where it is recorded

Changed after the challenger's report (`challenger.md`). Built on 2026-12-26 on `1d5e8e4` from the running lists in the Comments of T-0052, T-0053, T-0056, T-0049, T-0055 and T-0054, their
test plans, and the spec's twelve items (S1 to S12, `spec.en.md`, "Contract surface"). A later ticket changed some items; the table
has what `main` does, not what the first list said.

- **Shipped**: P = seen on both builds with `contract_probe.py` (`contract-probe-0.7.1.txt`, `contract-probe-main.txt`); G = a code block
  of the guide, the before block run on both builds and the after block on the new one (`guide_blocks.py`); H = `guide_by_hand.py`, on both; C = read in the code of `main`, at the name given, and held by the ticket's own tests, on that build only.
  A letter is about the item's main point. Its other conditions are C where no letter is given for them: a proxy, a status before the timeout, `cancel_all()`, `current_session()`, an `@` in a path, the border of Queue.
- **Kind**: B breaking for somebody, C behaviour change, A additive, I internal.
- **CHANGELOG** names the section; **Guide** gives entry IDs of `docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md`.

## Command and screen

| # | Item | Source | Shipped | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|---|
| 1 | Unusable token, URL, proxy settings or `SSL_CERT_FILE`: one line on stderr, nothing drawn, status 1 (was a report and 0) | T-0054; S11 | G, C `_run_to_the_end` | B | Breaking | C1 |
| 2 | Status 1 after any crash (was 0); `main()` returns 1 | T-0054; S11 | C `_run_to_the_end`, `cli._cmd_tui` | B | Breaking | C1 |
| 3 | `run_tui` raises `SystemExit(1)` for 1 and 2; returns `None` when the user leaves | T-0054; S11 | P, G | B | Breaking | C1 |
| 4 | Tokens refused at once: space or line break at the end, control character, not ASCII; a space at the start with `api-key` only | T-0054; S3 | P | B | Breaking | C1, N3 |
| 5 | T-0068: `--poll-interval` takes a finite number, at least 0.01; anything else gives the usage and one line, status 2 | T-0068/1, 2 | scenario `interval` of stage 8 on 0.7.1 and on the new build | B | Breaking | C2; with the smaller values that ran before |
| 59 | T-0068: `run_tui(poll_interval=)` and `CantusTUI(poll_interval=)` raise `ValueError` for the same values, a `bool` and what is no number; `1e9` in place of 0 or `inf` | T-0068/4 | G | B | Breaking | C2 |
| 6 | 5 seconds for each whole request; a slow server says `timed out` | T-0052; S1, S2 | P | B | Breaking | C3 |
| 7 | At most 1,048,576 bytes of body; a larger roll-up cannot be shown | T-0053; S3 | P (`limit`, `large`) | B | Breaking | C3 |
| 8 | `Accept-Encoding: identity`; an encoded answer is refused | T-0053; S3 | P | B | Breaking | C3 |
| 9 | Texts of Health and the Inspector for 6 to 8; `server unreachable` only when both requests were | T-0052, T-0053; S8 | C `_problem`, `_reached` | C | Added | C3 |
| 10 | 1000 rows or lines, 50,000 characters for each pane; value limits 500, 80, 24; names end with `, …` | T-0056; S9 | P, C `_text.py` | C | Changed | C4 |
| 11 | Titles ` · N hidden`, ` · long text cut` | T-0056; S10 | P | A | Added | C4 |
| 12 | Every key works while a request runs; `r` does nothing during a refresh; the poll timer runs from the start | T-0049; S4 | P (moves), C `_start_refresh` | C | Fixed | C5, with the timer: the next refresh can follow a slow first one at once |
| 13 | No pause before a request for a trace: holding `Down` sends one for each run | T-0049 | P (`calls`) | C | Changed | C5 |
| 14 | `(loading…)` and the new header at once; the header follows each refresh; a selected run that is gone gives way to the first row | T-0055, T-0056; S6 | P | A | Added; Fixed (the first row, as before) | C5, P3 |
| 15 | After a refresh the cursor stays on its row with repeated ids or without a usable id | T-0055; S6 | P (repeated), C `update_sessions` (without an id) | C | Fixed | C5, P3 |
| 16 | `Ctrl+C` on a mouse selection never ends the app; it can empty the clipboard | T-0055 | C `_TextPane.get_selection`, `_drop_lost_selection` | C | Fixed | neither: nothing to migrate. A finished selection is forgotten when its text goes; only a drag over a place without text empties the clipboard |
| 17 | `Up`, `PageDown`, `Ctrl+End` in an empty list change nothing | T-0055 | C | - | neither: "as before" | - |
| 18 | A crash report has no token, no password, no message of the library | T-0054; S3 | C `_without_values`, `_Kept` | C | Security | C1; the first answer of a refresh, which a report no longer shows: neither, the advice to read a report stays the same |

## `IntrospectionClient` and `FetchResult`

| # | Item | Source | Shipped | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|---|
| 19 | `timeout=` for the whole request; only a finite `int` or `float` above 0 | T-0052; S2 | P, G | B | Breaking | N1 |
| 20 | `TIMED_OUT`, `status` `None` even after a status; also behind an `http` proxy that took the request | T-0052; S1 | P | B | Breaking, Added | N2 |
| 21 | `TOO_LARGE`, `COMPRESSED`; before the status; a 404 for a trace is an error; a 401 loses its reason | T-0053; S1 | P (`large404`) | B | Breaking, Added | N2 |
| 22 | Not connected by the deadline: `ConnectTimeout: `, also for a proxy that does not answer; `ConnectError: ` stays | T-0052 | P, C `_exchange` | C | neither: the text of `error` is no promise | N2, with both cases of a proxy |
| 23 | Every redirect is `HTTP 3xx`; odd targets raised or gave `invalid run id` | T-0053 | P (`odd`) | C | Fixed | N2 |
| 24 | TLS error after the handshake, an answer refused for its framing, HTTP/2: an error without a status | T-0053 | C `_exchange`, `_framing.py` | C | Fixed (TLS) | N2, in general words, and that HTTP/2 is not accepted. For the framing both say what the user sees, "not proper HTTP". Chunk framing and `1xx` answers count to the 5 seconds like the rest: neither |
| 25 | An httpcore that the check cannot follow: `LocalProtocolError: the answer could not be checked` | T-0053 | C `_looked_at` | C | neither: outside the declared range | I1 |
| 26 | A library's message has 500 characters at most; fixed text for a wrong scheme | T-0053, T-0054 | P (scheme), C `_MESSAGE_LIMIT` | C | neither: the text is no promise | N2 |
| 27 | One connection for each request, no cookies, name lookup every time | T-0052; S3 | P (3 connections) | C | Changed | N5 |
| 28 | Token and proxy settings read at every request; a proxy setting that turns bad gives `ConnectError: the proxy settings cannot be used` | T-0052 | P (token), C `_exchange` | C | Changed | N5, with what it means for two clients of one process; the text: neither, it needs a system setting that changes meanwhile |
| 29 | After `aclose()`: `client closed`, no `RuntimeError` | T-0052 | P, G | B | Breaking | N5 |
| 30 | Token errors are `ValueError`, from the constructor and from each call. **T-0052's `UnicodeEncodeError` was replaced by T-0054** | T-0052, T-0054; S3 | P, G | B | Breaking | N3 |
| 31 | Refused by the constructor: port out of range, host such as `xn--a` | T-0054 | P | C | Breaking (one line for `--url`) | N3 |
| 32 | Exceptions keep the type, or the nearest base, and lose message, `__cause__`, attributes; groups stay groups; `RuntimeError` when the type cannot be told | T-0054; S3 | P (`__context__`), C `_without_values` | B | Breaking | N4, with groups, which a proxy port above 65535 gives and which can lose members and levels; the last `RuntimeError`: neither, no type was found that gets there |
| 33 | `repr` masks user name and password, and everything in front of an `@` in a path or query | T-0054 | P (login) | C | neither: too small | N4 |
| 58 | Bound to asyncio: under Trio a request raises `RuntimeError: no running event loop`; 0.7.1 worked there. **In no ticket's list; T-0052 introduced it and missed it.** The user keeps it so (2026-12-26) | Codex, reviewing the merged epic | `trio_probe.py`, both builds, Trio 0.35.0 | B | Breaking | N6 |

## `CantusTUI` and an injected client

| # | Item | Source | Shipped | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|---|
| 34 | Mounted before the first refresh; `action_refresh()` and the table's handlers return at once | T-0049; S4 | P, G | B | Breaking | A1 |
| 35 | A client's exception: return code 1, `WorkerFailed` with `error`; a `RuntimeError` in it when `repr` raises | T-0049 | P, G | B | Breaking | A2, with the `repr` case |
| 36 | Calls are cancelled, that for a trace also by a refresh without the run; a call that raises something else then ends the app; two at once; `aclose` during a call; 0.5 s; a client that swallows every cancellation holds `run()` | T-0049 | P (`cancelled`), C `on_unmount` | B | Breaking | A3, with cancelled calls that have not ended yet; when "leaving" begins, and a program that cancels `run_async()` itself: neither, Textual's own names cover it for all but that program |
| 37 | An injected client brings its own deadline | spec, below S12 | C `_fetch` | C | Breaking | A3 |
| 38 | Only an `Exception`; another `BaseException` ends the refreshes without a word, but `SystemExit` and `KeyboardInterrupt` end the program and after `CancelledError` the next refresh asks again | T-0049 | C `_run` | C | neither: for one kind of test | A2 |
| 39 | Exceptions while leaving go to the log, return code 0; `aclose` as before; also `socksio`'s in the shipped client | T-0049 | C `_run` | C | neither: nobody sees it | A2 |
| 40 | A return code other than 0 is not replaced by 0 | T-0049 | C `exit` | C | neither | A2 |
| 41 | A rebuild posts no `RowHighlighted`; at most one trace for each refresh; `move_cursor` still selects | T-0049, T-0055; S5 | P, G, H | B | Breaking | A4, with what a subclass misses: the first run after the start, and the first row after the selected run is gone |
| 42 | An event without a new selection sends no request | T-0055 | P (`another column`) | C | neither: nothing to do | A4 |
| 43 | An answer is drawn only for the run under the cursor, not after a move under `prevent` | T-0049, T-0055 | C `_fetch_trace`, H (moves inside `prevent()`) | C | neither: nothing to do | A4 |
| 44 | Two more workers for `on_worker_state_changed`, `wait_for_complete`, `cancel_all` | T-0049; S7 | P | C | Breaking | A1 |
| 45 | Private methods: `_refresh_inspector`, `_tick`, `_fetch` | T-0049 | C | I | neither: private | A1, as a hint |
| 60 | The private `IntrospectionClient._client` is gone, and setting it does nothing | no list; the coordinating session | C `_http` | I | neither: private | N5, as a hint |
| 46 | `run_tui` makes the client and hands it over; the CLI calls an internal function | T-0054 | C | I | neither | neither: only a test that replaced `cantus.tui.run_tui` for the CLI would notice |

## Panes and helpers

| # | Item | Source | Shipped | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|---|
| 47 | `format_replay`, `format_dataflow`: 1001 lines, 50,000 characters; `format_step` 500, `format_inspector_header` and the two values of an edge line 80; the lines above a trace or the routes do not count to the 50,000 | T-0056; S9 | P, G | B | Breaking | P1, C4; what does not count: neither, up to 600 characters |
| 48 | `border_title` set at every update from `BORDER_TITLE`; `""` gives the bare notice | T-0056 | P, G | B | Breaking | P2; the empty one: neither, nobody needs a bare notice |
| 49 | All panes bring a round border; two smaller inside; `border: none` hides the notice | T-0056; S10 | P | C | Breaking | P3 |
| 50 | `CantusTUI.CSS` without the three borders | T-0056 | C | C | neither: follows from 49 | P3 |
| 51 | `.body`, `row_count`, `get_row_at`, `current_run_id`, `current_session` know the drawn part; the cursor stops at the last drawn row; corrects T2 and T3 of the 0.7.1 guide | T-0056 | P | B | Breaking | P1, P3 |
| 52 | `update_*` call `mark_malformed()` for no list | T-0056 | C `_Table._fill` | C | neither | P3 |
| 53 | `SkillsPane` and `update_skills` get all of this | T-0056 | C | - | neither: follows | neither: the deprecated names are the same class |
| 54 | `update_health(reachable=)`; corrects T4 of the 0.7.1 guide | T-0052; S8 | C `_reached` | B | Breaking | P4 |
| 55 | `LOADING_TEXT`; `show_run` called more often, with the same `data` | T-0055; S8 | P (export) | C | Added, Breaking | P4 |

## Installation

| # | Item | Source | Shipped | Kind | CHANGELOG | Guide |
|---|---|---|---|---|---|---|
| 56 | `tui` declares rich, anyio, httpcore with bounds | T-0052; S12 | C `pyproject.toml` | C | Changed | I1 |
| 57 | `dev` declares `cryptography` | T-0052 | C `pyproject.toml` | I | neither: `all` had it before, through google-genai | neither: for contributors |

The twelve items of the spec: S1 20, 21; S2 6, 19; S3 4, 7, 8, 18, 27, 30, 32; S4 12, 34; S5 41; S6 14, 15; S7 44; S8 9, 54, 55; S9 10, 47; S10 11, 49; S11 1 to 3; S12 56.
Each is in the guide and in the CHANGELOG; S6 with the first row in both. S5 as built is narrower than 41 with 42; S9 as built also has the character limit (user, 2026-12-23).

## Known issues of 0.7.1 about `cantus tui`

| Known issue in the CHANGELOG of 0.7.1 | Now | Where |
|---|---|---|
| A crash prints token and passwords, status 0 | solved (T-0054) | Breaking, Security |
| A faulty server ends the TUI or stops the keys | solved (T-0052, T-0053, T-0056, T-0049) | Fixed, Security |
| A redirect shows the API key | solved (T-0053, T-0054) | Security, as part of the first |
| The token goes to a proxy | **stays** (user, 2026-12-25), and is wider on Windows and macOS: the system's proxy is read at every request (T-0052's security report, C-2) | Security, last list; guide, opening |
| The token goes to another program: `[::1]`, a port taken over | **stays**; a listener that starts while the TUI runs can get it too, because each request connects again | the same |
| What a server sends back is shown | **stays** | the same |
| Installing `socksio` avoids the crash | true of the start only; a break later still ends the TUI, status 1 | Security, last list; guide, opening |

The other known issues of 0.7.1 (`h11`, webhook size, Discord, `orjson`, `pillow`, `langchain-core`, Python 3.10) are no items of this epic. Which of
them the 0.7.2 section repeats is for the release, which has to look at the versions of that day.

## Every entry of the six lists

Counted in the order of each ticket's Comments; the numbers are those of the tables above. 60 entries, none without a place.

| Entry | Items | Entry | Items | Entry | Items |
|---|---|---|---|---|---|
| T-0052/1 | 20 | T-0052/2 | 6, 19 | T-0052/3 | 22 |
| T-0052/4 | 27, 28 | T-0052/5 | 29 | T-0052/6 | 30 (replaced by T-0054) |
| T-0052/7 | 9, 54 | T-0052/8 | 56, 57 | T-0053/1 | 21 |
| T-0053/2 | 7; framing 24 | T-0053/3 | 7 | T-0053/4 | 8 |
| T-0053/5 | 23 | T-0053/6 | 24 | T-0053/7 | 24, 25 |
| T-0053/8 | 24 | T-0053/9 | 26 | T-0053/10 | 9 |
| T-0056/1 | 10, 11 | T-0056/2 | 10 | T-0056/3 | 47 |
| T-0056/4 | 48 | T-0056/5 | 49 | T-0056/6 | 51 |
| T-0056/7 | 52 | T-0056/8 | 51 | T-0056/9 | 50 |
| T-0056/10 | 14, 51 | T-0056/11 | 53 | T-0049/1 | 12 |
| T-0049/2 | 34, 35 | T-0049/3 | 36 | T-0049/4 | 36 |
| T-0049/5 | 43 | T-0049/6 | 41, 44 | T-0049/7 | 39, 35 |
| T-0049/8 | 40, 36 | T-0049/9 | 13 | T-0049/10 | 45 |
| T-0049/11 | 38 | T-0049/12 | 39 | T-0055/1 | 55 |
| T-0055/2 | 55 | T-0055/3 | 42; several moves at once: C5 and CHANGELOG, "up to one" | T-0055/4 | 15 |
| T-0055/5 | 14 | T-0055/6 | 43 | T-0055/7 | 16 |
| T-0055/8 | 17 | T-0054/1 | 32 | T-0054/2 | 4, 30 |
| T-0054/3 | 26 | T-0054/4 | 31 | T-0054/5 | 33 |
| T-0054/6 | 1 | T-0054/7 | 2, 3 | T-0054/8 | 46 |
| T-0054/9 | known issues, last row | T-0054/10 | 32 | T-0054/11 | 18 |

T-0068's list has six entries, the last one about the page:

| Entry | Items |
|---|---|
| T-0068/1, /2 | 5 |
| T-0068/3 | the words for a value that is no number, and the `=` for a negative special value: neither, the usage says what to do |
| T-0068/4 | 59 |
| T-0068/5 | 33: 0.7.1 did not mask at all, so the difference to T-0054 is none for a reader of these records |
| T-0068/6 | the sentences on the pages |
