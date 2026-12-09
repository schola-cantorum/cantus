---
id: T-0037
title: Remote requests need authentication; the server refuses to start exposed without it
epic: 0002-serve-hardening
status: processing
blocked_by: [T-0031, T-0035]
---

## Context

User stories 4 and 5: binding to `0.0.0.0`, passing a host to `uvicorn.run`, or putting a tunnel or
proxy in front of a loopback server exposes every Tool without authentication. This ticket builds
the request guard's skeleton (classification and the remote gate) and the startup refusal with its
opt-out. Spec AC-01, AC-07, AC-08, AC-15, AC-17; AC-04 and AC-06 for these parts. Shared rules:
`.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

A request guard inside the app `serve()` returns classifies every guarded request as local or remote
and refuses remote requests without authentication; `serve()` and `cantus serve` refuse to start on a
non-loopback bind without authentication unless the operator opts out, and warn when they do; the
behaviour is verified through a real tunnel.

## Acceptance criteria

- **Stage 5 entry:** T-0031 is `done` (K2-F1).
- **Relay probe first** (C2-1-a, C2-2, R2-F1, V2-F8): before the forwarding-header list is fixed,
  record what cloudflared, a Colab port proxy and a Codespaces port forward actually send to uvicorn
  (headers and `scope["server"]`), plus nginx's default `proxy_pass`. Decide, through the challenger
  gate, whether `Via`, `X-Forwarded-Host` and `X-Forwarded-Proto` join the list. Record the probe in
  the epic's `reports/`.
- AC-01 (TR-01–08); AC-07 (TR-44–48); AC-08 (TR-49–51); AC-15 (TR-72, TR-73); AC-17 (TR-75); AC-04
  for the remote refusal (TR-30, TR-31 remote part, C2-9-a); AC-06 for `allow_unauthenticated_remote`
  and malformed environment values through the CLI (TR-39–40 for that field, TR-43).
- **Guard placement** (K2-F8): inside the FastAPI middleware stack of the returned app, so `serve()`
  still returns a `FastAPI` with its `app.state` and routes can be added after return; this is the
  reading of the spec's "wraps the app". Paths are matched with the app's `root_path` removed
  (R2-F2, C2-16, V2-F20); the `lifespan` scope passes through (C2-17).
- **Refusal log format and WebSocket shape** (V2-F1, V2-F2, K2-F7, C2-10-a, R2-F7): fixed here for
  all checks: check name strings, escape rule (method, path and values), truncation, what is logged
  for missing or duplicate headers; WebSocket refusals close with 1008 and are logged.
- `/channels/` under remote classification (C2-4): a remote request to a mounted LINE, Telegram and
  Discord path reaches the channel's own check; a valid signature is queued. A custom
  `WebhookChannel` mounted outside `/channels/` is guarded and the docs say so (K2-F9 behaviour).
- Remaining combinations (C2-11 remote parts, C2-14 env part, C2-15, V2-F14, V2-F15, V2-F16): remote ×
  `api-key`, remote × `introspection_requires_auth=False`, boolean environment variants, `Settings()`
  raised while importing the registry or channels, `host=""`, IPv4-mapped and long-form IPv6 hosts,
  CLI `--host 0.0.0.0 --allow-unauthenticated-remote`, the warning's content checked, and AC-15's
  warning distinguished from the existing ones.
- Readings stated (K2-F4, R2-F4, K2-F12, K2-F14, K2-F15/R2-F17, K2-F16): remote requests skip `Host`
  and `Origin` and rely on authentication; the refusal lives in `serve()`; "a remote request needs
  authentication where its route requires it"; the guard reads settings per request as
  `require_auth` does; the CLI reports settings errors through its error path.
- Messages and docs (R2-F8, R2-F9, R2-F14, R2-F18, C2-1-b, C2-20, V2-F17): the opt-out warning is also
  logged; how to unset an inherited env opt-out; the refusal message names the field and environment
  variable as well as the CLI flag; the serve, quickstart, tui and channel pages (with zh-tw mirrors)
  say that any relay in front of the server needs auth on and no longer claim that `cantus serve`
  does not check remote access (serve.md:110, :175 and the TUI-through-tunnel examples).

## Review findings carried

K2-F1, C2-1-a, C2-1-b, C2-2, R2-F1, V2-F8, C2-4, R2-F2, V2-F1, V2-F2, C2-9-a (P1); C2-10-a, K2-F7,
C2-11 (part), C2-14 (part), C2-15, C2-16, C2-17, V2-F14, V2-F15, V2-F16, V2-F20, K2-F4, R2-F4, K2-F5
(GET aliases), K2-F8, K2-F9, K2-F12, K2-F14, K2-F15, R2-F17, K2-F16, R2-F7, R2-F8, R2-F9, R2-F14,
R2-F18, C2-20 (part), V2-F17 (part) (P2).

## Stage 8

AC-15: real `cantus serve` refusal and opt-out on loopback; a script with `uvicorn.run(host="0.0.0.0")`
and a request from another LAN machine. AC-17: a real cloudflared quick tunnel (unverified if the
service is down, staying open). The relay probe's real runs.

## 給使用者（zh-TW）

這張票做出守門員的骨架：每個請求依連線位址和轉送標頭分成本機或遠端，遠端在沒開 auth 時回 403；`serve()` 和 `cantus serve` 在非 loopback 又沒 auth 時拒絕啟動，opt-out 時發出警告。動工第一步先實測 cloudflared、Colab、Codespaces、nginx 實際送什麼標頭，再決定轉送標頭清單。拒絕的 log 格式和 WebSocket 拒絕方式在這裡定死，後兩張守門員票沿用。文件裡「中繼前面一律要開 auth」也在這張改。stage 8 跑真的 LAN 連線和 cloudflared tunnel。

## Comments
