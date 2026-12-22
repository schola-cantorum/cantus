# T-0041 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0041-tui-renders-server-values-as-text.md`. Spec rows
TR-58–64 and TR-74 (AC-10, AC-16) from `traceability.md` §3.9 and §3.12; the spec's design note
"TUI" (`spec.en.md`); carried findings C2-5, C2-6, V2-F3, V2-F5, V2-F6 (P1) and C2-7, C2-8, C2-23,
R2-F12, V2-F10, V2-F11, V2-F12, R2-F11, K2-F13, C2-20 (part) (P2) from `review/round-2.md`; the
user's decision D2 (the reading of AC-16, `ticket-rules.md`); shared rules in `ticket-rules.md`.
Contract decisions D1–D32 are in `reports/T-0037` to `reports/T-0040` and `reports/T-0036`; this
ticket continues the numbering (D33–D41).

Stage 5 entry: T-0031 is `done` on `main`; this branch starts at `3ac4c51` (checked 2026-12-16).
T-0036 (PR #93, not merged) touches `cantus/tui/__init__.py` (a docstring), `tests/tui/test_cli_tui.py`
and `docs/site/tui.md:9, :12`; this ticket does not change those lines.

The `harness-challenger` gate ran on the first draft on 2026-12-16 (verdict: conditional). This
revision takes R1–R15, G2, the alternatives A1, A3, A4, A5, A6, A8 and A7 as a stated reading; it
answers G3 with the docs row. Under the user's standing instruction of 2026-12-15 (take the main
session's recommendation on every open decision and carry on to the epic's end), the decisions
below are the main session's recommendations and the table counts as approved with them; the
revision was not sent through the challenger a second time. Approved on 2026-12-16 under that
standing instruction, with the decisions and rows below.

Measured on this branch's base before drafting (2026-12-16; textual 8.2.8; a pilot-driven
`CantusTUI` with a stub client, 140×40):

- Every pane parses server strings as Textual markup. `"]x[/]"` as a session id, Tool name,
  permissions field, dataflow label or health version crashes the app with `MarkupError`;
  `"[bold]b[/bold]"` crashes the Dataflow pane; DataTable cells render `"[bold]b[/bold]"` as a bold
  `b` and turn `"][@click=app.quit]x"` into a live `@click app.quit` span. The OSC 52 string
  `"\x1b]52;c;aGk=\x07"` reaches the cell and the Health pane unchanged (minus the `\x07` in a
  DataTable cell).
- Each of these crashes the app at its first poll: duplicate session ids (`DuplicateKey`); a
  snapshot or health body that is a list; `sessions` a string; a session item that is an integer;
  `permissions` a string; an unhashable dataflow node id; `properties` a list; `depth` values `"x"`
  and `3`; a workflow body that is a list; a step that is a string. `gated_routes` as a string does
  not crash (it lists its characters).
- A 401, 403 or any other non-200 answer gives `FetchResult(ok=False, error="HTTP <code>")`, and the
  Health pane says `— down (server unreachable)` whatever the status.
- The run id from the server goes into `/introspection/workflows/{run_id}` unencoded. With the real
  client, an id holding any ASCII control character makes httpx raise `InvalidURL`, which
  `workflow()` does not catch: `cantus tui` crashes at its first poll (seen in a tmux pane).
- Checked for this revision: a Textual `Content` built from a string compares equal to that
  string, `DataTable` accepts it as a cell and `default_cell_formatter` returns it without spans, a
  click on a `Content("][@click=app.quit]x")` cell does not quit; `Static.update(Content(...))`
  renders the text without parsing it. `urllib.parse.quote` leaves `.` alone and httpx removes dot
  segments, so a run id `..` requests `/introspection`; with the dots written as `%2E` the path
  stays `/introspection/workflows/%2E%2E`. `quote("\ud800")` raises `UnicodeEncodeError`;
  `json.loads("[" * 100000)` raises `RecursionError`, which `except ValueError` does not catch.
