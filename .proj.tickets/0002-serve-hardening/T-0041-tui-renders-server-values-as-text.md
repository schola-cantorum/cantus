---
id: T-0041
title: The TUI shows server values as plain text and survives malformed data
epic: 0002-serve-hardening
status: done
blocked_by: [T-0031]
---

## Context

User stories 7 and 8 and OQ-020: `cantus tui` parses server strings as Textual markup, passes
terminal control sequences through, crashes on malformed data, and shows every refusal as "server
unreachable". Spec AC-10, AC-16 (TR-58–64, TR-74). Client-side only. Shared rules:
`.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

Every value the TUI receives renders as literal text with control characters escaped; malformed
data degrades per pane instead of crashing; 4xx answers are shown with their status and `detail`.

## Acceptance criteria

- AC-10 (TR-58–64) with the full field list (C2-7): adds dataflow node `kind`, the `id` and `target`
  fallbacks, and the Inspector header's `source` and `status`.
- **Malformed data, per pane** (V2-F3, C2-6): the ticket states, for each pane, what is shown for each
  malformed shape — non-object snapshot, health or workflow; non-list collections; string
  `permissions` or `gated_routes`; unhashable dataflow ids; mixed or non-integer `depth` and
  `event_count` (including `true` and `3.0`, V2-F12). For `DataTable` panes the affected cell shows
  `?`; for `Static` panes the affected line shows `?`. Duplicate session ids are valid and render as
  separate rows.
- **4xx answers** (C2-5, V2-F11): 400, 401, 403, 404, 415 and other 4xx are shown with the status and
  `detail` (escaped like any server value); a missing or non-string `detail` shows the status only;
  a failure of one endpoint does not blank panes fed by others.
- Escaping (C2-8, R2-F11, V2-F10): C0, C1 and DEL escaped as `\xNN` with lower-case hex; Unicode
  format characters (bidi overrides, zero-width) shown as `\uNNNN`; newline kept only where a pane
  is multi-line by design.
- A run id from the server is percent-encoded before it goes into a request path (C2-23, R2-F12).
- Public symbols (K2-F13): the change to `FetchResult.error` and to exported panes' `.body` is listed
  for the migration guide.
- The tui page (with zh-tw mirror) describes the new Health message (C2-20 part).
- **AC-16 reading** (user decision D2, V2-F5, V2-F6): fields reachable through HTTP (Tool names,
  descriptions, argument keys) are planted in a real `cantus serve`; server-generated fields (ids,
  timestamps, status, versions) come from a stub HTTP server process replaying fixed JSON; the OSC 52
  check runs in a terminal that supports OSC 52, with a v0.7.0 baseline showing the clipboard does
  change before the fix.

## Review findings carried

C2-5, C2-6, V2-F3, V2-F5, V2-F6 (P1); C2-7, C2-8, C2-23, R2-F12, V2-F10, V2-F11, V2-F12, R2-F11,
K2-F13, C2-20 (part) (P2).

## Stage 8

AC-16 as read above, in a real terminal, over at least three polls.

## 給使用者（zh-TW）

TUI 收到的所有值一律顯示成純文字，控制字元和 Unicode 格式字元都跳脫；資料格式錯誤時逐個 pane 規定顯示 `?`，不再崩潰；重複的 session id 視為正常、分兩列顯示；server 只要有回應但不是 200（不只 4xx），就顯示是哪個端點、狀態碼和原因，不再一律說「server unreachable」；某個 run 的步驟被拒絕時，Inspector 也會說明。換行同樣跳脫，一個值不能假裝成另一行。AC-16 照你核准的解讀：能用 HTTP 塞的欄位用真的 `cantus serve`，其餘用回放固定 JSON 的 stub 伺服器；OSC 52 在 tmux 裡跑，以它的 paste buffer 代表剪貼簿（不動使用者自己的剪貼簿），並先用 v0.7.0 證明修正前真的會被改。

## Comments

- 2026-12-22: the approved plan, with the per-pane tables this ticket's acceptance criteria ask
  for (D36, D37), is `reports/T-0041/test-plan.md`.
- 2026-12-22: contract items for T-0042 (ticket-rules §2; D40 and the plan's notes):
  - `cantus tui` draws every server value as plain text. Control characters (newline included) and
    invisible format characters show as `\xNN`, `\uNNNN` or `\UNNNNNNNN`; the exported `format_*`
    helpers, `short_id` and the text panes' `.body` hold escaped text. `short_id` accepts any value.
  - A value of the wrong shape shows `?` instead of ending the app; sessions with the same id are
    separate rows. The counting helpers skip malformed entries instead of raising.
  - The Health pane names the endpoint that failed and the server's reason; `— down (server
    unreachable)` is shown only when neither endpoint answers. The Inspector shows a refusal's
    status and reason.
  - `FetchResult` has a new field `status`; `error` is `HTTP <status>: <detail>`, `invalid JSON`
    or `invalid run id`. `IntrospectionClient.workflow` percent-encodes the run id.
  - `SessionsPane`, `ToolsPane` and `QueuePane` are `DataTable[Text]` (rich), no longer
    `DataTable[str]`: compare `str(cell)`. Their rows have no key from the server any more
    (`get_row(run_id)` does not work). New on exported panes: `mark_malformed()`, `SessionsPane.has_selection()`,
    and optional parameters of `HealthPane.update_health` and `InspectorPane.show_run`.
    `update_health(reachable=...)` now means "the server answered at least one endpoint". New
    constant `cantus.tui.client.INVALID_RUN_ID`.
- 2026-12-22: records: stage 6 `reports/T-0041/stage6.md`, stage 7 `review/security-T-0041.md` (0
  findings at the report threshold), stage 8 `reports/T-0041/stage8/`, mutations
  `reports/T-0041/mutations.txt`.
- 2026-12-22: left for a later ticket (older than this one): a server can still slow, freeze or
  exhaust the TUI (no overall deadline, no size limit, dataflow output of nodes × edges), and the
  Inspector can briefly show the previous run when a poll and a selection overlap.
