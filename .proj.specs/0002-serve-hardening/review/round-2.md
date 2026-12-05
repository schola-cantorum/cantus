# Adversarial review, round 2: epic 0002 (serve hardening)

## Snapshot

- Checkout: cantus, branch `specs/0002-serve-hardening`, HEAD `d2437b27b1436d3c77b46d1912a3d507f7d1a0b6`,
  working tree clean at dispatch and again after all four results (verified by the parent).
- Frozen prompt `review/prompt.md` SHA-256 `f94df9e30d37c6095f182f983fcf08c3e7c3c6d293bb851044e1f5452a79c6ac`
  (identical to round 1; the prompt bytes did not change).
- Inputs under review (SHA-256, unchanged after the results):
  - `spec.en.md` `7bcccef65bbc93a7b67d4368b8d49cfd8089b383cb983e9255020fd66fca745f`
  - `traceability.md` `f0cb423ae4823c7db7c8feb00e49d70bed53f7fcccaefe4008b73af7c96c4307`
  - `requirement.md` `ccf0e1dbe02c0675cf90ffae69814d1b8ecea0e34a7c390e57511e7b0872826f`
- Launch controls: four new `harness-reviewer` invocations (Agent tool, not `fork`, none resumed),
  one axis each, one background batch. Role tools: Read, Glob, Grep. The dispatch carried only the
  axis, round, commit, prompt path and prompt hash. No reviewer could compute hashes; two read
  `.git/HEAD` and confirmed the commit.

### Procedure disclosures

1. **Stale AC numbers in the frozen prompt.** The prompt's depth baseline says "Stage-8 criteria
   (AC-13 to AC-16)". The round-2 spec added AC-01, so the stage-8 criteria are AC-14 to AC-17 and
   AC-13 is now the CHANGELOG criterion. The prompt bytes were not changed (changing them would
   break the freeze). The Verifiability reviewer flagged it (V2-F22) and stated it judged every AC as
   written without requiring any to run in CI, so no grade changed. Reported to the user under
   `docs/agents/review.md` ("disclose it rather than reporting a pass under the original procedure").
2. **Prior-round exposure.** The Completeness reviewer disclosed that a repository-wide grep returned
   lines of `review/round-1.md` and that it read that file's first five lines by mistake; it states
   it used neither as evidence. Two other reviewers state they deliberately did not read it.

## Axis 1: Completeness

- Status: **complete** (26 packet files; extras: runtime.md, pyproject extras, factory.py, adapters,
  mcp.py, tests/docs/pages.py, runner.py, test_skip_ratchet.py, test_install_pin.py, README.md, greps).
