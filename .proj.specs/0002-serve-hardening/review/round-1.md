# Adversarial review, round 1: epic 0002 (serve hardening)

## Snapshot

- Checkout: cantus, branch `specs/0002-serve-hardening`, HEAD `711140f6199e2586692deba155cb43437888bb0c`,
  working tree clean at dispatch and again after all four results (verified by the parent with
  `git rev-parse HEAD` and `git status --porcelain`).
- Frozen prompt `review/prompt.md` SHA-256 `f94df9e30d37c6095f182f983fcf08c3e7c3c6d293bb851044e1f5452a79c6ac`.
- Inputs under review (SHA-256, unchanged after the results):
  - `spec.en.md` `3aea5928f30eab9eb70cde9db4354add34ff932e17c1a95ae2151d357f745e93`
  - `traceability.md` `31d39cddecd82da97751b1c085cafa16bd71ccc00f0d4b1235202f394c552a31`
  - `requirement.md` `9ae3f131a3ac56640c14d9123bffcaedc125c1b0ad3aa9828b491f29887ca7be`
- Launch controls: four new `harness-reviewer` invocations through Claude Code's Agent tool (not
  `fork`, no resumed agent), one axis each, dispatched in one batch in the background. Role tools:
  Read, Glob, Grep (no shell, no edit). The dispatch message carried only the axis, round, commit,
  prompt path and prompt hash. The host injects project instructions into each reviewer; reviewer 3
  disclosed that the user's global CLAUDE.md and auto-memory were also loaded and stated it did not
  use them as evidence. No reviewer could verify HEAD or hashes itself; the parent did.

## Axis 1: Completeness

- Status: **complete**. All 26 packet files read; extra files: `docs/agents/runtime.md`,
  `cantus/adapters/mcp.py`, `cantus/model/loader.py`, `cantus/protocols/memory.py`,
  `cantus/model/factory.py`, `cantus/__init__.py`, `docs/site/quickstart-desktop.md`,
  `tests/cli/test_settings_precedence.py`, and greps over `cantus/`, `docs/site/` and `tests/`.
