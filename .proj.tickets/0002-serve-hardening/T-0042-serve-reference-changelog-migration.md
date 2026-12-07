---
id: T-0042
title: Serve reference page under the page runner, CHANGELOG entry and migration guide
epic: 0002-serve-hardening
status: todo
blocked_by: [T-0031, T-0036, T-0037, T-0038, T-0039, T-0040, T-0041]
---

## Context

The behaviour tickets fix the statements they make false (`ticket-rules.md` §2). This ticket adds
what only makes sense once everything has landed: the serve page's reference section for the new
behaviour, the page runner covering that page, and the release records. Spec AC-12 (TR-67, TR-68)
and AC-13 (TR-69). Shared rules: `.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

`docs/site/protocols/serve.md` and its zh-tw mirror describe local and remote requests, the guarded
paths, the four refusals and their log line, the three settings and their validation, the startup
refusal and opt-out, documentation routes under auth, and how to reach a server behind a relay; the
page runs under the page runner; `CHANGELOG.md` and a migration guide record every change.

## Acceptance criteria

- AC-12 for TR-67 and TR-68, with the page-runner rules (V2-F7, C2-21, K2-F11): the page has exactly
  one expected-output block, or every block is skipped with a stated reason; the skip ratchet
  baseline is raised in a deliberate, explained change as ADR-0003 requires; the ticket lists which
  blocks run and why the others cannot.
- A final sweep confirms none of TR-66's statements remains, quoting each page's actual words (C2-20,
  V2-F17), and checks the per-ticket fixes.
- AC-13 (TR-69), with the full set of breaking changes (C2-22, K2-F10): the startup refusal; the
  remote gate for LAN, tunnel, proxy, container and notebook-proxy clients; `/docs` closed to browsers
  under auth; `allowed_hosts` and `allowed_origins` for custom names and front-ends; WebSocket 1008;
  the new `cantus.serve` WARNING records; 415 before 401 (K2-F6); custom `WebhookChannel`s outside
  `/channels/` (K2-F9); `FetchResult.error` and pane `.body` (K2-F13); the install-hint text; and the
  test-client step stating that the base URL must be `localhost` or a loopback IP literal, never
  `testserver` or an `allowed_hosts` name (C2-3, K2-F2).
- The page notes that other users on a shared machine count as local (R2-F5) and that the dashboard
  and introspection route helpers used outside `serve()` get no guard (R2-F13).
- The CHANGELOG entry is produced with `/tw-emoji-release-note`, and the ticket's Comments record that
  run (V2-F18).
- The running contract-surface lists in T-0036–T-0041's Comments are all reflected.

## Review findings carried

C2-3, K2-F2, C2-22, V2-F7 (P1); C2-21, K2-F10, K2-F11, R2-F13, R2-F5, V2-F18, K2-F6 (migration),
K2-F9 (migration), K2-F13 (migration), C2-20 (sweep), V2-F17 (sweep) (P2).

## Stage 8

The documentation site built and the serve page and its mirror read in a real browser (the browser
route of `docs/agents/workflow.md`); the page runner's result on the ticket build.

## 給使用者（zh-TW）

所有行為票落地後的收尾：serve 頁補上新行為的完整說明並納入 page runner（含 expected-output 區塊和刻意調高的 skip ratchet），最後再掃一次確認錯誤敘述都改掉了；用 `/tw-emoji-release-note` 寫 CHANGELOG；migration guide 列出所有會造成破壞的變更，包括 test client 的 base URL 只能用 `localhost` 或 loopback IP。

## Comments
