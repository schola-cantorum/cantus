---
id: T-0037
title: Remote requests need authentication; the server refuses to start exposed without it
epic: 0002-serve-hardening
status: done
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

這張票做出守門員的骨架：每個請求依連線位址和轉送標頭分成本機或遠端，遠端在沒開 auth 時回 403；`serve()` 和 `cantus serve` 在非 loopback 又沒 auth 時拒絕啟動，opt-out 時發出警告。動工第一步實測了 cloudflared、nginx、Colab 實際送什麼標頭（Codespaces 依你的決定跳過），再決定轉送標頭清單共 7 個，其中 `Via` 是 Colab 唯一的標記。拒絕的 log 格式和 WebSocket 拒絕方式在這裡定死，後兩張守門員票沿用。文件裡「中繼前面一律要開 auth」也在這張改。

做完的樣子，依你 2026-12-09、12-10 的決定：
- WebSocket 被拒絕時回跟 HTTP 一樣的 403 和 JSON；server 不支援時才用 1008 關閉（H8）。
- 連線位址缺少算本機；Unix socket 和 `testserver` 這類名稱算遠端（H6）。
- 只因轉送標頭而算遠端的請求，在不需要憑證的路由上仍要做 Host 檢查（H2）；這條由 T-0038 實作。
- build 之後才改設定，不會讓遠端請求通過；有開 auth 時 opt-out 不起作用。
- `cantus serve` 會自己把 opt-out 警告印在 stderr 一次。

stage 8 跑了真的 CLI、用本機 LAN IP 打 `0.0.0.0` 的 server、cloudflared tunnel（含 TUI）和真實 WebSocket，都通過。依你 2026-12-10 的決定：第二台 LAN 機器那部分記成未驗證；Colab 不跑，文件裡「Colab port proxy 算遠端」的說法已經拿掉。

## Comments

- Stage 5 entry (2026-12-09): T-0031 is `done` on `main` (K2-F1). Relay probe:
  `.proj.specs/0002-serve-hardening/reports/relay-probe/results.md` (cloudflared, nginx and Colab
  measured; Codespaces skipped by the user, so this part of the "relay probe first" criterion is
  partly met and no page claims Codespaces is remote). Test plan and contract decisions D1–D4:
  `.proj.specs/0002-serve-hardening/reports/T-0037/test-plan.md`, approved 2026-12-09 after the
  challenger gate; its notes record what stage 6 and 7 added on 2026-12-10.

- Stage 6 and 7 (2026-12-10): findings and dispositions in
  `.proj.specs/0002-serve-hardening/reports/T-0037/stage6.md`; security report in
  `.proj.specs/0002-serve-hardening/review/security-T-0037.md` (no finding at the report threshold).

- Readings stated (they change how the frozen spec is read; judged at stages 6 and 8):
  - AC-01 / spec "reads `Settings` once at build time": with the auth dependencies attached at
    build, a remote request passes only while `auth_mode` is still on; without them, only when the
    opt-out was set at build and still is (K2-F15, R2-F17). For remote requests, settings changed
    after build can only tighten the gate. (`require_auth` still reads `auth_mode` per request, so
    turning auth off after build opens local requests, as before this ticket.)
  - §1 "Unix socket … local": a missing or `None` connection address is local; uvicorn 0.55 reports
    a Unix socket as `(path, None)`, which is present and not loopback, so it is remote (user decision
    H6). Other servers or versions may report none; the docs say to turn auth on for a Unix socket.
  - AC-03 / §2.3 "closes with 1008": a refused WebSocket handshake gets the HTTP refusal through the
    `websocket.http.response` extension when the server offers it, else close 1008 (user decision H8).
  - AC-01 "skips the `Host` and `Origin` checks": a request remote only by a forwarding header keeps
    the `Host` check on routes that demand no credential (user decision H2); T-0038 implements and
    documents it, and decides where "this route demands no credential" comes from.
  - K2-F4/R2-F4: the reading "a browser cannot use a forwarding header to bypass" is not adopted; a
    DNS-rebinding page is same-origin and can add one, which is what H2 answers.
  - Spec "wraps the app": the guard sits inside `CantusFastAPI`'s middleware stack (K2-F8). The startup
    refusal lives in `serve()` (K2-F12). "A remote request needs authentication" means where its route
    requires it (K2-F14). The CLI reports settings errors through its own handling (K2-F16).
  - R2-F7's flooding half: refusals are not rate-limited; one record per refusal is accepted.
  - ticket-rules §3 assigns the `Host not allowed` log advice (C2-1, R2-F1) to this ticket; it moves to
    T-0038 with the `host` record, because `Host: 0.0.0.0` (R2-F16) is decided there.