- Baseline feasibility for D41: the base code's `cantus tui` in a detached tmux pane on a private
  socket with `set-clipboard on`, against a stub server with the OSC 52 string in a session's
  `source`, `started_at` and the health version, created 14 paste buffers holding `hi` in six
  seconds. The base turns a run id holding ESC into the `InvalidURL` crash above, so the baseline
  fixture keeps control characters out of ids.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-10 "C0 and C1 control characters other than newline shown as `\xNN`"** is read with the
  ticket's escaping rule (C2-8, R2-F11, V2-F10): C0 (U+0000–U+001F), DEL (U+007F) and C1
  (U+0080–U+009F) as `\xNN` with lower-case hex; Unicode format characters (category Cf: bidi
  overrides and isolates, zero-width characters, U+FEFF), the line and paragraph separators U+2028
  and U+2029, and lone surrogates as `\uNNNN` (`\UNNNNNNNN` above U+FFFF), lower-case hex. Newline
  is escaped too, everywhere (D34): the ticket allows keeping it "only where a pane is multi-line
  by design", and no field needs it.
- **TR-63 "duplicate session ids … the affected row shows `?`"** is read as the ticket states (V2-F3):
  duplicate ids are valid and render as separate rows; `?` marks malformed values only (D36).
- **"For `DataTable` panes the affected cell shows `?`"** (ticket, AC-10) applies to a malformed
  value inside a body that is a JSON object. A body that is not an object at all is read as a
  failed fetch: the panes it feeds keep their last good data, as they do when the server cannot be
  reached, and the Health pane names the problem (D36, D37) (R15).
- **TR-64 "400 or 403"** is read as every answer whose status is not 200 (C2-5, V2-F11; D37).
- **AC-10 "the exported `format_*` helpers keep returning `str`"**: they still return `str`; the
  strings they return are escaped (D35).
- **AC-16** is read as the user decided (D2): fields reachable through HTTP (Tool names,
  descriptions, argument keys) are planted in a real `cantus serve`; server-generated fields come
  from a stub HTTP server process replaying fixed JSON; the OSC 52 check runs in a terminal that
  supports it, with a v0.7.0 baseline showing the clipboard does change before the fix. **"The
  terminal clipboard"** is read as tmux's paste buffers, which is where tmux with
  `set-clipboard on` puts an OSC 52 write (A7): a desktop terminal's clipboard is the user's own
  and is not overwritten by a test.

## Contract decisions

### D33 — One escaping function, plain `Content` everywhere (A1)

A private module `cantus/tui/_text.py` holds the rules. `display(value)` turns one server value
into display text per the field rules of D36: `str` as is, `int` and `float` (not `bool`) through
`str()`, `None` or a missing key as `""`; then the characters of AC-10's reading escaped. A string
that is cut for display (the eight-character run id of `short_id`) is cut first and escaped after,
so an escape is never split.

Panes pass Textual `Content` objects built with `Content(text)` (never `Content.from_markup` and
never a `str`, which Textual parses as markup) to `DataTable.add_row` and `Static.update`.
`Content` compares equal to its plain string, so tests that compare cells with strings keep
working; a `Content` built this way has no spans, so no style or `@click` action can come from a
server value.

