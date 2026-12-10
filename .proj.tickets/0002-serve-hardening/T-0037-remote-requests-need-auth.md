---
id: T-0037
title: Remote requests need authentication; the server refuses to start exposed without it
epic: 0002-serve-hardening
status: review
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

- Stage 5 entry (2026-12-09): T-0031 is `done` on `main` (K2-F1). Relay probe:
  `.proj.specs/0002-serve-hardening/reports/relay-probe/results.md` (cloudflared, nginx and Colab
  measured; Codespaces skipped by the user). Test plan and contract decisions D1–D4:
  `.proj.specs/0002-serve-hardening/reports/T-0037/test-plan.md`, approved 2026-12-09 after the
  challenger gate.

- Readings stated (they change how the frozen spec is read; judged at stages 6 and 8):
  - AC-01 / spec "reads `Settings` once at build time": a remote request passes only when auth was
    attached at build and `auth_mode` is still on, or the opt-out was set at build and still is
    (K2-F15, R2-F17; settings changed after build can only tighten the gate).
  - §1 "Unix socket … local": a missing or `None` connection address is local; uvicorn reports a Unix
    socket as `(path, None)`, which is present and not loopback, so it is remote (user decision H6).
  - AC-03 / §2.3 "closes with 1008": a refused WebSocket handshake gets the HTTP refusal through the
    `websocket.http.response` extension when the server offers it, else close 1008 (user decision H8).
  - AC-01 "skips the `Host` and `Origin` checks": a request remote only by a forwarding header keeps
    the `Host` check on routes that demand no credential (user decision H2); T-0038 implements it.
  - Spec "wraps the app": the guard sits inside `CantusFastAPI`'s middleware stack (K2-F8). The startup
    refusal lives in `serve()` (K2-F12). "A remote request needs authentication" means where its route
    requires it (K2-F14). The CLI reports settings errors through its own handling (K2-F16).
  - R2-F7's flooding half: refusals are not rate-limited; one record per refusal is accepted.

- Contract surface added (for T-0042's CHANGELOG and migration guide):
  `Settings.allow_unauthenticated_remote` and `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`;
  `cantus serve --allow-unauthenticated-remote`; `serve()` raises `ValueError` for a non-loopback
  `host` with auth `none` and no opt-out (breaking for `Settings(host="0.0.0.0")` callers); the opt-out
  `UserWarning` and its `cantus.serve` log record; local/remote classification (connection address;
  `localhost` and loopback literals local; no address local; Unix sockets and other names remote) and
  the forwarding-header list (`Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, `Via`,
  `X-Forwarded-Host`, `X-Forwarded-Proto`); remote requests with auth `none` get 403
  `Remote access requires authentication` (breaking for in-process test clients on a non-loopback base
  URL, for tunnels and for LAN clients); the refusal log grammar
  (`refused <check>: <method> "<path>" <field>="<value>" …`); WebSocket refusal shape; `/channels/`
  exemption, WebSockets included; custom `WebhookChannel`s outside `/channels/` are now guarded
  (K2-F9); settings changed after build only tighten the gate; `cantus serve` reports invalid settings
  as `cantus serve: error:` with exit 1. For T-0038: the remote-by-header `Host` rule (H2), and the
  `host` record's fields and advice text.

- Stage 5 coverage report (2026-12-10; every run on the final tree before stage 6).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings` | `tests/serve/test_remote_access.py` (4 settings tests, 11 cases) | red first: `AttributeError` on the field, and no `ValidationError` for `maybe`; green. `cantus/config.py` 100% lines | AC-06 (this field) | `allowed_hosts`, `allowed_origins`: T-0038, T-0039 |
  | app from `serve()`: classification and remote gate | `tests/serve/test_remote_access.py` (108 cases in all) | red first: TR-01 (200 before the guard), `localhost` addresses, the 42 forwarding-header cases, `/channels/` and `root_path` (403), auth state after build (200 with the Tool run: the fail-open the challenger named). Guards by mutation, each with a passing control: M1 drop `via` → 7 failed; M2 only IP literals → 2 failed; M3 gate ignores auth → 6 failed (TR-05, TR-06, TR-08, authenticated WebSocket); M4 missing address remote → 2 failed; M5 opt-out ignored → 1 failed; M6 guard only on `/tools/` → 10 failed; M7 no `/channels/` exemption → 3 failed; M8 gate skipped for `text/plain` → 1 failed; M10 `lifespan` not passed → 1 failed; M11 guard as innermost user middleware → 1 failed. `cantus/serve/_guard.py` 99% lines before the non-string host case was added | AC-01, AC-04 | TR-05's "no `Host`/`Origin` check" half and TR-30's order against the 415 check cannot fail until T-0038/T-0039 add those checks; they rerun these rows. `::ffff:127.0.0.1` is loopback without the explicit mapping on Python 3.10.19 and 3.13.11, so that branch's red was not observable |
  | app: refusal record (D2) | same file, record tests (11 cases) | red first: no record, and the body was not the compact `{"detail":"…"}`; green | AC-04 | `<missing>` / `<duplicate:N>` values and the `host`, `origin`, `media-type` fields: T-0038, T-0039 |
  | app: WebSocket refusal | same file, WebSocket tests (4 cases) | red first: the handshake was accepted; green with the denial response (403 + JSON) and with close 1008 when the extension is absent. M9 guard refuses every remote WebSocket → 2 failed | AC-01, AC-04 (reading H8) | a real server's handshake: stage 8 |
  | `serve()`: startup refusal and opt-out | `tests/serve/test_startup_refusal.py` (19 cases) | red first: no `ValueError`; no warning or log record. M12 refusal for every host → 8 failed; M13 refusal ignores auth → 2 failed; M14 warning regardless of auth → 1 failed. `cantus/serve/app.py` 98% lines | AC-07 | — |
  | `cantus serve` | `tests/cli/test_serve_remote.py` (9 cases; `uvicorn.run` replaced, nothing binds) | red first: opt-out flag unknown (`SystemExit: 2`), `--help`, uncaught `ValidationError`. M15 no startup refusal → 2 failed; M16 registry import does not catch settings errors → 1 failed. The opt-out text printed once was also seen in a real loopback process (`--allow-unauthenticated-remote`, stopped by pid). `cantus/cli.py` 92% lines | AC-06, AC-08 | uncovered lines are the pre-existing `tui` command and channel-attribute errors |
  | docs | `tests/docs/test_serve_remote_statements.py` (13 exact quotes, both languages) | red first: 13 failed; green after the rewrites. `tests/docs/` 194 passed; `npm run docs:build` complete; `npm run docs:api` leaves `docs/api/` unchanged | AC-12 (this ticket's part) | the wording of the new section in both languages: P row, judged at stage 6 |
  | whole repository | full pytest, ruff, mypy, dev-path check, verify-project | 2109 passed, 3 skipped (2110 with the non-string host case); ruff and mypy clean; both scripts pass; the changed modules compile on Python 3.10.19 | — | the suite was not run on Python 3.10 or 3.11 locally; CI runs them |

