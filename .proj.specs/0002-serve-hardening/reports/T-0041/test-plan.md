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

DRAFT — not yet approved.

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
- The run id from the server goes into `/introspection/workflows/{run_id}` unencoded.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-10 "C0 and C1 control characters other than newline shown as `\xNN`"** is read with the
  ticket's escaping rule (C2-8, R2-F11, V2-F10): C0 (U+0000–U+001F), DEL (U+007F) and C1
  (U+0080–U+009F) as `\xNN` with lower-case hex; Unicode format characters (category Cf: bidi
  overrides and isolates, zero-width characters) and the line and paragraph separators U+2028,
  U+2029 as `\uNNNN` (`\UNNNNNNNN` above U+FFFF), lower-case hex; newline kept only where D34 says.
- **TR-63 "duplicate session ids … the affected row shows `?`"** is read as the ticket states (V2-F3):
  duplicate ids are valid and render as separate rows; `?` marks malformed values only (D36).
- **TR-64 "400 or 403"** is read as every non-success status the server answers with (C2-5, V2-F11;
  D37).
- **AC-10 "the exported `format_*` helpers keep returning `str`"**: they still return `str`; the
  strings they return are escaped (D35).
- **AC-16** is read as the user decided (D2): fields reachable through HTTP (Tool names,
  descriptions, argument keys) are planted in a real `cantus serve`; server-generated fields come
  from a stub HTTP server process replaying fixed JSON; the OSC 52 check runs in a terminal that
  supports it, with a v0.7.0 baseline showing the clipboard does change before the fix (D41).

## Contract decisions

### D33 — One escaping function, applied to every server value

A private function `cantus/tui/_text.py: display(value, *, multiline=False) -> str` turns one
server value into display text: `str` as is, `int` and `float` (not `bool`) through `str()`,
`None` as `""`, anything else as `?` (D36); then the characters of AC-10's reading escaped (newline
too unless `multiline`). Panes build `rich.text.Text` objects from its output (`Text(s)`, never
`Text.from_markup`) and pass those to `DataTable.add_row` and `Static.update`, so no string from
the server is parsed as markup.

Backslashes are not escaped. Option not taken: escaping `\` as `\\` makes a literal `\x1b` typed in
a description distinguishable from an escaped ESC, at the cost of doubling every backslash in a
Windows path a student sees. The spoof it prevents is cosmetic (it shows text, it runs nothing).

### D34 — Where newline is kept

Kept only in a workflow step's `summary`, in the Inspector (a summary is free text and is shown
untruncated by design). Everywhere else, in every DataTable cell and every value interpolated into
a line of a `Static` pane, a newline is shown as `\x0a`, so a value cannot start a fake line.

### D35 — Exported helpers and panes (K2-F13)

`format_step`, `format_dataflow`, `format_replay`, `format_inspector_header` keep returning `str`;
the server values in their output are escaped per D33/D34, and malformed shapes give `?` per D36
instead of raising. `short_id`, `session_counts`, `max_queue_depth`, `active_tool_names` no longer
raise on malformed input (D36). Each pane's `.body` (the `Static` panes) stays a `str`: the plain
text shown. `FetchResult` gains a field (D37). Contract items for T-0042 in D40.

### D36 — Malformed data, per pane (V2-F3, C2-6, V2-F12)

"Object" means a JSON object (`dict`), "list" a JSON array, "integer" a JSON integer (`int`, not
`bool`; `3.0` is not one). A string field holding a number is shown with `str()`; a string field
holding `true`, a list or an object shows `?`.

| Input | Pane | Shown |
|---|---|---|
| snapshot body not an object | Sessions, Tools, Queue, Permissions, Dataflow | keep the last good data (as for a failed fetch) |
| snapshot body not an object | Health | the up line, then `/introspection: ? (not an object)` |
| health body not an object | Health | version `?` |
| workflow body not an object | Inspector | header, then `?` |
| `sessions`, `tools`, `queues` not a list | that table | one row, every cell `?` |
| an item of those lists not an object | that table | its row, every cell `?` |
| `dataflow` not an object; `nodes` or `edges` not a list | Dataflow | `?` |
| a node or edge not an object | Dataflow | its line `?` |
| a node `id` not a string or integer (e.g. a list) | Dataflow | the node's line with `?` as its label fallback; no edge attaches to it |
| an edge `target` not a known node id | Dataflow | the target shown via D33 (`?` if not a string or integer) |
| `permissions` not an object | Permissions | each of the four lines ends `?`; Health auth `?` |
| `gated_routes` not a list | Permissions | `gated_routes: ?` |
| an item of `gated_routes` not a string | Permissions | that item `?` |
| `args_schema` or `properties` not an object | Tools | args cell `?` |
| `depth` not an integer or `null` | Queue | depth cell `?`; ignored by Health's max depth |
| `event_count` not an integer | Sessions | events cell `?` |
| `steps` not a list | Inspector | header, then `?` |
| a step not an object | Inspector | its line `?` |
| duplicate session ids | Sessions | separate rows (row keys are not the server's ids); the cursor stays on the first row with the previously selected id |

A string field outside this table (an id, a name, a status, a version) is shown per D33. The app
keeps running and the next poll updates every pane (TR-63).

### D37 — Failed answers (C2-5, V2-F11, K2-F13)

`FetchResult` gains `status: int | None = None`, the HTTP status when the server answered. For a
non-2xx answer, `error` becomes `"HTTP <status>: <detail>"` when the JSON body has a string `detail`
(cut to 200 characters, then escaped per D33), otherwise `"HTTP <status>"`; this holds for 4xx and
5xx alike. A transport failure keeps `status=None` and today's `error` text.

Health pane:

- both fetches failed without an answer: `— down (server unreachable)` (unchanged);
- an answer with a non-2xx status to either fetch: the first line names it, e.g.
  `— refused: /introspection HTTP 403: Origin not allowed`; when `/health` answered 200 and only
  `/introspection` failed, the up line stays first and the refusal is the second line;
- the panes fed by the failed fetch keep their last good data, as today for an outage (a failure of
  one endpoint does not blank panes fed by others).

The tui page (and its mirror) gains a sentence on the refusal line (C2-20 part).

Option not taken: showing only 4xx (the ticket's list); a 5xx with its `detail` helps a student as
much, and treating every answer alike is one rule.

### D38 — The run id in the request path (C2-23, R2-F12)

`IntrospectionClient.workflow(run_id)` percent-encodes the id with `urllib.parse.quote(run_id,
safe="")`, so `/`, `..`, `?`, `#` and `%` stay inside the one path segment.

