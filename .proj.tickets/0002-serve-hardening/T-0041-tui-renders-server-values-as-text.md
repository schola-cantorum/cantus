---
id: T-0041
title: The TUI shows server values as plain text and survives malformed data
epic: 0002-serve-hardening
status: review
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

TUI 收到的所有值一律顯示成純文字，控制字元和 Unicode 格式字元都跳脫；資料格式錯誤時逐個 pane 規定顯示 `?`，不再崩潰；重複的 session id 視為正常、分兩列顯示；4xx 回應會顯示狀態碼和原因，不再一律說「server unreachable」。AC-16 照你核准的解讀：能用 HTTP 塞的欄位用真的 `cantus serve`，其餘用回放固定 JSON 的 stub 伺服器；OSC 52 在支援它的終端機上跑，並先用 v0.7.0 證明修正前剪貼簿真的會被改。

## Comments

- 2026-12-22: the approved plan, with the per-pane tables this ticket's acceptance criteria ask
  for (D36, D37), is `reports/T-0041/test-plan.md`.
- 2026-12-22: contract items for T-0042 (ticket-rules §2; D40 and the plan's notes):
  - `cantus tui` draws every server value as plain text. Control characters (newline included) and
    invisible format characters show as `\xNN`, `\uNNNN` or `\UNNNNNNNN`; the exported `format_*`
    helpers and `short_id` return escaped text.
  - A value of the wrong shape shows `?` instead of ending the app; sessions with the same id are
    separate rows. The counting helpers skip malformed entries instead of raising.
  - The Health pane names the endpoint that failed and the server's reason; `— down (server
    unreachable)` is shown only when neither endpoint answers. The Inspector shows a refusal's
    status and reason.
  - `FetchResult` has a new field `status`; `error` is `HTTP <status>: <detail>`, `invalid JSON`
    or `invalid run id`. `IntrospectionClient.workflow` percent-encodes the run id.
  - `SessionsPane`, `ToolsPane` and `QueuePane` are `DataTable[Content]`, no longer
    `DataTable[str]`. New on exported panes: `mark_malformed()`, `SessionsPane.has_selection()`,
    and optional parameters of `HealthPane.update_health` and `InspectorPane.show_run`.