- Findings: 0 × P0, 8 × P1, 15 × P2.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| C2-1 | P1 | high/med | §1, TR-01–08, TR-67 | A relay on loopback that adds none of the four forwarding headers and rewrites `Host` to loopback (nginx `proxy_pass` default) is classified local; with auth `none` internet clients run Tools. No row; docs would claim proxies are remote. |
| C2-2 | P1 | medium | TR-67 | Colab/Codespaces port proxies claimed remote with no row or AC; adding the proxy host to `allowed_hosts` makes them local and open. |
| C2-3 | P1 | med-high | TR-69, §1 | In-process clients put the base-URL host in `scope["server"]`; `testserver` or an `allowed_hosts` name is remote → 403, so TR-69's upgrade step ("use an allowed host") fails; only loopback works. |
| C2-4 | P1 | high | TR-14/25/38, TR-75 | `/channels/` exemption under remote classification, a valid signature path, and Telegram have no in-process rows. |
| C2-5 | P1 | high | TR-64, AC-10 | Only 400/403 covered though the decision says 4xx; 401 (most common), 404, 415, non-JSON bodies, partial failures, and `detail` as an injection vector have no rows. |
| C2-6 | P1 | high | TR-63 | Other crash paths: non-object snapshot/health/workflow, non-empty string `permissions`, non-list collections, unhashable dataflow ids, string `gated_routes`, mixed `depth` types. |
| C2-7 | P2 | high | TR-58–61 | Missing fields: dataflow node `kind`, `id` fallback, edge `target`, Inspector header `source`/`status`, `detail`. |
| C2-8 | P2 | medium | TR-62 | Only OSC 52 tested; no C1 (`\x9b`), `\r`, `\t`, DEL, bidi override. |
| C2-9 | P1 | high | §2.3, TR-31 | Log escaping and truncation have no triggering inputs; forwarding-header refusals, missing/duplicate `Host` values and WebSocket refusals unlogged in rows. |
| C2-10 | P2 | high | TR-26 | WebSocket only with foreign `Origin`; no foreign `Host`, remote, `/channels/`, authenticated remote rows. |
| C2-11 | P2 | high | TR-05–07, TR-32, TR-37 | Opt-out keeps local `Host`/`Origin` checks (no row), remote×opt-out×`text/plain`, remote×`api-key`, remote×`introspection_requires_auth=False`, refused `GET /skills` and `/introspection/skills`. |
| C2-12 | P2 | medium | TR-09–13 | `Host` edges: `0.0.0.0`, non-loopback IP literal, `foo.localhost`, `localhost.`, empty, unbracketed IPv6, bad port, `127.1`. |
| C2-13 | P2 | medium | TR-17–24 | Other loopback origins, local port forwarding with a different port (Origin mismatch), uvicorn TLS (`https://localhost`) refused. |
| C2-14 | P2 | medium | §2.1, TR-40–43 | Origin entries with userinfo, fragment, bad port, empty host; bracketed IPv6 in `allowed_hosts`; boolean variants; valid-JSON-invalid-entry via CLI; `Settings()` called during registry import escapes the CLI's ImportError handler. |
| C2-15 | P2 | med-high | TR-44–50 | `host=""` (uvicorn binds all), `::ffff:127.0.0.1`, long-form IPv6, CLI `--host 0.0.0.0 --allow-unauthenticated-remote`. |
| C2-16 | P2 | low-med | §1 | App mounted under a prefix (`root_path`): path matching undefined. |
| C2-17 | P2 | medium | spec 169-173 | No rows for lifespan passthrough, student middleware order, settings changed after build. |
| C2-18 | P2 | medium | §2.4 | FastAPI's redirect is `swagger_ui_oauth2_redirect_url` (fixed `/docs/oauth2-redirect`), not `<docs_url>/oauth2-redirect`; custom URLs, HEAD method, `docs_url` under `/channels/` have no rows. |
| C2-19 | P2 | high | TR-65 | The "explicit list of sites" is not in traceability; non-hint mentions (`factory.py`, `omlx.py`, `nvidia.py`, `_ed25519.py`, `cli.py:321`) would trip the scan with no exemption rule. |
| C2-20 | P2 | medium | TR-66 | Missing stale statements: serve.md:110 (auth behind proxies), :175 (future tunnel helper), :109/:299 rationale; tui.md lacks the new Health message. |
| C2-21 | P2 | high | TR-68 | Page-runner rules: a non-all-skip page needs exactly one expected-output block; skip ratchet baseline must be raised deliberately (ADR-0003). |
| C2-22 | P1 | high | TR-69, AC-13 | Upgrade steps fixed at two; missing: startup refusal, remote gate for LAN/tunnel/proxy, `/docs` under auth, `allowed_origins` for other front-ends, WebSocket 1008, new WARNING log. |
| C2-23 | P2 | low-med | client.py:101 | TUI splices a server-supplied run id into the request URL (`../`, `?`, `#`). |

## Axis 2: Verifiability

- Status: **complete** (26 packet files; extras: the probe files, tests/docs/pages.py, runner.py,
  test_install_pin.py, pyproject greps; deliberately did not read round-1.md).
