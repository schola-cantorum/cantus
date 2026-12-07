# Epic 0002 — serve hardening: converged requirement (stage 1)

Converged in the same `/grill-with-docs` session as epic `0003-async-core` (2026-12-05); the user
confirmed shared understanding on 2026-12-05. The epic map and the reasons for delivering this epic
first are in `.proj.specs/0003-async-core/requirement.md`, "Epic map". This file is the input to
`/to-spec`.

> **Superseded in part (2026-12-05).** The `Host`/`Origin` scope below (per bind, "when bound to
> loopback", `allowed_hosts` with ports) was replaced by the per-request local/remote classification
> after review round 1. `spec.en.md` ("Further Notes") and `traceability.md` govern; this file keeps
> the stage-1 record.

Why first: C2 is a P1 that crosses a trust boundary and does not depend on the async core; it ships
in its own release ahead of v0.8.0 (version decided at release time, ADR-0013).

## Scope

### C2 — cross-site requests to the loopback server

Evidence: `reports/c2-browser-probe/` (reproduced in a real browser on 2026-12-05).

- **Routes covered**: routes that run something or disclose the server's tools or state:
  `/tools/*` (and its `/skills/*` alias), `/introspection/*`, and the documentation routes `/docs`,
  `/openapi.json`, `/redoc`. Channel webhook routes are **not** covered: tunnels forward a public
  `Host`, and those routes verify platform signatures.
- **Host check**: on covered routes, the `Host` header must be one of the allowed hosts: the bind
  host's loopback names (`localhost`, `127.0.0.1`, `[::1]`, with the port) when bound to loopback,
  plus a new setting `allowed_hosts`. The allowed set comes only from settings, never from the
  request.
- **Origin check**: on covered routes, a request carrying `Origin` is refused unless the origin is
  the server's own origin derived from settings (bind host and port) or listed in a new setting
  `allowed_origins` (default empty). The own origin is never derived from the request's `Host`.
- **JSON required**: every covered `POST` requires `Content-Type: application/json`.
- The status codes and response bodies for each refusal are the spec's.
- New settings `allowed_hosts` and `allowed_origins` are contract surface: CHANGELOG and migration
  note.
- The A5 probe (what `Host` a cloudflared quick tunnel forwards) was not completed: Cloudflare's
  quick-tunnel service answered `Tunnelstore request failed` on 2026-12-05. The route scope above
  makes the design independent of it; the spec records the probe as not run and retries it at
  stage 8 for the webhook path.

### OQ-017 — non-loopback bind with auth `none`

`cantus serve` refuses to start when the bind host is not loopback and the auth mode is `none`,
unless an explicit opt-out is given (a CLI flag, name the spec's, for example
`--allow-unauthenticated-remote`, with a matching setting). The refusal message names the flag and
the auth options. New CLI flag and setting: contract surface.

### OQ-018 — documentation routes under auth

When auth is on, `/docs`, `/openapi.json` and `/redoc` sit behind the same auth dependency as
`/tools`. The documented opt-out (switching the routes off) stays.

### OQ-020 — TUI markup injection

Every place in `cantus/tui/` that renders a string from the server or its clients passes a rich
`Text` / Textual `Content` object instead of a markup-parsed `str`. Tests cover every pane with the
keys `"]x[/]"` and `"][@click=app.quit]x"` from the OQ, and tool names and descriptions from a
malicious server (SEC-T0013-1).

### OQ-012 (install hints)

Every `ImportError` hint names `pip install cantus-agent[...]`; a test asserts every hint names
`cantus-agent` (OQ-012 lists the sites and the 21 test assertions).

### Trust boundaries (retrospective observation 16)

The spec lists them: a browser page of any origin reaching the loopback server; the network
reaching a non-loopback bind; clients and servers whose strings reach the TUI; tunnels in front of
webhook routes.

## Verification surfaces (stage 8, ADR-0018)

The installed build as a real `cantus serve` process; the browser leg of C2 repeated against the
fix in a real browser; the TUI as a real terminal process against a server holding the malicious
keys.

## Out of scope

HTTP dispatch running validation and hooks (OQ-019, epic `0004-async-surfaces`); the worker that
runs a student's agent beside the server (OQ-011).

## 給使用者（zh-TW）

0002-serve-hardening 的 stage 1 需求（2026-12-05），給 `/to-spec` 當輸入，正文以英文為準。這個 epic 最先做、單獨發版：C2 在會執行動作或洩漏資訊的路由上檢查 Host 和 Origin（允許清單只從設定推導，webhook 路由不檢查），POST 一律要求 JSON；綁非 loopback 又沒開 auth 時拒絕啟動，除非明確加 opt-out 旗標；開了 auth 時三個文件路由也要 auth；TUI 改傳 `Text`／`Content` 物件；install hints 改成 `cantus-agent`。C2 已在真的瀏覽器重現（`reports/c2-browser-probe/`）；cloudflared 的 Host 探測因 Cloudflare 服務故障沒做成，留到 stage 8 再試。
