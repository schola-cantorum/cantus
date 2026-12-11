---
id: T-0040
title: Documentation routes require authentication when auth is on
epic: 0002-serve-hardening
status: review
blocked_by: [T-0031]
---

## Context

User story 6 and OQ-018: with bearer or API-key auth on, `/docs`, `/openapi.json` and `/redoc` still
describe every Tool to anyone. Spec AC-09 (TR-52–57). Independent of the request guard. Shared rules:
`.proj.specs/0002-serve-hardening/ticket-rules.md`.

## Deliverable

With auth on, the documentation routes and Swagger UI's OAuth2 redirect route require the same
authentication as `/tools`; switched-off routes stay off; with auth off nothing changes.

## Acceptance criteria

- AC-09 (TR-52–57), read with FastAPI's actual parameter (C2-18, K2-F3): the redirect route is the one
  named by FastAPI's `swagger_ui_oauth2_redirect_url` (default `/docs/oauth2-redirect`, registered
  only when both `openapi_url` and `docs_url` are set), not `<docs_url>/oauth2-redirect`.
- Custom `docs_url` and `openapi_url` values, `HEAD` requests, and a documentation URL under
  `/channels/` are decided and tested (C2-18).
- Docs (C2-20, V2-F17): "documentation routes stay public" (serve.md:177, :179, channel pages,
  quickstart-desktop) is rewritten on English pages and zh-tw mirrors, with the `curl` example that
  reads `/openapi.json` with a token.

## Review findings carried

C2-18, K2-F3, C2-20 (part), V2-F17 (part) (P2).

## Stage 8

Real `cantus serve --auth-mode bearer`: `curl` to each documentation route without and with the
token; `cantus serve` with auth off still serves `/docs` in a browser.

## 給使用者（zh-TW）

auth 開著時，`/docs`、`/openapi.json`、`/redoc` 和 Swagger 的 OAuth2 redirect 路由都要 auth；auth 關著時維持原樣。redirect 路由依 FastAPI 實際的參數判定。文件裡「文件路由保持公開」的說法一起改掉，並附上帶 token 用 curl 讀 `/openapi.json` 的範例。

做完之後會有三個破壞性變更（2026-12-11 由使用者決定或核准）：

- 開了 auth 之後，瀏覽器打不開 `/docs` 和 `/redoc`（瀏覽器不會送憑證），要讀 schema 得用帶 token 的 `curl`。
- `docs_url`、`openapi_url`、`redoc_url` 以 `/channels/` 開頭，或含有路徑參數（`{`）時，`serve()` 啟動就拒絕（D23）：`/channels/` 底下的路徑不經過遠端閘門與 `Host`、`Origin` 檢查。
- 開了 auth 時，安裝的 FastAPI 若用 cantus 不認得的方式註冊文件路由，`serve()` 會丟 `RuntimeError`，不會留下沒保護的路由（D20）。

## Comments

- Stage 5 entry (2026-12-11): T-0031 is `done` on `main`; the branch starts at `f3b828a`. Test plan
  and contract decisions D19–D25: `.proj.specs/0002-serve-hardening/reports/T-0040/test-plan.md`,
  approved 2026-12-11 after the challenger gate. The user decided that day: a documentation URL
  under `/channels/` is refused when `serve()` runs (D23, option B).

- Readings stated (they change how the frozen spec is read; judged at stages 6 and 8): the test
  plan's "Readings this ticket states" section (AC-09's redirect route is FastAPI's
  `swagger_ui_oauth2_redirect_url`; the routes other than the schema exist only with `openapi_url`;
  the design note's "registers equivalents" is D20; T-0038's D9 now gives a relayed request
  without a credential the route's 401; AC-01 for a documentation route under `/channels/` is kept
  by D23's refusal).