- Findings: 0 × P0, 7 × P1, 17 × P2.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| C-F1 | P1 | high | traceability §1, TR-36, TR-01–07 | A loopback bind other than 127.0.0.1 (e.g. 127.0.0.2) is accepted by TR-36, but its own `Host` is not an allowed host; requirement.md:21-22 reads as including the bind host. Row missing. |
| C-F2 | P1 | high | spec Startup refusal, §2.2, TR-34–38 | `serve()` sees only `Settings`; code passing a different host/port to `uvicorn.run` (as serve.md teaches) bypasses the refusal or 400s every request; `port=0` too. No rows. |
| C-F3 | P1 | high | TR-50, AC-10, Testing | Hints raised as `RuntimeError` with quoted `'cantus[...]'` (loader.py:131, memory.py:116/147, mcp.py:53-54/116, one split across literals) escape AC-10's `ImportError` scope and the `pip install cantus[` scan. |
| C-F4 | P2 | high | TR-50 | Docstrings/comments (`__init__.py:113/126`, factory.py:70, mcp.py:4, mcp_server.py, providers) and CLI text (`cli.py:121/267/324`) not classified; serve.md:11 quotes the old message and no row covers it. |
| C-F5 | P1 | high | TR-51/52, AC-11 | Pages beyond serve.md become wrong: channel pages (line/telegram/discord + zh-tw) and quickstart-desktop say `/docs` stays public through a tunnel; serve.md `curl -d` examples lack Content-Type; TR-52's page scope unclear. |
| C-F6 | P1 | high | Guarded route × tunnel | `cantus tui --url <tunnel>` (tui.md:26, quickstart-desktop.md:128) and Prometheus polling `/health` from a container will get 400; no row says whether intended. |
| C-F7 | P1 | medium | TR-45, AC-08 | The documented off switch `CANTUS_SERVE_DOCS_URL=` yields `""`, not `None`; re-registering routes with `is not None` would register `""` and fail at build. |
| C-F8 | P2 | medium | TR-45 | Partial switch-off (`openapi_url=None`, `docs_url` set) and FastAPI's fourth route `/docs/oauth2-redirect` undefined under auth. |
| C-F9 | P1 | high | TR-46, TR-48/49 | Sessions pane has no argument-key field (`widgets.py:143-160`); keys appear only in Inspector summaries. Sessions `source/status/started_at`, Inspector header, step fields and Tools `args` column have no rows. |
| C-F10 | P2 | medium | TR-46–49 | Non-string server data (string `depth` into `max`, `event_count`) can raise or carry markup. |
| C-F11 | P2 | medium | Guarded route definition | Unregistered paths with a foreign Host (400 or 404?), `/channels/discord/interactions`, prefix edge cases (`/channels`, case, `root_path`), a `docs_url` under `/channels/`. |
| C-F12 | P2 | medium | TR-04 | Route kinds missing: GET `/skills`, `/introspection/skills`, roll-up, `/introspection/workflows/{run_id}`, permissions, queues, dataflow, tools. |
| C-F13 | P2 | medium | alias × refusal | Refusals before routing carry no `Deprecation` headers or alias log; no row decides. |
| C-F14 | P2 | medium | refusal × SessionTracker | A 415 inside the endpoint after `tracker.start` would leave a session stuck at `running`. |
| C-F15 | P2 | medium | TR-31–33 | Bad env input (non-JSON list → traceback outside `cli.py`'s try), empty values, entries without port, `*`, spaces, case of `allowed_hosts`, origins with trailing `/` or path, boolean variants. |
| C-F16 | P2 | medium | TR-10–17 | Own-origin case, empty `Origin`, `http://localhost` without port, `https://` scheme, default port 80, duplicate headers. |
| C-F17 | P2 | low | TR-35/36 | Bind values `LOCALHOST`, `""`, `[::1]`, `127.1`, `::ffff:127.0.0.1` (Python-version dependent, unverified). |
| C-F18 | P2 | medium | TR-37/38/40 | Opt-out with loopback, opt-out with auth on, env-only opt-out, env `CANTUS_SERVE_HOST=0.0.0.0` through the CLI, flag cannot override env true. |
| C-F19 | P2 | medium | TR-42–44 | api-key without key, wrong token, documentation routes when `dashboard_requires_auth`/`introspection_requires_auth` are false. |
| C-F20 | P2 | medium | introspection `gated_routes` | Re-registered documentation routes join `/introspection/permissions`' `gated_routes`; `include_in_schema` undefined. |
| C-F21 | P2 | medium | TR-24–30 | `+json` types, `text/json`, empty Content-Type, unknown Tool with `text/plain` (415 or 404), non-JSON body with JSON type (500 today, chain C4), loopback + auth + `text/plain`. |
| C-F22 | P2 | low | guard × lifespan/websocket | No row asserts lifespan still runs and realtime channels still connect with the guard in place. |
| C-F23 | P2 | medium | TR-54–57 | No stage-8 row exercises the `Host` check on a real process without Cloudflare (e.g. curl with a foreign Host); Telegram/Discord through a tunnel absent. |
| C-F24 | P2 | low | TR-53 | Records omit the install-hint message change, the TUI rendering change and the new 400s on dashboard/introspection for non-loopback names. |

## Axis 2: Verifiability

- Status: **complete**. All 26 packet files read (telegram.py, discord.py and cli.py partly by
  targeted reads); extra files: `docs/agents/runtime.md`, the probe's `attacker.html`,
  `probe_tools.py`, `marker.txt`, parts of `mcp.py`, `memory.py`, `loader.py`, `__init__.py`, and
  greps over `cantus/` and `docs/` (including two migration guides and the zh-tw serve page).
- Findings: 0 × P0 (no unjudgeable wording found), 8 × P1, 13 × P2.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| V-F1 | P1 | high | AC-06/07/14, TR-37/38/40/55 | The opt-out `UserWarning` text is not fixed and overlaps the existing introspection warning ("…without authentication…", app.py:198-206) and the CLI dashboard warning; tests can pass without the new warning. |
| V-F2 | P1 | high | AC-10, TR-50 | Same as C-F3, plus docstrings in scope or not. |
| V-F3 | P1 | high | TR-46 | Same as C-F9; also whether the quotes around `"]x[/]"` are part of the key. |
| V-F4 | P1 | high | TR-54, AC-13 | The committed `marker.txt` already holds `add(1, 2) ran`; ADR-0018 requires running outside the checkout; "stays empty" has no fixed starting state. |
| V-F5 | P1 | medium | AC-13 | Cannot tell whether the fix or the browser's local-network-access blocked the request; no baseline run on v0.7.0 and no server-log evidence (`403` lines) required. |
| V-F6 | P1 | medium | AC-16, TR-57 | The expected 400 depends on what Host cloudflared forwards (A5 unprobed); the tunnel command is not fixed; "reaches the signature check" has no observable (e.g. 401 body). |
| V-F7 | P1 / P2 | medium | AC-02/TR-13 (P1); TR-08, TR-30, §2.3 row 3 (P2) | "as today" / "unchanged" name no value or baseline commit (preflight is 405 today). |
| V-F8 | P1 | medium | AC-11, TR-51 | Only requires describing new behaviour, not removing serve.md text that becomes false (:177-187, :109, :175, :11). |
| V-F9 | P2 | medium | TR-52 | Which files "every documented example" covers; whether "sends" means visible header or actual request (httpx `json=`). |
| V-F10 | P2 | medium-high | AC-08 | `/docs/oauth2-redirect` behaviour undefined. |
| V-F11 | P2 | medium | Refusal definition, AC-04 | SessionTracker side effect of an in-endpoint 415. |
| V-F12 | P2 | medium | Guarded route, AC-01/04 | Unregistered paths and unknown Tools under refusal; `/channels/` prefix vs matched route. |
| V-F13 | P2 | medium | AC-01 vs traceability | "bound port" vs `Settings.port` wording. |
| V-F14 | P2 | medium | AC-02, TR-16 | Origin edge values: empty, trailing `/`, explicit default port, duplicates, own-origin case. |
| V-F15 | P2 | low | TR-06 | A missing `Host` is only testable at the ASGI level; real HTTP/1.1 servers answer a non-JSON 400 first. |
| V-F16 | P2 | medium | AC-09, TR-49 | "Every pane" not enumerated field by field. |
| V-F17 | P2 | medium | AC-09/15 | "keeps running" has no poll or render count. |
| V-F18 | P2 | low | AC-05, TR-32 | Non-JSON env value behaviour unfixed. |
| V-F19 | P2 | low | traceability §1 | `::ffff:127.0.0.1` loopback result may differ across Python versions (unverified). |
| V-F20 | P2 | low | AC-12 | Migration-guide file name unknown until the version is set. |
| V-F21 | P2 | low | TR-09, TR-19 | Route and body not stated. |

## Axis 3: Contract conflict

- Status: **complete**. All 26 packet files read; extra files: `docs/agents/runtime.md`,
  `workflow.md`, `language.md`, ADR-0015, `cantus/serve/channel.py`, parts of `mcp.py`,
  `__init__.py`, `tests/docs/pages.py`, `tests/docs/test_in_scope_pages.py`, epic 0001's
  retrospective and spec, `docs/site/quickstart-desktop.md`, `docs/site/tui.md`, channel pages and a
  migration guide (greps).
- Findings: 0 × P0, 7 × P1, 10 × P2.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| K-F1 | P1 | high | AC-11, TR-51 | `protocols/serve.md` is not in `IN_SCOPE_PAGES` (`tests/docs/pages.py:28-43`), so "page runner and parity pass" is vacuous — a claimed guardrail (CONTEXT.md). Adding it needs skip markers (undefined `my_tool`, `uvicorn.run`) and a ratchet change. |
| K-F2 | P1 | high | AC-11/12 | Published pages contradicted: tui.md:26/68 teaches TUI through a tunnel (400 after this epic); quickstart-desktop.md:110/124 and channel pages say `/docs` stays public; serve.md:110 "does not check this for you". Migration guide items omit this break. |
| K-F3 | P1 | high | spec AC-13–16, §1 | ADR-0018 binds epic 0001 only and is `proposed`; generalising it is retrospective decision 1, assigned to T-0031 and not yet landed. The spec relies on it without saying so. |
| K-F4 | P1 | medium | traceability §1 "Installed build" | Defined as a wheel from the epic's last commit, but ADR-0018 has ticket builds and branch builds, and each ticket runs stage 8 before landing (hard rule 1). |
| K-F5 | P1 | medium-high | spec Startup refusal, §1 | `Settings.host/port` change meaning (today only the CLI reads them); `uvicorn.run(serve(Registry()))` in MIGRATION_v0.3.6_to_v0.4.0.md:79 (port 8000) would 400 everything; the claim "code that calls serve() and uvicorn.run itself is covered" is false. Not listed as contract surface. |
| K-F6 | P1 | medium | TR-57 vs requirement.md:32-35 | requirement says the design is independent of A5; TR-57 asserts a 400 that only holds if cloudflared forwards the public Host. |
| K-F7 | P1 | medium | Guarded route vs `WebhookChannel.mount` | The `/channels/` exemption silently constrains the public `mount(app)` protocol (custom adapters elsewhere are guarded); routes added after `serve()` are guarded per the implementation decision but not per the definition. |
| K-F8 | P2 | medium | requirement vs S2 | S2 narrowed the checks to loopback; on non-loopback binds the allow-lists do nothing — a config cliff like `introspection_requires_auth`, not documented; requirement.md not marked as superseded. |
| K-F9 | P2 | medium | §1 vs TR-36 | Same as C-F1. |
| K-F10 | P2 | medium | AC-08 | `gated_routes` in `/introspection/permissions` changes; `/docs/oauth2-redirect`. |
| K-F11 | P2 | high | AC-10 vs spec 161-162 vs requirement | Hint scope and positive/negative assertion differ across the three documents; quoted hints escape the scan. |
| K-F12 | P2 | low-medium | TUI decision | `format_step`, `format_dataflow`, `format_replay`, `format_inspector_header` are exported (`widgets.__all__`) and return `str`; whether their return type changes is unsaid. |
| K-F13 | P2 | low | TR-04, TR-28 | Epic 0001 AC-27 requires alias responses to carry `Deprecation`/`Link`; refusals before routing would not. |
| K-F14 | P2 | medium | spec Further Notes | "Seam confirmation" conflicts with CONTEXT.md's **Seam**. |
| K-F15 | P2 | low-medium | AC-12 | CHANGELOG entry not required to come from `/tw-emoji-release-note` (hard rule 5). |
| K-F16 | P2 | medium | spec:7, requirement:9 | ADR-0013 defines release gates, not version numbers. |
| K-F17 | P2 | medium | AC-14, AC-16 | ADR-0018's `cantus serve` harness is "on a loopback port"; AC-14 binds `0.0.0.0` (exposes the opt-out run on the LAN) and AC-16 adds a tunnel, both unstated extensions. |

## Axis 4: Red team

- Status: **complete**. All 26 packet files read (discord.py lines 1–309); extra files:
  `docs/agents/runtime.md`, the prompt, the probe files, greps over `cantus/`, `uvicorn.run(`,
  `TestClient(`, `cloudflared` and Tool-route examples in docs.
- Findings: 0 × P0, 3 × P1, 17 × P2. Intended consequences named and not graded: the startup
  refusal, `/docs` unusable in a browser under auth (S3), tunnel requests to `/tools/*` refused, no
  CORS headers.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| R-F1 | P1 | high | spec Startup refusal, §1 | Same root as C-F2/K-F5: port mismatch 400s every request with no hint; `Settings` loopback + `uvicorn.run(host="0.0.0.0")` exposes Tools to the LAN with auth `none` and no warning, since a non-browser client can forge `Host: 127.0.0.1:8765`. |
| R-F2 | P1 | medium | AC-16, TR-57, spec:31 | A Host-rewriting proxy (nginx default) or a student adding a tunnel host to `allowed_hosts` re-exposes all Tools publicly with auth `none`; no warning; residual risk unstated. |
| R-F3 | P1 | high | AC-10, TR-50 | Same as C-F3, framed as supply-chain risk (`pip install 'cantus[memory]'` installs another project). |
| R-F4 | P2 | high / medium | US-6, TR-09/19 | With auth on but `dashboard_requires_auth`/`introspection_requires_auth` false (serve.md recommends it for Prometheus), `/tools`, `/introspection/tools`, `/events` stay public and rebinding-readable on a `0.0.0.0` bind. |
| R-F5 | P2 | medium | AC-06, TR-38 | Opt-out: a local browser page can rebind and send JSON POSTs; the warning does not say so and `UserWarning` is easily filtered. |
| R-F6 | P2 | medium | spec:27-31, AC-02 | `/docs` can be framed (no `X-Frame-Options`/`frame-ancestors`); clicks inside Swagger UI pass every check. |
| R-F7 | P2 | low | traceability §1 | Swagger UI/ReDoc load third-party JS from a CDN that runs with the own origin (pre-existing). |
| R-F8 | P2 | high | TR-36 | Same as C-F1. |
| R-F9 | P2 | medium-high | AC-05, TR-32 | A non-JSON list env makes `Settings()` raise, which also breaks channel constructors that call `Settings()` (line.py:47, telegram.py:56, discord.py:143) and prints a traceback from the CLI. |
| R-F10 | P2 | medium | `/channels/` exemption | A student's own `WebhookChannel` under `/channels/` without signature checks is unguarded: browser → channel queue → agent → Tool chain. |
| R-F11 | P2 | low-medium | AC-09 | Only markup is handled; terminal control sequences (ESC/OSC) from a server may reach the terminal (not verified whether Textual filters them). |
| R-F12 | P2 | high / medium | AC-09 | Structural data still crashes the TUI: duplicate session ids (`DuplicateKey`), non-dict items, non-dict `properties`. |
| R-F13 | P2 | medium | AC-03 | The TUI shows 400/403 as "server unreachable", and the server logs nothing about the refused value, pushing students toward the opt-out. |
| R-F14 | P2 | medium | AC-06 | The refusal may push students to weak tokens; the message need not suggest generating a strong one. |
| R-F15 | P2 | medium | Testing, AC-12 | Students' and ludus's in-process tests (`TestClient` Host `testserver`) and `curl -d` break; the migration guide items omit both. |
| R-F16 | P2 | medium | TR-14/16 | `"null"` in `allowed_origins` would admit every sandboxed iframe; not forbidden. |
| R-F17 | P2 | high | AC-10 | New hints unquoted (`pip install cantus-agent[...]`) fail in zsh, macOS's default shell. |
| R-F18 | P2 | high | TR-54 | Same as V-F4; running the probe in place also writes into the checkout. |
| R-F19 | P2 | low | spec:136-139 | WebSocket routes added by students may escape an HTTP-only guard (CSWSH). |
| R-F20 | P2 | low | Charter item 1 | Colab and Codespaces port proxies send public Host/Origin; no guidance. |

## Round 1 result

All four axes completed validly on the same snapshot; **zero P0** findings were requested. Under
`docs/agents/review.md` ("Round 1, all axes complete, zero P0 → Pass; carry P1/P2"), stage 3 passes
on round 1. Totals: 25 × P1 requested (several duplicates across axes), 57 × P2.

Cross-axis clusters (the parent's grouping; every finding above stays listed):

| Cluster | Findings | Nature |
|---|---|---|
| A. `serve()` sees `Settings`, not the real bind | C-F2, K-F5, R-F1, V-F13 | design: false coverage claim, LAN exposure and total 400s |
| B. bind host other than 127.0.0.1 | C-F1, K-F9, R-F8, C-F17, V-F19 | definition gap |
| C. install-hint scope | C-F3, C-F4, V-F2, K-F11, R-F3, R-F17, C-F24 | scope and test method |
| D. pages and records the change makes false | C-F5, K-F1, K-F2, V-F8, V-F9, R-F15, C-F24 | documentation coverage, vacuous page-runner claim |
| E. tunnels, proxies and other legitimate clients | C-F6, K-F6, V-F6, R-F2, R-F13, R-F20, C-F23 | intended vs accidental breakage, AC-16 observability |
| F. ADR-0018 basis and build definition | K-F3, K-F4, K-F17 | contract: ADR not yet general |
| G. TUI field coverage and robustness | C-F9, V-F3, C-F10, R-F11, R-F12, V-F16, V-F17, K-F12 | row precision |
| H. opt-out warning and its strength | V-F1, R-F5, R-F14, C-F18 | verifiability |
| I. documentation routes details | C-F7, C-F8, V-F10, K-F10, C-F19, C-F20, R-F4, R-F6, R-F7 | edge cases |
| J. stage-8 probe and baselines | V-F4, V-F5, V-F7, R-F18 | verifiability |
| K. remaining edge cases | C-F11–C-F16, C-F21, C-F22, V-F11, V-F12, V-F14, V-F15, V-F18, V-F20, V-F21, K-F7, K-F8, K-F13–K-F16, R-F9, R-F10, R-F16, R-F19 | P1/P2 |

The user's adjudication is recorded below once given.

## Adjudication

Decided by the user on 2026-12-05: although round 1 passes with zero P0, revise the spec for the P1
clusters and run round 2 with the same frozen prompt (`docs/agents/review.md`: revised review
contents require the next round). The user approved the redesign for cluster A: classify every
guarded request as local or remote from the connection address (`scope["server"]`, verified on
uvicorn 0.47.0 to be the accepted socket's local address) and the forwarding headers. Dispositions,
applied in `spec.en.md` and `traceability.md` at the round-2 packet commit:

| Cluster / finding | Disposition |
|---|---|
| A (C-F2, K-F5, R-F1, V-F13) | Fixed by the redesign: per-request remote gate (AC-01, TR-01–08), `Host` check ignores the port (TR-09), own origins use the connection's port (TR-17/18); false coverage claim removed. |
| B (C-F1, K-F9, R-F8, C-F17, V-F19) | Fixed: any loopback IP literal is an allowed host name; loopback address defined explicitly, including IPv4-mapped and bracketed forms (§1, TR-03, TR-09, TR-45). |
| C (C-F3, C-F4, V-F2, K-F11, R-F3, R-F17, C-F24 hint part) | Fixed: every hint in any exception type, CLI text and docstrings, quoted `'cantus-agent[...]'`, positive per-site test plus scan (AC-11, TR-65). |
| D (C-F5, K-F1, K-F2, V-F8, V-F9, R-F15, C-F24 rest) | Fixed: listed pages must lose the false statements (TR-66); serve page joins the page runner with `vv:skip` markers (TR-68); migration guide names the test-client and `curl` upgrade steps (TR-69). |
| E (C-F6, K-F6, V-F6, R-F2, R-F13, R-F20, C-F23) | Fixed by the redesign: tunnels and proxies are remote (TR-02), so AC-17 no longer depends on the forwarded `Host`; TUI through a tunnel works with auth (TR-75); refusals are logged and shown in the TUI (TR-31, TR-64); proxies and Colab/Codespaces documented (TR-67); real-process `Host` check without Cloudflare added (TR-71). |
| F (K-F3, K-F4, K-F17) | Fixed: the spec states its dependency on T-0031 generalising ADR-0018 before stage 5; ticket builds per ticket; the `0.0.0.0` LAN check and the tunnel are stated as explicit harness extensions. |
| G (C-F9, V-F3, C-F10, R-F11, R-F12, V-F16, V-F17, K-F12) | Fixed: rows per pane and field (TR-58–61), control characters (TR-62), malformed structure (TR-63), three polls (TR-74), `format_*` helpers keep `str`. |
| H (V-F1, R-F5, C-F18) | Fixed: fixed warning substring, emitted whenever the opt-out is set with auth `none`, stating DNS rebinding exposure (§2.2, TR-47/48/50). R-F14 (weak tokens): recorded, out of scope. |
| I (C-F7, C-F8, V-F10, K-F10, C-F19, C-F20, R-F4) | Fixed: `""` and `None` switch off; oauth2-redirect; other auth flags do not open the documentation routes; schema exclusion and `gated_routes` stated (§2.4, TR-52–57). R-F4's rebinding path is closed for local requests by the `Host` check; remote requests follow the existing flags (TR-08). R-F6, R-F7: recorded, out of scope (pre-existing). |
| J (V-F4, V-F5, V-F7, R-F18) | Fixed: probe runs in an empty directory outside the checkout with a v0.7.0 baseline and server-log evidence (TR-70); preflight status fixed at 405 (TR-21). |
| K edge cases | Fixed in rows: C-F11/V-F12 (path-based guard, unregistered paths, routes added later, Discord path: TR-11, TR-14, TR-15), C-F12 (route kinds: TR-11), C-F13/K-F13 (no deprecation headers on refusals, explicit exception to epic 0001 AC-27: TR-32), C-F14/V-F11 (no session recorded: TR-31), C-F15/V-F18/R-F9 (validation and malformed env: TR-41–43), C-F16/V-F14/R-F16 (origin edges and `null` rejected: TR-19, TR-22, TR-42), C-F21 (media types and unknown Tool: TR-34, TR-36; non-JSON body out of scope), C-F22/R-F19 (lifespan passes through, WebSocket guarded: §1, TR-26), V-F15 (ASGI-level tests), V-F20 (migration guide named by the release), V-F21 (row defaults stated in §3), K-F7 (path-based exemption stated: TR-15), K-F8 (requirement marked superseded), K-F14 ("Interface confirmation"), K-F15 (`/tw-emoji-release-note`: AC-13), K-F16 (version wording). R-F10 (a student's own unsigned `/channels/` route): recorded; the serve page tells channel authors that `/channels/` paths are exempt and must verify requests themselves (TR-67). |

Self-check before round 2 (`docs/agents/review.md`, "Two rounds, then split"): every new rule was
checked against the others for mutual exclusion — the guard runs before authentication, so a local
request with a bad media type and no token answers 415, not 401 (TR-29), and a remote request with
auth `none` answers 403 before the media-type check (TR-30); the opt-out both suppresses the startup
refusal and opens the remote gate, and its warning covers both (TR-47); channel paths are exempt
from every guard check including the remote gate (TR-14, TR-25, TR-38). A script confirmed that all
75 rows reach exactly the AC that cites them and that the coverage table matches.