- Findings: 0 × P0, 9 × P1, 13 × P2. No listed vague wording found.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| V2-F1 | P1 | high | AC-04, §2.3, TR-31 | Log record content not fixed: check name strings, escape format, which characters, values for missing/duplicate headers, raw vs parsed media type. |
| V2-F2 | P1 | high | AC-03 vs AC-04 vs §2.3 | WebSocket refusals: AC-04 says every refusal has a JSON body; §2.3 says 1008 for all checks; AC-01/02 silent; logging undefined. |
| V2-F3 | P1 | medium | AC-10, TR-63 | "affected row or cell shows `?`" undefined for `Static` panes; duplicate ids called malformed (`?`) yet the decision says duplicates no longer collide; other malformed shapes undefined. Reviewer notes the user may consider P0 under a strict reading. |
| V2-F4 | P1 | high | AC-14, TR-70 | After the v0.7.0 baseline the marker exists in the same directory; "does not create it" needs a reset step; the committed probe folder already holds a `marker.txt`. |
| V2-F5 | P1 | high | AC-16, TR-74 | An unmodified `cantus serve` cannot hold crafted values in server-generated fields (uuid ids, timestamps, enums); whether a stub server counts is undefined. |
| V2-F6 | P1 | medium | AC-16 | "clipboard unchanged" can pass vacuously on terminals without OSC 52; no terminal or baseline fixed. |
| V2-F7 | P1 | medium | AC-12, TR-68 | "blocks that cannot run in CI" is a judgement; an all-skip page passes the runner vacuously; expected-output block and ratchet unaddressed. |
| V2-F8 | P1 | medium | AC-12, TR-67 | The docs must claim container/Colab/Codespaces proxies are remote, but no AC establishes it; a loopback proxy without headers is local and gets 400. |
| V2-F9 | P1→P2 | medium | AC-11, TR-65 | "install hint" undefined; site list left to the ticket; extra-less mentions (`adapters/__init__.py:40`), "(requires `cantus[mcp]`)" phrases, placeholders. The scan is precise, so P2 is defensible. |
| V2-F10 | P2 | medium | AC-10, TR-62 | `\xNN` case, DEL, and AC scope vs §3.9 field list. |
| V2-F11 | P2 | medium | TR-64 | Only 400/403; 401/404 and a missing or non-string `detail` undefined. |
| V2-F12 | P2 | low | TR-63 | JSON `true` and `3.0` as integers. |
| V2-F13 | P2 | medium | §2.1, §1 | Host-name validity, IPv6 entry form and matching, origin port range/userinfo/fragment/empty host, port-stripping for odd `Host` values. |
| V2-F14 | P2 | medium | AC-06 | "malformed environment value" scope (all fields or the three new ones). |
| V2-F15 | P2 | high | §2.2 | Warning content requirement (rebinding exposure) has no check; tests only the substring. |
| V2-F16 | P2 | medium | AC-15, TR-72 | "starts and warns" cannot distinguish from existing warnings. |
| V2-F17 | P2 | medium | TR-66 | Stale statements paraphrased ("stays public" vs "stay public"); serve.md:110 not listed. |
| V2-F18 | P2 | high | AC-13 | "produced with `/tw-emoji-release-note`" cannot be verified from the artefact. |
| V2-F19 | P2 | medium | AC-14–17 | Depend on T-0031 (not in this checkout) and on which ticket build has which fix. |
| V2-F20 | P2 | low | §1 | `root_path` handling. |
| V2-F21 | P2 | low | AC-05 | Duplicate `Content-Type`, whitespace. |
| V2-F22 | P2 | high | prompt.md:100 | Stale stage-8 AC numbers in the frozen prompt (see disclosure 1). |
| V2-obs | — | — | TR-69 | Off-axis: the upgrade step contradicts the classification (same as C2-3). |

## Axis 3: Contract conflict

- Status: **complete** (26 packet files; extras: runtime.md, workflow.md, epic 0001 spec,
  traceability and retrospective excerpts, channel.py, `__init__.py`, tests/docs files, FastAPI,
  Starlette and httpx sources in `.venv`; deliberately did not read round-1.md).
- Findings: 0 × P0, 2 × P1, 15 × P2.

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| K2-F1 | P1 | medium | spec 10-11, AC-14–17 | ADR-0018 is `proposed` and binds epic 0001; T-0031 exists only on another branch and has not landed; the stage-8 ACs rest on a rule not yet in force. |
| K2-F2 | P1 | high | TR-69 | Same as C2-3 (verified in Starlette `testclient.py:261,280` and httpx `asgi.py:116`). |
| K2-F3 | P2 | high | §2.4, AC-09 | Same as C2-18 (FastAPI `applications.py:445-457, 1117-1144`). |
| K2-F4 | P2 | high | spec 180-182 | "a forwarding header can only make a request stricter" is false with auth on: remote skips `Host`/`Origin`. |
| K2-F5 | P2 | medium | §2.3, TR-32 | The AC-27 exception covers only `/skills/*` headers; GET alias lists and the first-request alias log are also affected. |
| K2-F6 | P2 | low | TR-29, TR-34 | Missing credential plus non-JSON body now answers 415, not 401 (epic 0001 AC-26), undeclared. |
| K2-F7 | P2 | medium | AC-03/AC-04/§2.3 | Same as V2-F2. |
| K2-F8 | P2 | medium | spec 169-173 | "guard wraps the app" read literally breaks `serve() -> FastAPI`, `app.state.*` and `add_api_route` after return; should sit inside the FastAPI middleware stack like AliasNotice. |
| K2-F9 | P2 | medium | §1, TR-15, US-3 | Custom `WebhookChannel`s outside `/channels/` are now guarded (remote → 403/401): not in the contract list or migration items. |
| K2-F10 | P2 | medium | TR-69 | Same as C2-22. |
| K2-F11 | P2 | medium | TR-68 | Same as C2-21 (serve.md not self-contained; ratchet). |
| K2-F12 | P2 | low-med | §2.2 | Moving the refusal into `serve()` goes beyond OQ-017 and requirement.md ("`cantus serve` refuses"); not noted as superseded. |
| K2-F13 | P2 | low | TR-64 | `cantus.tui.client.FetchResult.error` semantics and exported panes' `.body` change; not listed. |
| K2-F14 | P2 | low | spec Solution | "A remote request needs authentication" vs TR-08 (anonymous remote GET with a per-route flag off). |
| K2-F15 | P2 | low | spec 172 | Guard snapshot of `Settings` vs `require_auth` reading `app.state.settings` per request. |
| K2-F16 | P2 | medium | spec 188-189 | "through its existing error path" is inaccurate: `Settings()` sits outside the try in `cli.py`. |
| K2-F17 | P2 | medium | requirement.md:3-6 | Cites `.proj.specs/0003-async-core/requirement.md`, which is not on this branch. |