- Contract surface changed (for T-0042's CHANGELOG and migration guide):
  - With `auth_mode` `bearer` or `api-key`, `/docs`, `/openapi.json`, `/redoc` and
    `/docs/oauth2-redirect` (or the paths `docs_url`, `openapi_url`, `redoc_url` name) answer
    `401` without a valid credential, to `GET` and `HEAD` (a `GET` gets the body
    `{"detail":"Authentication required"}`),
    whatever `dashboard_requires_auth` and `introspection_requires_auth` are. Breaking: a browser
    can no longer open `/docs` or `/redoc` on a server with auth on; a script that reads
    `/openapi.json` must send the credential.
  - `/introspection/permissions`' `gated_routes` lists those routes when auth is on.
  - A relayed request without a credential to a documentation route answers 401 where it answered
    `400 Host not allowed`; with a valid credential it is served whatever its `Host`.
  - `serve()` raises `ValueError` (and `cantus serve` exits 1 with `cantus serve: error:`) when
    `docs_url`, `openapi_url` or `redoc_url` starts with `/channels/`, in every auth mode.
    The same refusal for a value that contains a path parameter (`{`), because such a route also
    answers under `/channels/` (decided at stage 6). Breaking for an app configured either way.
  - `serve()` raises `RuntimeError` with auth on when the installed FastAPI registers
    documentation routes other than the ones the settings call for.
  - Upgrade steps for T-0042's guide: read the schema with
    `curl -H "Authorization: Bearer …" …/openapi.json`; to browse `/docs`, run a local server with
    `auth_mode=none`; move a documentation URL out of `/channels/` and remove path parameters
    from it.

- Stage 5 coverage report (2026-12-11), measured on commit `1bcca8e` (the last commit that changes
  `cantus/`, `tests/` or the pages), after the stage-6 and stage-7 fixes and both delta reviews.
  Full suite: 2694 passed, 3 skipped (82 of them in this ticket's three test files: 46, 2 and 34);
  `ruff`, `mypy cantus`, the dev-path check, `verify-project.py` and the docs build pass on that
  commit; `scripts/gen_docs_api.mjs` produces no difference. `reports/T-0040/mutations.txt` holds
  each of the 33 mutations (M1 to M33) with its diff, selection, passing control, every failing id
  and the failing line of each, all run on that commit with nothing uncommitted under `cantus/`,
  `tests/` or `docs/`; the failure counts below are copied from it. Line coverage of
  `cantus/serve/app.py` from a run of `tests/serve`, `tests/legacy`, `tests/cli` and `tests/docs`:
  98% (160 statements, 1 missed: the defensive `continue` for a Tool name without an instance,
  not this ticket's).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | app: the gate (default and custom URLs, `gated_routes`) | `tests/serve/test_documentation_routes.py` (46 in all), slice 1 | red first: 200 with the page bodies on all four routes, both parameter sets. Also M12 → 2; M14 → 6; M17 → 3 | AC-09 (TR-52, TR-57) | none known |
  | app: credentials, bodies, `root_path`, flags, auth off | same file | guard rows, green when written: M1 → 5; M28 → 3; M2 → 2; M3 → 1; M20 → 1; M4 → 1; M5 → 1 | AC-09 (TR-52–55) | the Swagger and ReDoc scripts are not run in-process (stage 8, browser) |
  | app: switched-off routes | same file (6 cases) | guard rows: M6 → 6; M7 → 2 | AC-09 (TR-56) | none known |
  | app: schema, `app.*_url`, Tool routes after gating, methods, custom URLs | same file | guard rows: M8 → 2; M9 → 2; M27 → 4; M10 → 1; M11 → 1; M21 → 1; M12 → 2; M22 → 1; M23 → 1 | AC-09 (TR-57), C2-18, K2-F3 | M12 does not make the build check fire, as the plan's row guessed (plan notes) |
  | app: build check | same file (3 cases) | red first: no error for a moved route and for none registered; `AttributeError` for a route without a handler. M30 → 2 (the found paths in the message) | AC-09 (D20) | the branch where the app has no redirect URL is not taken: `serve()` never sets it. fastapi versions other than 0.167.0: one hand run of the probe on 0.115.0 |
  | app: `/channels/` and path-parameter refusals; `cantus serve` | same file (14 cases); `tests/cli/test_serve_documentation_urls.py` (2) | red first: no `ValueError` for the prefix (6 cases) and, at stage 6, for a `{` (6 cases). M13 → 1 (cli); M29 → 6 | AC-09 (C2-18, D23) | a value with both a brace and the prefix: which message comes first is not tested (stage-6 E-4). `docs_url="/channels"` is accepted; `/channels/` then answers a 307 outside the guard (stage 7, S-3) |
  | app: relayed, remote, local foreign `Host`/`Origin`, after build | same file | guard rows: M14 → 6; M24 → 4; M15 → 1; M25 → 1; M16 → 1; M17 → 3; M26 → 1 | AC-09 (D20, D24), K2-F15 | a real relay or tunnel: not run at stage 8 |
  | docs: stale statements, the `curl` example, anchor, links, quoted title | `tests/docs/test_serve_documentation_statements.py` (34) | red first: 19 stale quotes present and no `curl` with the token on either serve page (21 red). The anchor, link and title cases were green when written: M18 → 1; M31 → 1; M32 → 1; M33 → 1 | AC-09 (ticket: C2-20, V2-F17) | the wording is a P row, judged at stage 6 and in two delta reviews; the mirrors of the serve and channel pages are under no automatic check of their prose |
  | docs: `docs/api/` | `npm run docs:api` | **not applicable**: the run produces no difference, because the corpus's pinned file set holds none of the pages this ticket changes, so the plan's mutation for this row cannot fail (plan notes) | ticket-rules §2 | — |
  | existing tests changed | `tests/serve/test_host_check.py` (three parameters removed), `tests/legacy/test_alias_routes.py` (two tests: the four documentation paths added to the expected lists), `tests/serve/test_security.py` (the schema scan sends the token, asserts 200 and that the schema lists the Tool) | M19 → 1 proves the schema scan is not vacuous. No other existing test turned red | AC-09 | T-0038's committed M18 was recorded with the three removed parameters and stays as that ticket's record |

- Stage 6 and 7 (2026-12-11): findings and dispositions in
  `.proj.specs/0002-serve-hardening/reports/T-0040/stage6.md` (both axes and two delta reviews);
  the security report is `.proj.specs/0002-serve-hardening/review/security-T-0040.md` (no finding
  at the report threshold; five inputs for the epic's chain analysis). One finding changed
  behaviour, by the user's decision: a documentation URL that contains `{` is refused (P-2). One
  process fault is recorded: mutations ran in the checkout while two reviewers were reading it
  (E-1).

- Stage 8 (2026-12-11): `.proj.specs/0002-serve-hardening/reports/T-0040/stage8/`. Surfaces: the
  real `cantus serve` process over loopback TCP with `curl`, on the wheel of `1bcca8e` (401 without
  or with a wrong token and 200 with the token on the four routes, `GET` and `HEAD`; the two
  refusals exit 1; auth off answers 200); a Chromium pane against the real process, on the wheel of
  `4d37c8d` (auth off: `/docs` and `/redoc` render and list the Tool; `bearer`: the 401 JSON). Not
  verified: other browsers, a real relay, `api-key` mode on the real process, Windows and Linux.

- Left for the user or a later ticket: `cantus serve` prints a traceback, not `cantus serve: error:`,
  for the build check's `RuntimeError` (stage 7, S-11; the server does not start). T-0042 writes
  the CHANGELOG entry and the migration guide from the contract list above.