Backslashes are not escaped. Option not taken: escaping `\` as `\\` makes a literal `\x1b` typed
in a description distinguishable from an escaped ESC, at the cost of doubling every backslash in a
Windows path a student sees; the spoof it prevents is cosmetic.

### D34 — Newline is escaped everywhere (A3)

A newline in any server value, a step summary included, shows as `\x0a`. A real cantus server
never puts one in a summary (they are built from `repr` and type names), and keeping it would let a
crafted summary print a fake step line (R2-F11). One rule, no `multiline` parameter.

### D35 — Exported helpers and panes (K2-F13)

`format_step`, `format_dataflow`, `format_replay`, `format_inspector_header` keep returning `str`;
the server values in their output are escaped per D33/D34, and malformed shapes give `?` per D36
instead of raising. `short_id`, `session_counts`, `max_queue_depth`, `active_tool_names` no longer
raise on malformed input. Each `Static` pane's `.body` stays a `str`: the plain text shown. The
table panes (`SessionsPane`, `ToolsPane`, `QueuePane`) become `DataTable[Content]` instead of
`DataTable[str]`; their cells are `Content` objects. `FetchResult` gains a field (D37).

### D36 — Field rules and malformed data, per pane (V2-F3, C2-6, V2-F12, R7)

"Object" means a JSON object (`dict`), "list" a JSON array, "integer" a JSON integer (`int`, not
`bool`; `3.0` is not one). Field rules:

| Kind of field | Fields | Accepted, and shown | Anything else |
|---|---|---|---|
| text | session `id`, `source`, `status`, `started_at`; Tool `name`, `description`; channel `channel`, `kind`; `cantus_version`; `auth_mode`; dataflow `label`, `kind`; step `kind`, `type`, `summary`; a `properties` key; a gated route | string as is; integer or float through `str()`; null or missing as empty | `?` |
| flag | `dashboard_requires_auth`, `introspection_requires_auth` | `true`/`false` as `True`/`False` (as today) | `?`; missing `?` (as today) |
| count | session `event_count`; queue `depth`; step `index` | integer through `str()`; `depth` null as `—` (as today); `event_count` missing as `0` (as today); `index` missing as `?` (as today) | `?`; ignored by Health's counts and max depth |
| id | dataflow node `id`; edge `source`, `target` | string or integer | the node's line uses its `label`, else `?`; an edge whose `source` is not a known node id is not listed (as today); a `target` that is not a known id is shown as text (or `?`) |

Shapes:

| Input | Pane | Shown |
|---|---|---|
| snapshot body not an object, or not JSON | Sessions, Tools, Queue, Permissions, Dataflow | keep the last good data (a failed fetch, R15) |
| health body not an object, or not JSON | Health | per D37 |
| workflow body not an object | Inspector | header, then `?` |
| `sessions`, `tools`, `queues` not a list | that table | one row, every cell `?` |
| an item of those lists not an object | that table | its row, every cell `?` |
| `dataflow` not an object; `nodes` or `edges` not a list | Dataflow | `?` |
| a node or edge not an object | Dataflow | a node: its line `?`; an edge: not listed |
| `permissions` not an object | Permissions | each of the four lines ends `?`; Health auth `?` |
| `gated_routes` not a list | Permissions | `gated_routes: ?` |
| `args_schema` or `properties` not an object | Tools | args cell `?` |
| `steps` not a list | Inspector | header, then `?` |
| a step not an object | Inspector | its line `?` |
| duplicate session ids | Sessions | separate rows (D39) |

**Backstop (A4).** `_fetch` updates each pane inside its own `try`; an exception a pane raises on
data no rule above foresaw makes that pane show `?` and is written to Textual's log, and the other
panes still update. The client treats a body it cannot parse for any reason (`ValueError`,
`RecursionError`) as not JSON. The app keeps running and the next poll updates every pane (TR-63).

### D37 — Failed answers and the Health pane (C2-5, V2-F11, K2-F13, R8)

`FetchResult` gains `status: int | None = None`, the HTTP status when the server answered. For an
answer other than 200 (and other than the workflow 404, which stays `ok=True, data=None`), `error`
becomes `"HTTP <status>: <detail>"` when the JSON body is an object with a string `detail` (cut to
120 characters, then escaped per D33), otherwise `"HTTP <status>"`. A 200 whose body is not JSON
keeps `status=200` and `error="invalid JSON"`. A transport failure keeps `status=None` and today's
`error` text.

Health pane, from the two fetches (`/health` = H, `/introspection` = S). "Answered" = a status
other than 200; "unreachable" = transport failure; "bad" = 200 with a body that is not JSON or not
an object.

| H | S | Line 1 | Line 2 | Line 3 |
|---|---|---|---|---|
| unreachable | unreachable | `— down (server unreachable)` (unchanged) | — | — |
| ok | ok | `up · cantus <version>` (unchanged) | runs line (unchanged) | depth and auth (unchanged) |
| ok | answered | `up · cantus <version>` | `/introspection answered HTTP <s>: <detail>` | — |
| ok | unreachable or bad | `up · cantus <version>` | `/introspection unreachable` or `/introspection sent an invalid response` | — |
| answered | any | `— /health answered HTTP <s>: <detail>` | the S line as in the rows above, or the runs line when S is ok | depth and auth when S is ok |
| unreachable or bad | ok, answered or bad | `— /health unreachable` or `— /health sent an invalid response` | as above | as above |

"Answered" is used rather than "refused", because a 404 or a 5xx is not a refusal. The panes fed
by a failed fetch keep their last good data, as today for an outage.

The tui page (and its mirror) describes these lines (C2-20 part, G3) and says that `?` marks a
value the server sent in an unexpected shape and that control characters are shown as `\xNN`.

Option not taken: handling only 4xx (the ticket's list); a 5xx with its `detail` helps a student as
much, and one rule covers both.

### D38 — The run id in the request path (C2-23, R2-F12, R3, R4)

`IntrospectionClient.workflow(run_id)` writes the id as one path segment: `quote(run_id, safe="")`
with every `.` written as `%2E`, so `..` and `.` cannot become dot segments. An id that cannot be
put in a URL (a lone surrogate, or a URL httpx refuses as invalid or too long) gives
`FetchResult(ok=False, error="invalid run id")`; the Inspector shows the header and `?`.

### D39 — Row keys

`SessionsPane` adds rows without server-derived keys (Textual's automatic keys) and keeps its own
index → session list, so duplicate or empty ids cannot collide. After a poll the cursor goes back
to the first row whose id equals the previously selected id (as today for unique ids).

### D40 — Contract items for T-0042 (ticket-rules §2)

Appended to the ticket's Comments: `FetchResult.status` (new field) and the new `error` texts;
`IntrospectionClient.workflow` encodes the run id and returns an error for one it cannot encode;
the Health pane's lines of D37; panes render server values as plain text with control and format
characters (newline included) escaped, and the `format_*` helpers return escaped text; the table
panes are `DataTable[Content]`; malformed data shows `?` per pane instead of raising; duplicate
session ids are separate rows.

### D41 — Stage 8 harness (AC-16, user decision D2, V2-F5, V2-F6, R9–R11, A5, A6, G2)

Terminal: tmux 3.6b on a private socket (`tmux -L t0041 -f /dev/null`), a detached session of
160×50 so no outer terminal receives OSC 52, `set -s set-clipboard on` and `remain-on-exit on`
before anything runs in it; the record is `tmux list-buffers` before and after, the pane captured
after switching to each tab (keys 1–5, with a session selected for the Inspector), and the
process still alive. Three or more polls are counted from the server's request log. Identity per
ADR-0018: commit, wheel hash, `cantus.__file__` and version, Python, OS; every process runs from a
directory outside the checkout and is stopped by its process id on a port checked free.

1. **Positive control.** `printf` writes an OSC 52 sequence ended by BEL, then one ended by ST
   (`ESC \`), into a pane: each creates a paste buffer. This shows the detector works.
2. **Baseline (v0.7.0 from PyPI).** A stub server process replays a baseline fixture with the OSC
   52 string (BEL and ST variants) in fields that do not crash v0.7.0 (session `source`,
   `started_at`, the health version): the paste buffers change. If they do not, the record says the
   check is vacuous and AC-16's clipboard clause stays open for the user to decide (R10).
3. **Ticket build, stub server.** The full fixture: every crafted string in every field of
   traceability §3.9 and C2-7, ids included, plus malformed shapes from D36 on a later poll.
4. **Ticket build, real `cantus serve`**, once with auth `none` and once with `bearer` (token from
   the environment, not printed): a registry with Tools whose names, descriptions and argument
   names hold crafted strings (the registry checks no names), and `POST /tools/<name>` calls with
   crafted JSON keys so that Sessions and the Inspector show recorded runs (G2); under `bearer` the
   crafted Tool paths also appear in `gated_routes` (A6).

Pass: in 3 and 4 the panes show the crafted values escaped (compared with the expected strings),
the paste buffers are unchanged, and the process is alive after three polls.

## Slice order (red-first rows)

1. Escaping and plain rendering (D33, D34, D35). 2. Field rules and malformed data (D36, D39).
3. Failed answers (D37). 4. Run id (D38). 5. Docs.

A row marked **R\*** is expected red, but some of its cases may already pass on the base (they are
listed); each such case is proven by a mutation instead, recorded in `reports/T-0041/mutations.txt`
with an unmutated control. Mutations run after the last change under `cantus/` and again after
review fixes.

## Test plan table

**helpers** = the exported `format_*` and counting functions called directly; **pilot** = `CantusTUI`
driven by Textual's pilot with the existing `FakeClient`; a table cell is read through
`default_cell_formatter(cell)` (what `DataTable` renders) and a `Static` pane through `.visual`
(its `plain` text and spans), never through the raw value passed in (R5); **client** =
`IntrospectionClient` against `respx`; **docs**; **S8**. "Crafted" = the four strings of
traceability §3.9, plus `"\x9b"`, `"\r"`, `"\t"`, `"\x7f"`, `"\x1b[2J"`, `"\x1b]52;c;aGk=\x1b\\"`,
`"\u202e"`, `"\u200b"`, `"\u2028"`, `"\u2029"`, `"\ufeff"`, `"\ud800"` and `"a\nb"`. New tests:
`tests/tui/test_server_values.py`, `tests/tui/test_malformed_data.py`, `tests/docs/test_tui_page.py`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | pilot | Every crafted string in each field of TR-58–61 plus C2-7's (session `id`, `source`, `status`, `started_at`; step `index`, `kind`, `type`, `summary`; Inspector header `source`, `status`; Tool name, description, `properties` keys; channel name and kind; health version; the four permissions fields and a gated route; dataflow node `id`, `label`, `kind`, edge `label` and `target`; a 4xx `detail`): the app does not crash; the rendered text equals the expected escaped string; the rendered cell or `.visual` has no spans | TR-58–62, C2-7, C2-8, A8, D33, D34 | AC-10 | slice 1; red on the base for every markup or control string (`MarkupError`, spans, raw ESC); expected strings written out by hand |
| R | pilot | A click on a Sessions `source` cell and a `status` cell holding `"][@click=app.quit]x"` leaves the app running | TR-58, R12 | AC-10 | slice 1; the base turns that cell into a live `@click app.quit` span (measured: `default_cell_formatter` gives the span) |
| R | helpers | `format_step`, `format_dataflow`, `format_replay`, `format_inspector_header`, `short_id` return `str` with crafted values escaped: `"\x1b"` → `\x1b`, `"\x9b"` → `\x9b`, `"\x7f"` → `\x7f`, `"\u202e"` → `\u202e`, `"\u2028"` → `\u2028`, `"\ud800"` → `\ud800`, `"a\nb"` → `a\x0ab` (a step summary too); `short_id("\x1b"*9)` → `\x1b` × 8 escaped, no escape cut | V2-F10, R2-F11, D33–D35 | AC-10 | slice 1 |
| R\* | pilot | Each field rule and each shape of D36: the pane shows what D36 says; the app keeps running; a second poll with good data updates every pane. Includes an edge whose `source` is a list, `true` and `3.0` as integers, flags as strings | TR-63, C2-6, V2-F3, V2-F12, R6, R7, D36 | AC-10 | slice 2; green on the base and proven by mutation: an edge `target` string that is not a node id; `permissions` null |
| R | pilot | Backstop: a pane update that raises (a `FakeClient` value that makes a formatter raise, injected by replacing one formatter) shows `?` in that pane only, and the next poll updates every pane | A4, D36 | AC-10 | slice 2 |
| R | pilot | Duplicate session ids: two rows; moving the cursor to the second and re-polling keeps the cursor on the first row with that id | TR-63, D39 | AC-10 | slice 2 |
| R\* | helpers | `session_counts`, `max_queue_depth`, `active_tool_names` with non-object items, non-integer depths (`"x"`, `true`, `3.0`), non-string sources and statuses: no exception; counts and depth ignore malformed entries | D35, D36 | AC-10 | slice 2; green on the base: `active_tool_names` with a non-string source (existing test) |
| R\* | client | Status 400, 401, 403, 404 (snapshot and health), 415, 422, 500: `ok=False`, `status=<code>`, `error="HTTP <code>: <detail>"`; a missing `detail`, a non-string `detail`, a body that is a list, a non-JSON body: `error="HTTP <code>"`; a 300-character `detail` is cut to 120 before escaping; a crafted `detail` is escaped; a 200 with a non-JSON body and a 200 with `"[" * 100000`: `ok=False, status=200, error="invalid JSON"` | TR-64, C2-5, V2-F11, R6, D37 | AC-10 | slice 3; green on the base and proven by mutation: workflow 404 → `ok=True, data=None`; a connection error → `status=None` |
| R | pilot | Health pane, every row of D37's table, with `FakeClient` results carrying `status` and `error`; after a failure the snapshot-fed panes keep their last good data | TR-64, R8, D37 | AC-10 | slice 3 |
| R | client | `workflow` request paths: `"../x?y#z%2F"` → `/introspection/workflows/%2E%2E%2Fx%3Fy%23z%252F`; `".."` → `/introspection/workflows/%2E%2E`; `"."` → `/introspection/workflows/%2E`; `"\x1b]52"`, `"\ud800"`, `"a" * 70000` → `ok=False, error="invalid run id"` with no request sent | C2-23, R2-F12, R3, R4, D38 | AC-10 | slice 4; the paths read from `request.url.raw_path` |
| G | pilot | Cursor kept by id after a re-poll (unique ids): select row 2, poll, the cursor is on the same id | D39 | AC-10 | new test of existing behaviour; mutation: `update_sessions` without restoring the cursor → fails |
| G | pilot | Last good data kept on an outage: the existing `test_unreachable_server_degrades_then_recovers` and `test_new_tabs_retain_last_good_data_on_outage` | — | AC-10 | existing tests; mutation: the panes repainted from an empty snapshot when the fetch fails → both fail |
| R | docs | `docs/site/tui.md` and its mirror: the Health pane description names the lines of D37 (exact sentences checked) and explains `?` and `\xNN` | C2-20 (part), G3 | AC-12 (ticket) | slice 5 |
| P | docs | The tui pages' new sentences read naturally in both languages | C2-20 | AC-12 (ticket) | judged at stage 6 |
| S8 | terminal | D41 steps 1–4 | TR-74, D2, V2-F5, V2-F6, D41 | AC-16 | surface: a real terminal (tmux pane, pty) |

## Existing tests changed by this ticket (not rows)

None expected: `Content` compares equal to its plain string, so the cell and `.body` comparisons in
`tests/tui/test_app.py` hold for values without escaped characters (checked: `Content("echo") ==
"echo"`). Any existing test that changes is listed in the coverage report with its reason.
`tests/tui/test_client.py` has no non-200 case besides the workflow 404, which is unchanged.

## Not verified by any row

- Terminals other than tmux (iTerm2, Terminal.app, Windows Terminal) for OSC 52 (A7).
- A long value wraps in a text pane, and the wrapped part can look like a line of its own (stage 7, C1).
- Fonts and how a terminal draws the escaped text; wide characters and emoji widths.
- Right-to-left letters (Arabic, Hebrew) are content, not controls, and still render right to left.
- A cantus server older than v0.7.0 (other field names) is not exercised.

## Notes added after approval (the rows above are unchanged)

- **Clicks (row 2) moved to the text panes.** Measured on the base: a click never runs an action
  written in a table cell, whatever `default_cell_formatter` puts in its spans, so the row's test
  was green there and proved nothing. A click on the Health, Permissions, Dataflow or Inspector
  pane does run it: `][@click=app.quit]x` as the health version quits the app. The test clicks
  those four panes (red on the base, all four).
- **Row 1's shape.** One app per crafted string, with the string in every text field at once and
  every pane compared, instead of one app per field and string. A 4xx `detail` is covered at the
  client (escaped) and in the Health pane (`markup-in-detail`). Counts (`event_count`, `depth`,
  `index`) take no text; a string there shows `?` (D36). Extra strings: NUL, a tag character above
  U+FFFF, a Windows path, Chinese with an emoji.
- **Fields.** `null` in `event_count` or `index` shows `?`. A missing or null `auth_mode` and
  `cantus_version` show `?`, as a missing one did. A session whose `id` cannot be an id shows `run
  ?` and `?` in the Inspector, and no request is sent for it.
- **`FetchResult.error` for a 200 that is not JSON** is `invalid JSON` without the parser's message.
- **Inspector, beyond D37's table.** When the server refuses the trace, the Inspector shows
  `HTTP <status>: <detail>`; before, it said the run had no recorded steps. An unreachable server
  still gets that placeholder.
- **Optional parameters** `snapshot_problem`, `health_problem` (`HealthPane.update_health`) and
  `problem` (`InspectorPane.show_run`), and the methods `mark_malformed()` on every pane and
  `SessionsPane.has_selection()`, are new on exported classes: contract items, beside D40's.
- **Test files.** The Health rows are in `tests/tui/test_failed_answers.py`; the client rows are in
  the existing `tests/tui/test_client.py`.
- **Green on the base**, each proven by a mutation: `started-number` (M9), `edge-target-unknown`
  (M10), `permissions-null` (M11), `properties-null` (M12), `depth-null` (M13), the workflow 404
  (M23), a connection error without a status (M24), `active_tool_names` with a non-string source
  (M26). In row 1 and the helpers row: ordinary text, and helpers given markup or a backslash,
  which they returned unchanged before too (M6 for the backslash).

- **After stages 6 to 8** (`stage6.md`, `review/security-T-0041.md`, `stage8/`):
  - **Table cells are rich `Text`, not `Content` (D33, D35, D40).** Textual cannot measure a `Content`
    cell and cut every value to its column header's width. The reason the plan gave for `Content`,
    that it compares equal to a string, is gone with it: tests that compared cells with strings now
    compare `str(cell)` (six lines in `tests/tui/test_app.py`, six in `tests/legacy/`). The text
    panes keep `Content`. Contract item: `DataTable[Text]`.
  - **Step `index` is a text field (D36).** The table listed it as a count, while row 1 and TR-59
    want a crafted index shown literally; the spec wins. Missing, null and other shapes show `?`.
  - **Missing or malformed (D36).** `null` in `nodes` or `edges` counts as missing. `null` in
    `sessions`, `queues` or `tools` is a row of `?` (`tools` still falls back to a v0.6 server's
    `skills`). A `null` workflow body is `?`. A node without a usable label or id is `?`. Edges
    without any node show the "no components" text.
  - **Detail (D37)**: limited to 120 characters as shown on screen, never inside an escape, instead
    of cut and then escaped. The text of a transport error is escaped too.
  - **Empty run id (D38, D39)**: no request, `invalid run id`; its row is selected again after a poll.
  - **Names.** D33's `display()` became one function per kind of field (`as_text`, `as_flag`,
    `as_count`). The new tests use their own stub clients, not the existing `FakeClient`.
  - Health's total counts every item of `sessions`, malformed ones too: it is the number of rows.

## Coverage report (2026-12-22, on `048a012`)

Full suite: see `stage6.md`, last section. Mutations M1–M29 (with M2b and M20b), each with an
unmutated control: 31 of 31 killed (`mutations.txt`). Measured by `tests/tui` alone, lines and
branches: `_text.py` 100 %, `widgets.py` 98 %, `client.py` 98 %, `app.py` 93 %.

| Seam | Tests | Mutations | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|
| pilot, plain text | 22 strings, each in every text field, all panes compared; 4 clicks; drawn column widths | M1, M2, M2b, M3, M4 | AC-10 (TR-58–62) | how a terminal draws the text: stage 8 |
| helpers | 22 strings, the run-id cut, 7 junk shapes × 8 helpers, counts | M5, M6, M26 | AC-10 | an integer of more than 4300 digits (`str()` refuses it; JSON parsing refuses it first) |
| pilot, malformed data | 63 shapes, each compared on all panes (two whole-snapshot cases leave Health to the next row) and after recovery; duplicate and empty ids; cursor; 7 backstop cases | M7–M15, M28, M29 | AC-10 (TR-63) | none |
| pilot, failed answers | 14 combinations of the two endpoints, 5 trace answers; the existing outage tests | M16, M17, M25 | AC-10 (TR-64) | none |
| client | 9 statuses × 2 endpoints, 7 bodies without a detail, cut and escape, 4 bad 200s, 7 run ids, 3 unusable ids | M18–M24, M20b | AC-10 | lines 67→73, 71→73: an auth mode whose token is not set (unchanged code) |
| docs | the quoted lines compared with what the panes draw, both locales | M27 | AC-12 (ticket) | P row judged at stage 6 |
| S8 | `stage8/`: 64 checks | — | AC-16 | other terminals, Windows, Linux |