- Contract surface added (for T-0042's CHANGELOG and migration guide):
  - `Settings.allow_unauthenticated_remote` and `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`;
    `cantus serve --allow-unauthenticated-remote` (also in `--help`).
  - `serve()` raises `ValueError` for a non-loopback `host` (an empty string included) with auth `none`
    and no opt-out: breaking for `Settings(host="0.0.0.0")` callers. The opt-out `UserWarning` and its
    `cantus.serve` log record, also on a loopback host; no effect with auth on.
  - Local/remote classification: connection address; `localhost` and loopback literals local; no
    address local; Unix sockets, other names and malformed addresses remote. The forwarding-header
    list: `Forwarded`, `X-Forwarded-For`, `X-Real-IP`, `CF-Connecting-IP`, `Via`, `X-Forwarded-Host`,
    `X-Forwarded-Proto`.
  - Remote requests with auth `none` get 403 `Remote access requires authentication`: breaking for
    in-process test clients on a non-loopback base URL, for tunnels and for LAN clients. A refused
    request to a legacy alias route carries no `Deprecation`/`Link` header and logs no alias notice
    (exception to epic 0001's AC-27, K2-F5).
  - The guard runs before Starlette's error and user middleware: middleware a host adds never sees a
    refused request, and routes added after `serve()` returns are guarded.
  - The refusal log grammar (`refused <check>: <method> "<path>" <field>="<value>" …`, escaping, the
    200-character cut, `<missing>`, `<duplicate:N>`); the WebSocket refusal shape.
  - `/channels/` exemption, WebSockets included, matched after removing `root_path`; custom
    `WebhookChannel`s outside `/channels/` are now guarded (K2-F9).
  - `cantus serve` reports invalid settings as `cantus serve: error:` with exit 1, including a
    `Settings()` built while the registry or a channel module imports (`invalid settings: …`), and
    prints the opt-out warning as `cantus serve: WARNING: …`.
  - Left for T-0042 (stage-6 P-24): the Settings table and the CLI flag lists on the serve and
    quickstart pages; `docs/migrations/MIGRATION_v0.3.6_to_v0.4.0.md:88` still shows
    `CANTUS_SERVE_HOST=0.0.0.0` (historic guide, not edited).
  - For T-0038: the remote-by-header `Host` rule (H2), the `host` record's fields and advice text.

- Stage 5 coverage report (2026-12-10). Every number below is from the final tree, after the stage-6,
  stage-7 and delta-review fixes; `reports/T-0037/mutations.log` holds each mutation's diff, selected tests,
  control and failing test ids from that run.

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `Settings` | `tests/serve/test_remote_access.py`, 11 settings cases | red first: `AttributeError` on the field, and no `ValidationError` for `maybe`; green. `cantus/config.py` 100% lines | AC-06 (this field) | `allowed_hosts`, `allowed_origins`: T-0038, T-0039 |
  | app from `serve()`: classification and remote gate | `tests/serve/test_remote_access.py` (131 cases in all), `tests/legacy/test_remote_guard_aliases.py` (3) | red first: TR-01 (200 before the guard), `localhost` addresses, the forwarding-header cases, `/channels/` and `root_path` (403), auth state after build (200 with the Tool run). Mutations, each with a passing control: M1 drop `via` → 7 failed; M2 only IP literals → 2; M3 gate refuses every remote request unless opted out → 6 (TR-05, TR-06, TR-08, authenticated WebSocket); M4 missing address remote → 2; M5 opt-out ignored → 1; M6 guard only on `/tools/` → 7; M7 no `/channels/` exemption → 3; M8 gate skipped for `text/plain` → 1; M10 `lifespan` not passed → 1; M11 guard as innermost user middleware → 1; M16 turning auth off falls back to the opt-out → 1. `cantus/serve/_guard.py` 100% lines (one partial branch), `_aliases.py` 100% | AC-01, AC-04 | TR-05's "no `Host`/`Origin` check" half and TR-30's order against the 415 check cannot fail until T-0038/T-0039 add those checks; they rerun these rows. The refused-alias test's "no `Deprecation`/`Link`" assertion holds for any guard placed before routing, so it documents the exception rather than detecting a regression. `::ffff:127.0.0.1` is loopback without the explicit mapping on Python 3.10.19 and 3.13.11, so that branch's red was not observable. Cutting `root_path` only at a `/` boundary has no observable effect on the exemption (a mutation removing it fails no test); it is kept to match Starlette |
  | app: refusal record (D2) | same file, 24 record cases | red first: no record; body not the compact `{"detail":"…"}`. M17 cut at 200 instead of 199 plus `…` → 2 failed. Boundaries: methods of 20 and 21 letters, paths of 200 and 201 characters, an escape at the cut, U+2028 / U+2029 / U+202E / U+FEFF and an astral format character, malformed address | AC-04 | `header_log_value` (`<missing>`, `<duplicate:N>`) is tested directly: no check of this ticket logs a header value; T-0038/T-0039 use it |
  | app: WebSocket refusal | same file, 7 WebSocket cases | red first: the handshake was accepted; green with the denial response (403 + JSON) and with close 1008 plus the record when the extension is empty, `None` or absent; refused through a forwarding header too. M9 guard refuses every remote WebSocket → 2 failed | AC-01, AC-04 (reading H8) | a real server's handshake: stage 8 |
  | `serve()`: startup refusal and opt-out | `tests/serve/test_startup_refusal.py` (19 cases) | red first: no `ValueError`; no warning or log record. M12 refusal for every host → 8 failed; M13 refusal and warning ignore auth → 3. `cantus/serve/app.py` 98% lines | AC-07 | — |
  | `cantus serve` | `tests/cli/test_serve_remote.py` (12 cases; `uvicorn.run` replaced, nothing binds) | red first: flag unknown (`SystemExit: 2`), `--help`, uncaught `ValidationError`. M14 no startup refusal → 2 failed; M15 registry import does not catch settings errors → 1; M18 the CLI does not print the opt-out warning itself → 6. `cantus/cli.py` 97% lines | AC-06, AC-08 | the uncovered lines are pre-existing channel-attribute errors. "Never binds" is asserted as `uvicorn.run` not called; the real process is stage 8 |
  | docs | `tests/docs/test_serve_remote_statements.py` (15 exact quotes, both languages) | red first: 13 failed (two `tui.md` quotes added at stage 6); green. `tests/docs/` 196 passed; `npm run docs:build` complete; `npm run docs:api` leaves `docs/api/` unchanged | AC-12 (this ticket's part) | the wording of the new section in both languages: P row, judged at stage 6. The Colab sentence was removed after stage 8 (the user chose not to run the Colab row) |
  | whole repository | full pytest, ruff, mypy, dev-path check, verify-project | 2141 passed, 3 skipped; ruff and mypy clean; both scripts pass; the changed modules compile on Python 3.10.19 | — | the suite was not run on Python 3.10 or 3.11 locally; CI runs them |

- Stage 8 (2026-12-10). Ticket build: commit `bb6b402` (the last commit that changes `cantus/`),
  `git archive` into a directory outside the checkout, `uv build --wheel`
  (`cantus_agent-0.7.0-py3-none-any.whl`, sha256
  `d95e5ca909364358bc249e6e9d1ca7ea024562e3434070ccc06de587349a227b`), installed with `[serve,tui]`
  into a fresh virtual environment. Every run printed `cantus.__file__` (the environment's
  `site-packages`), version 0.7.0, Python 3.13.11, macOS arm64; the working directory and
  `PYTHONPATH` were the run directory, outside the checkout. Driven by the scripts in
  `.proj.specs/0002-serve-hardening/reports/T-0037/stage8/` (`s8_local.sh`, `s8_tunnel.sh`), which
  check the port is free, list stray processes before and after, confirm the process bound the port
  and stop everything by pid. Logs there are redacted (LAN address, tunnel host, client addresses,
  local paths); the bearer token was a throwaway and is not recorded.

  | Row | Surface, how driven | Result | Verdict |
  |---|---|---|---|
  | AC-15, TR-72 | real `cantus serve --host 0.0.0.0` (auth `none`), shell | exit status 1; stderr `cantus serve: error: host '0.0.0.0' is not a loopback address and auth_mode is none …`; no uvicorn start line; port not listening (`local.log` §1) | verified |
  | AC-15, TR-72 | real `cantus serve --host 127.0.0.1 --allow-unauthenticated-remote`, `curl` | bound the port; stderr has `cantus serve: WARNING: allow_unauthenticated_remote is set …` once, beside the introspection and dashboard warnings; local `POST /tools/add` 200; the same with `X-Forwarded-For` 200 (`local.log` §2) | verified |
  | AC-15, TR-73 | a script with default `Settings` and `uvicorn.run(app, host="0.0.0.0")`, `curl` from this machine | to this machine's LAN address: 403 `{"detail":"Remote access requires authentication"}` and the server record `refused remote: POST "/tools/add" address="<lan-ip>:18765" forwarding="none"`; to `127.0.0.1`: 200 `{"result":3}` (`local.log` §3). The server ran only for this check | verified for a request to the LAN address; **a request from a second LAN machine was not run (user decision 2026-12-10): that part is unverified** |
  | WebSocket (reading H8) | the same process; the `websockets` client library and a `curl` upgrade request | without a forwarding header: connected, `hello`; with `X-Forwarded-For`: handshake refused, HTTP 403 with the JSON body, and the record `refused remote: WEBSOCKET "/ws" … forwarding="x-forwarded-for"` (`local.log` §4). uvicorn's websockets implementation; wsproto not run | verified |
  | AC-17, TR-75 | real `cantus serve` with LINE mounted behind a real cloudflared quick tunnel (cloudflared 2026.6.0), `curl` through the tunnel | auth `none`: `POST /tools/add` 403 with the JSON detail, server record `forwarding="cf-connecting-ip,x-forwarded-for,x-forwarded-proto"` (so the 403 is the guard's, not Cloudflare's); bad-signature `POST /channels/line` 401 `Authentication required`; a direct loopback control 200 (`tunnel.log` §A, `tunnel-access.log`) | verified |
  | AC-17, TR-75 | auth `bearer`; the real `cantus tui --url <tunnel> --auth-mode bearer` in a pseudo-terminal for 12 s (`s8_tui_pty.py` prints the screen text) | through the tunnel `/health` is 401 without the token and 200 with it; the TUI screen shows `up · cantus 0.7.0`, never "server unreachable"; the access log has six polls of `/health` and `/introspection`, all 200 (`tunnel.log` §B) | verified |
  | Colab (C2-2, V2-F8) | `stage8/colab_ticket_build.ipynb`, prepared | not run: the user decided on 2026-12-10 not to run it | **unverified**; per the 2026-12-05 adjudication the page's claim that Colab port-proxy requests count as remote was removed (the relay probe's `Via` measurement stands, and `Via` stays in the forwarding-header list) |

  A first run of the local rows was vacuous: `cantus` could not import the registry module (a console
  script does not put the working directory on `sys.path`), so the exit status 1 of row 1 was an
  import error. It is kept as `local.vacuous-1.log`; the run was repeated from a clean state with
  `PYTHONPATH` set to the run directory, and the table above is from that rerun. The quick-tunnel
  service answered on the first attempt this time; the new host was resolved over DNS-over-HTTPS for
  `curl`, and the TUI ran once the system resolver knew the host.
- 2026-12-23 (epic 0002 close-out): the raw files cited above as `mutations.log`, `local.log`, `tunnel.log`, `tunnel-access.log` and
  `local.vacuous-1.log` were excluded by `.gitignore` (`*.log`) and never committed with this ticket. They were added, byte for byte, under
  the same names with the extension `.txt` (#106). `local.vacuous-1.txt` is not evidence: it is the vacuous first run described above.