### D39 — Row keys

`SessionsPane` adds rows without server-derived keys (Textual's automatic keys) and keeps its own
index → session list, so duplicate or empty ids cannot collide (spec design note).

### D40 — Contract items for T-0042 (ticket-rules §2)

Appended to the ticket's Comments: `FetchResult.status` (new field) and the new `error` text;
`IntrospectionClient.workflow` encodes the run id; the Health pane's refusal line; panes render
server values as plain text with control and format characters escaped, and the `format_*`
helpers return escaped text; malformed data shows `?` per pane instead of raising; duplicate
session ids are separate rows.

### D41 — Stage 8 harness (AC-16, user decision D2, V2-F5, V2-F6)

A real terminal: tmux 3.6b on a private socket (`tmux -L`), a detached session so no outer terminal
receives OSC 52, with `set-clipboard on`, so an OSC 52 write lands in tmux's paste buffers
(`tmux list-buffers`). Two servers on free loopback ports: a real `cantus serve` from the ticket
wheel whose registry holds Tools with crafted names (as far as the registry accepts them),
descriptions and argument names; and a stub HTTP server process (stdlib `http.server`) replaying
fixed JSON for `/introspection`, `/health` and a workflow, with the crafted strings in ids, sources,
statuses, timestamps, versions, permissions, dataflow labels, queue names and step fields. `cantus
tui` runs in the tmux pane against each for at least three polls; the record is the pane captured
after each poll, `tmux list-buffers` before and after, and the process still alive. The same
protocol on a v0.7.0 install from PyPI is the baseline: if the baseline does not change the paste
buffers, the check is vacuous and the stage-8 record says so (V2-F6).

## Slice order (red-first rows)

1. Escaping and plain rendering (D33, D34, D35). 2. Malformed data (D36, D39). 3. Failed answers
(D37). 4. Run id (D38). 5. Docs.

## Test plan table

**helpers** = the exported `format_*` and counting functions called directly; **pilot** = `CantusTUI`
driven by Textual's pilot with the existing `FakeClient` (`tests/tui/test_app.py`), reading each
pane's rendered content (`Static` panes: `.body` and the rendered `Text`; tables: the cell `Text`
objects); **client** = `IntrospectionClient` against `respx` (`tests/tui/test_client.py`);
**docs**; **S8**. "Crafted" = the four strings of traceability §3.9, plus `"\x9b"`, `"\r"`, `"\t"`,
`"\x7f"`, `"\u202e"` (bidi override), `"\u200b"` (zero-width space), `"\u2028"`, and `"a\nb"`. New
tests: `tests/tui/test_server_values.py`, `tests/tui/test_malformed_data.py`,
`tests/docs/test_tui_page.py`.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | pilot | Every crafted string in each field of TR-58–61 plus C2-7's (session `id`, `source`, `status`, `started_at`; step `index`, `kind`, `type`, `summary`; Inspector header `source`, `status`; Tool name, description, `properties` keys; channel name and kind; health version; the four permissions fields and a gated route; dataflow node `id`, `label`, `kind`, edge `label` and `target`): the app does not crash; the pane's text shows the value literally with D33's escapes; no `Text` produced from a server value carries a style or `@click` meta | TR-58–62, C2-7, C2-8, D33 | AC-10 | slice 1; one case per field × string; clicking the Sessions row with the `@click` id does not quit |
| R | helpers | `format_step`, `format_dataflow`, `format_replay`, `format_inspector_header` return `str`; crafted values come back escaped: `"\x1b"` → `\x1b`, `"\x9b"` → `\x9b`, `"\x7f"` → `\x7f`, `"\u202e"` → `\u202e`, `"\u2028"` → `\u2028`; `"a\nb"` → `a\x0ab` except in a step summary | V2-F10, R2-F11, D34, D35 | AC-10 | slice 1; expected strings written out by hand |
| R | pilot | Newline: `"a\nb"` as a session source, a Tool description, a dataflow label and the health version shows `a\x0ab`; as a step summary it spans two lines | D34 | AC-10 | slice 1 |
| R | pilot | Each row of D36's table: the pane shows what the table says; the app keeps running; a second poll with good data updates every pane | TR-63, C2-6, V2-F3, V2-F12, D36 | AC-10 | slice 2; integer cases include `true` and `3.0` |
| R | pilot | Duplicate session ids: two rows; moving the cursor between them and a re-poll keep the selection on the first row with that id | TR-63, D39 | AC-10 | slice 2 |
| R | helpers | `session_counts`, `max_queue_depth`, `active_tool_names` with non-object items, non-integer depths (`"x"`, `true`, `3.0`), non-string sources: no exception; counts and depth ignore malformed entries | D35, D36 | AC-10 | slice 2 |
| R | client | Status 400, 401, 403, 404 (snapshot and health), 415, 422, 500: `ok=False`, `status=<code>`, `error="HTTP <code>: <detail>"`; a missing `detail`, a non-string `detail`, a non-JSON body: `error="HTTP <code>"`; a 300-character `detail` is cut to 200; a crafted `detail` is escaped; workflow 404 still `ok=True, data=None`; a connection error keeps `status=None` | TR-64, C2-5, V2-F11, D37 | AC-10 | slice 3 |
| R | pilot | Health pane: snapshot and health both 403 with `detail` → the refusal line names the endpoint, status and detail; health 200 and snapshot 401 → up line, then the refusal line; both unreachable → `— down (server unreachable)`; after a refusal the snapshot-fed panes keep their last good data | TR-64, D37 | AC-10 | slice 3 |
| R | client | `workflow("../x?y#z%2F")` requests the path `/introspection/workflows/..%2Fx%3Fy%23z%252F` | C2-23, R2-F12, D38 | AC-10 | slice 4; `respx` route matched on the raw path |
| G | pilot | Existing behaviour kept: the five tabs, pause, manual refresh, last-good-data on outage, the Inspector follows the cursor (the current tests in `tests/tui/test_app.py`) | — | AC-10 | existing tests; mutation: `update_sessions` rebuilds without restoring the cursor → the existing cursor test fails |
| R | docs | `docs/site/tui.md` and its mirror describe the refusal line of D37 (exact sentence checked) and no longer say the Health pane shows only reachable/unreachable | C2-20 (part) | AC-12 (ticket) | slice 5 |
| P | docs | The tui pages' new sentence reads naturally in both languages | C2-20 | AC-12 (ticket) | judged at stage 6 |
| S8 | terminal | D41: `cantus tui` from the ticket wheel in a tmux pane against the real `cantus serve` (planted Tools) and against the stub server: every pane renders the crafted values literally (captured pane text compared with the expected escaped strings), `tmux list-buffers` unchanged, the process alive after ≥3 polls; the v0.7.0 baseline under the same protocol | TR-74, D2, V2-F5, V2-F6, D41 | AC-16 | surface: a real terminal (tmux pane, pty); stop each process by its id; ports checked free |

## Existing tests changed by this ticket (not rows)

Tests in `tests/tui/test_app.py` that compare a pane's `.body` or a cell with a raw string keep
passing when the value holds no character D33 escapes; any that changes is listed in the coverage
report with its reason. `tests/tui/test_client.py`'s non-200 cases gain the `status` field and the
new `error` text.

## Not verified by any row

- Terminals other than tmux (iTerm2, Terminal.app, Windows Terminal) for OSC 52.
- Fonts and how a terminal draws the escaped text; wide characters and emoji widths.
- Right-to-left text that is not a format character (Arabic, Hebrew letters) still renders right to
  left: it is content, not a control.
