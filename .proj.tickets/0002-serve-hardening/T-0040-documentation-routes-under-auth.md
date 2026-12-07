---
id: T-0040
title: Documentation routes require authentication when auth is on
epic: 0002-serve-hardening
status: todo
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

## Comments