## Axis 4: Red team

- Status: **complete** (26 packet files; extras: runtime.md, uvicorn `h11_impl.py`, Starlette
  `routing.py`, package versions in `.venv`).
- Findings: 0 × P0, 3 × P1, 15 × P2. Intended and not graded: remote with auth skips `Host`/`Origin`;
  opt-out opens remote; `/docs` closed to browsers under auth; `/channels/` relies on signatures.
  Checked and not a bypass: `/channels/../tools/add` answers 404 (no dot-segment normalisation).

| ID | Grade | Conf. | Location | Finding |
|---|---|---|---|---|
| R2-F1 | P1 | high/med | §1, TR-04, TR-67 | Same root as C2-1, broader: nginx (TCP and Unix socket), node http-proxy and dev proxies (`xfwd` off), `ssh -R/-L`, socat, `kubectl port-forward`, `ngrok tcp` add no forwarding header; the `400 Host not allowed` then steers students to add the tunnel host to `allowed_hosts`, opening the server with no warning. Suggests documenting "any relay → turn auth on", adding `Via`/`X-Forwarded-Host`/`X-Forwarded-Proto`, a hint in the 400 log, and verifying or dropping the Colab claim. |
| R2-F2 | P1 | medium | §1, §2.3, AC-02/05 | uvicorn sets `path = root_path + path` and Starlette `Mount` keeps the full path, so under `--root-path` or a parent mount `/api/channels/line` is guarded (channels break) and `/api/tools/add` skips the 415 check. |
| R2-F3 | P1 | high | spec 201, TR-65 | Single quotes fail in Windows `cmd.exe`; double quotes work in cmd, PowerShell, bash and zsh and match existing docs (serve.md:14, :194). |
| R2-F4 | P2 | medium | spec 180-182, TR-05/08 | Same as K2-F4, plus: on `0.0.0.0` with auth and a per-route flag off, a rebinding page reaching the LAN IP is remote and reads `/tools`, `/events`, `/introspection/sessions`. |
| R2-F5 | P2 | medium | §1 | Other users on a shared machine (JupyterHub, lab servers) are local (pre-existing; not in the trust boundaries). |
| R2-F6 | P2 | medium | TR-16 | No-`Origin` no-cors GETs pass (XS-Leak probing; consuming the one-time alias log); Fetch Metadata not used. |
| R2-F7 | P2 | medium | §2.3 | Method and path in the refusal log not escaped (`%0D%0A` decoded into `scope["path"]`); one WARNING per refusal can flood output. |
| R2-F8 | P2 | medium | AC-07 | `warnings.filterwarnings("ignore")` common in notebooks hides the opt-out warning. |
| R2-F9 | P2 | medium | §2.2 | An inherited env opt-out cannot be switched off by a CLI flag. |
| R2-F10 | P2 | low-med | §2.1, TR-22 | Multi-tenant origins (`*.github.io`, Colab) accepted in `allowed_origins` with no warning. |
| R2-F11 | P2 | medium | AC-10 | Newlines (kept), Unicode Cf (bidi, zero-width) and DEL can still spoof panes. |
| R2-F12 | P2 | medium | client.py:101 | Same as C2-23. |
| R2-F13 | P2 | medium | spec 169-173 | Public helpers `register_dashboard_routes`/`register_introspection_routes` used in a student's own app get no guard; parent-app mounting undocumented. |
| R2-F14 | P2 | medium | §1, TR-67 | Student routes and WebSockets under `/channels/` get no checks; docs omit WebSocket `Origin` (partly intended). |
| R2-F15 | P2 | medium | AC-11 | `pip` hints in uv-created venvs (no pip) may target another environment. |
| R2-F16 | P2 | med-high | TR-09 | uvicorn prints `http://0.0.0.0:8765`; clicking it gives `Host: 0.0.0.0` → 400, nudging students to widen `allowed_hosts`. |
| R2-F17 | P2 | low | spec 172 | Same as K2-F15. |
| R2-F18 | P2 | low-med | §2.2, TR-69 | Refusal messages steer toward the opt-out (Python callers get only the CLI flag name; `testserver` gets a misleading remote message). |

## Round 2 result

All four axes completed validly on the same snapshot; **zero P0** findings were requested (V2-F3's
reviewer notes a strict reading could argue P0 and leaves it to the user). Under
`docs/agents/review.md` ("Round 2, all axes complete, zero P0 → Pass"), **stage 3 passes**. Two
rounds is the ceiling: the spec is not revised again under review; P1 and P2 findings are carried
into the tickets that implement the affected behaviour, and stage 4 assigns each P1 to a ticket.
Totals: 22 × P1 requested (with duplicates across axes; V2-F9 offered as P1 or P2), 58 × P2.

Cross-axis P1 clusters for stage 4:

| Cluster | Findings |
|---|---|
| Relays without forwarding headers are local; Colab claim unverified | C2-1, C2-2, R2-F1, V2-F8 |
| Test-client upgrade step contradicts the classification | C2-3, K2-F2, V2-obs, R2-F18 |
| Mounted apps and `root_path` | R2-F2, C2-16, V2-F20 |
| Install-hint quoting and site list | R2-F3, V2-F9, C2-19, R2-F15 |
| `/channels/` rows under remote classification | C2-4, K2-F9, R2-F14 |
| TUI: 4xx display, malformed shapes, `?` definition, crafted-value harness, OSC 52 baseline | C2-5, C2-6, V2-F3, V2-F5, V2-F6, V2-F11, C2-7, C2-8, R2-F11 |
| Refusal log content and inputs; WebSocket refusal shape | C2-9, V2-F1, V2-F2, K2-F7, R2-F7, C2-10 |
| Stage-8 probe reset and ADR-0018 dependency | V2-F4, K2-F1, V2-F19 |
| Page runner and migration-guide completeness | V2-F7, C2-21, K2-F11, C2-22, K2-F10, C2-20, V2-F17 |

## Adjudication

Decided by the user on 2026-12-05:

1. **Stage 3 passes on round 2** (zero P0, all axes complete on one snapshot).
2. **Stale AC numbers in the frozen prompt** (disclosure 1, V2-F22): accepted and recorded as is.
   The prompt bytes were never changed; the reviewer judged every AC as written; no grade depended
   on the stale range. The freeze is treated as intact with this disclosure.
3. **V2-F3** stays P1: the ticket that implements the TUI changes states, per pane and per
   malformed shape, what is shown, and resolves the duplicate-id contradiction (duplicates render as
   separate rows; they are not "malformed").
4. **P1 findings are carried into tickets** at stage 4 (two rounds is the ceiling; the spec is not
   revised under review). Each P1 cluster in "Round 2 result" is assigned to a ticket whose
   acceptance criteria absorb it. Agreed directions for the heavier clusters:
   - Relays without forwarding headers: documentation states that any relay in front of the
     server requires auth on; the ticket may add `Via`, `X-Forwarded-Host` and `X-Forwarded-Proto` to
     the forwarding-header list, and the `Host not allowed` log line advises turning auth on rather
     than adding a relay's name to `allowed_hosts`; the Colab/Codespaces claim is verified at stage 8
     or removed.
   - Test-client upgrade step: the migration guide says the base URL must be `localhost` or a
     loopback IP literal.
   - Install hints use double quotes (`pip install "cantus-agent[<extra>]"`), matching existing docs
     and working in Windows `cmd.exe`.
   - Mounted apps and `root_path`: the guard matches paths with the app's `root_path` removed.
   - ADR-0018 dependency: T-0031 lands before any ticket of this epic reaches stage 5 (already stated
     in the spec).
