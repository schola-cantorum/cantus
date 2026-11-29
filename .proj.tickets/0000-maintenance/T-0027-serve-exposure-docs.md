---
id: T-0027
title: Document safe exposure of cantus serve (chains C1, C5; interim mitigation for C2)
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Changes documentation pages and adds three deferred questions to .proj.specs/OPEN-QUESTIONS.md only; no change to cantus/ runtime behaviour, public API, tests, workflows, pyproject dependencies or guard scripts.
---

## Context

Epic 0001's close-out chain analysis (`.proj.specs/0001-tool-rename-phase-one/review/chain-analysis.md`)
found three pre-existing chains that cross a trust boundary. `docs/agents/review.md` asks for a ticket
before the epic is called done. On 2026-11-28 the user decided (retrospective, decision 16) that this
ticket handles C1 and C5 and carries the interim mitigation for C2. C2's runtime fix is deferred
under an exception recorded in `chain-analysis.md`, "Decisions on the tickets". The ticket also absorbs
the quickstart `0.0.0.0` ticket that T-0020 promised for SEC-T0020-6 (retrospective, decision 9, item 4).

- **C1:** `cantus serve` defaults to auth `none`. The quickstart teaches `--host 0.0.0.0` with no auth,
  and the channel cookbooks tunnel the port publicly with no auth and no security note.
- **C5:** with bearer or api-key auth on, `/docs`, `/openapi.json` and `/redoc` stay public and list
  every tool's name, description and argument schema.
- **C2 (mitigation only):** a web page in the user's browser can POST to the default loopback server.
  With bearer auth on, that request gets 401 before the tool body runs. This was verified in process
  on 2026-11-28 (`.scratch/T-0027/c2-bearer-check-2026-11-28.txt`); it was not checked in a browser.

## Deliverable

Pages: each English page, its zh-tw mirror under `docs/site/zh-tw/`, and the root
`docs/quickstart-desktop.md`.

1. **Quickstart** (`docs/site/quickstart-desktop.md`, zh-tw mirror, `docs/quickstart-desktop.md`):
   - The serve command binds `127.0.0.1`, and `--host 0.0.0.0` is removed (user, 2026-11-28). The
     page's tunnel already targets `127.0.0.1:8765` (`:88`), so nothing on it needs another machine to
     connect.
   - The serve command adds `--auth-mode bearer` and a token step. The token step:
     - generates a random value with a command that works on all three OSes, for example
       `python -c "import secrets; print(secrets.token_urlsafe(32))"`, not `openssl`;
     - sets `CANTUS_SERVE_BEARER_TOKEN` in bash, PowerShell and cmd forms, as the page already does
       for API keys (`:27-33`).

     The token step is required: without it bearer mode exits 1 (`cantus/serve/security.py:81-85`,
     `cantus/cli.py:301-305`).
   - The `cantus tui --url http://127.0.0.1:8765` step (`:99-102`) gains `--auth-mode bearer` and
     the same token. Otherwise `/introspection` answers 401 under bearer auth.
   - The serve command gains the `PYTHONPATH=.` step that `--registry-import` needs, in bash,
     PowerShell and cmd forms. The console script does not put the working directory on `sys.path`
     (`cantus/cli.py:172-197`). This takes one item from T-0020's "Known, not changed" list
     (`T-0020:284-285`) ahead of retrospective decision 5, by the user's decision of 2026-11-28; the
     rest of that list is not touched.
   - The security note sits beside the commands it concerns, not only in the tunnel section. It says
     that `/docs`, `/openapi.json` and `/redoc` stay public under auth.
   - The tunnel section's "once `cantus serve` is running on 127.0.0.1" agrees with the command above it.
2. **Channel cookbooks** (`docs/site/channels/line.md`, `telegram.md`, `discord.md`, zh-tw mirrors):
   - The serve command adds `--auth-mode bearer` and the token step.
   - The tunnel step repeats the security note.
   - The pages say that bearer auth does not affect the `/channels/*` webhook routes. Each route checks
     its platform's own signature and is mounted without the auth dependency (`line.py:86`,
     `telegram.py:108`, `discord.py:286`).
3. **TUI page** (`docs/site/tui.md`, zh-tw mirror): the `cantus tui` command at `:13` shows the bearer
   form, or says that a server started with bearer auth needs it.
4. **Serve page** (`docs/site/protocols/serve.md`, zh-tw mirror):
   - The auth table row for `none` (`:109`) stops presenting `none` as fit for teaching. It says a web
     page in the user's browser can send requests to a loopback server, and advises bearer auth even
     on loopback.
   - The sentences that ask for auth only "beyond loopback" (`:175`, `:287`) also say that a page in
     the user's browser can reach a loopback server. The other loopback-with-`none` examples stay as
     they are (user, 2026-11-28): `serve.md:19-27`, `README.md:64-72`, `README.zhTW.md:71`,
     `docs/site/channels/google-chat.md:105`.
   - A new sentence: the three documentation routes stay public under auth. It shows how to switch
     them off in settings (`None`) and, for bash, through an empty `CANTUS_SERVE_DOCS_URL`,
     `CANTUS_SERVE_OPENAPI_URL` or `CANTUS_SERVE_REDOC_URL`. No PowerShell or cmd form is shown: in
     those shells an empty assignment can delete the variable instead of setting it empty, and that
     was not verified.
5. **`.proj.specs/OPEN-QUESTIONS.md`** gains three entries, in the file's shape:
   - **OQ-017:** should `cantus serve` warn or refuse on a non-loopback host with auth `none`? The two
     warnings a default start prints (`cantus/serve/app.py:198-206`, `cantus/cli.py:307-313`) do not
     look at the host.
   - **OQ-018:** should `/docs`, `/openapi.json` and `/redoc` come under the auth dependency when auth
     is on? The entry notes that a page using DNS rebinding can read them.
   - **OQ-019:** should HTTP dispatch (`POST /tools/{name}`) run `validate_args` and the hooks? This is
     the R2-5 family. The entry cross-references OQ-010 instead of repeating it.

Out of scope:
- any change under `cantus/`, `tests/`, `scripts/`, `.github/workflows/` or `pyproject.toml`;
- the C2 runtime fix (Origin and Host checks) and running C2's browser leg;
- `docs/migrations/*`, which are historical guides;
- the warn/refuse behaviour itself.

## Acceptance criteria

- A saved inventory lists every `cantus serve` and `cantus tui` command block in the pages above and
  in `docs/site/` as a whole, giving each block's host, auth flags and whether a tunnel follows. No
  block binds `0.0.0.0`, or sits before a public tunnel, without `--auth-mode bearer` (or `api-key`)
  and its credential step. The inventory is reviewed at stage 6.
- The documented quickstart sequence runs as written on an installed build: token step, serve
  command, then `cantus tui`. This means `cantus serve` stays up; `/tools/<name>` answers 401
  without the token and 200 with it; `/openapi.json` answers 200 without it; and C2's cross-site
  `text/plain` request answers 401 and the tool body does not run. One OS runs this (macOS). The bash
  form is the one executed; the PowerShell and cmd forms are checked by reading only.
- The LINE and Telegram cookbook commands start with placeholder channel credentials and the bearer
  flags. The Discord command is checked by reading only: its gateway connection needs a real bot token.
- The bash form for switching off the documentation routes behaves as the serve page says: 404 with an
  empty variable. It is checked on an installed build.
- The en/zh-tw shell fences of in-scope pages stay identical (`tests/docs/parity.py`). The channel and
  serve pages are outside `IN_SCOPE_PAGES`, so their en/zh-tw match is checked by a saved diff of the
  fences. No new text names the legacy `/skills` routes (`tests/test_rename_sweep.py` P10). Token
  placeholders take the form `Bearer <token>` or `Bearer $VAR` (`scripts/check_no_dev_paths.sh:52-56`).
- No Python block is added to or removed from an executed page, so `tests/docs/vv_skip_baseline.json`
  does not change.
- The three OQ entries mark each claim verified, inferred or not verified. Every `path:line` in them
  resolves on the branch base.
- `pytest`, `ruff check .`, `mypy cantus`, `bash scripts/check_no_dev_paths.sh`,
  `python3 scripts/verify-project.py` and `npm run docs:build` pass on the commit that is pushed.
- The frozen epic 0001 spec, `CONTEXT.md`, ADR-0004 and ADR-0017 are unchanged.

## 給使用者（zh-TW）

這張票只改文件，把 C1 與 C5 的修正寫進去，也替 C2 加上暫時的緩解。

- **quickstart：** 只綁 `127.0.0.1`，啟動指令加上 bearer auth。token 用三個 OS 都能跑的指令隨機產生，並附 bash、
  PowerShell、cmd 三種設定寫法。同一頁的 `cantus tui` 指令一起帶上 bearer。安全提醒移到指令旁邊，前後矛盾的
  地方也一併修正。
- **LINE、Telegram、Discord 教學頁：** 中英文都在啟動指令加上 bearer，tunnel 步驟重複安全提醒，並說明 webhook
  不受 bearer 影響。
- **tui 頁：** 補上 bearer 的寫法。
- **serve 頁：** 不再寫 `none` 適合教學，改成建議連 loopback 也開 bearer。註明三個文件路由在開了 auth 之後仍然公開，
  以及關掉它們的方法。
- **另記三則待決問題：** 原本的「要警告還是拒絕」問法保留；文件路由要不要納入 auth；HTTP 呼叫要不要跑
  `validate_args` 與 hook。

驗證時會在 macOS 上照文件的指令，啟動一個安裝好的版本，確認：
- 不帶 token 時回 401；
- C2 的跨站請求回 401，而且 tool 沒有執行；
- 文件路由的關閉方式有效。

PowerShell 與 cmd 的寫法只做閱讀檢查，瀏覽器裡的行為也不在這張票驗證。

## Comments

- Verification surfaces:
  - the built documentation site, viewed in a browser, for the pages;
  - the installed CLI and HTTP server, on macOS, for the commands.

  Each check states which surface it covers.
- Stages 1, 4, 5, 6, 8 and 9 run (ADR-0012). Stage 6 means `/code-review` on the captured diff.
  Stage 7 does not run: no workflow, dependency declaration or guard script changes.
- No test code changes are planned, so no test plan table is needed. If one becomes necessary, it goes
  to the user first.
- Ordering: the epic 0001 close-out PR adds OQ-016 to `OPEN-QUESTIONS.md`, so this ticket's entries are
  OQ-017 to OQ-019. Branch from `main` after that PR lands, or rebase on it, to avoid a conflict at the
  end of the file.

- 2026-11-29, implementation. Branch rebased on `main` at `2425c0a` (after #75), so the OQ entries
  are OQ-017 to OQ-019. Line numbers cited in them were checked against `2425c0a`.
- Inventory of every `cantus serve` and `cantus tui` command block under `docs/site/` and in
  `docs/quickstart-desktop.md`, after the change (generated by script; prose mentions and Python
  `serve(...)` examples are not command blocks). No block binds `0.0.0.0`; every block followed by a
  tunnel carries `--auth-mode bearer`. Google Chat stays on auth `none` with no tunnel (Pub/Sub pull),
  as the user decided on 2026-11-28. `tui.md:11` keeps the plain form and the bearer form follows it.

| file:line | command | host | auth | tunnel follows on page |
|---|---|---|---|---|
| docs/quickstart-desktop.md:98 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/quickstart-desktop.md:124 | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no |
| docs/site/channels/discord.md:63 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/channels/google-chat.md:104 | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_cha` | default 127.0.0.1 | none (default) | no |
| docs/site/channels/line.md:60 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/channels/telegram.md:54 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/quickstart-desktop.md:104 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/quickstart-desktop.md:130 | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no |
| docs/site/tui.md:11 | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | no |
| docs/site/tui.md:18 | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no |
| docs/site/tui.md:66 | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | no |
| docs/site/zh-tw/channels/discord.md:63 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/zh-tw/channels/google-chat.md:104 | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_cha` | default 127.0.0.1 | none (default) | no |
| docs/site/zh-tw/channels/line.md:60 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/zh-tw/channels/telegram.md:54 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/zh-tw/quickstart-desktop.md:104 | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app` | 127.0.0.1 | bearer | yes |
| docs/site/zh-tw/quickstart-desktop.md:130 | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no |
| docs/site/zh-tw/tui.md:11 | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | no |
| docs/site/zh-tw/tui.md:18 | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no |
| docs/site/zh-tw/tui.md:66 | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | no |

- Stage 8 (2026-11-29), surface: the installed CLI and HTTP server on macOS. A wheel built from the
  working tree was installed into a fresh `uv` venv (Python 3.12) outside the repository, and
  `cantus.__file__` pointed into that venv's `site-packages`. Commands ran as the pages give them, over
  real sockets on `127.0.0.1:8765`, with `curl`:
  - quickstart: the token step, `PYTHONPATH=.`, the serve command, then `cantus tui ... --auth-mode
    bearer` under a pseudo-terminal for 6 s. The server stayed up. `POST /tools/add` returned 401
    without the token and 200 with it. C2's request (`Content-Type: text/plain`, foreign `Origin` and
    `Host`) returned 401, and the tool body did not run (a marker file it writes stayed absent).
    `/openapi.json` returned 200 without the token. The TUI's `/introspection` polls returned 200 in
    the server log; the one 401 there is the tokenless `curl` check.
  - LINE and Telegram: the cookbooks' token step and serve commands with placeholder channel
    credentials. Both servers started. With no bearer header, the LINE route returned 401 on a bad
    signature and 200 on a valid one, and the Telegram route returned 200 with the right secret.
    `POST /tools/echo` without bearer returned 401. Discord was checked by reading only.
  - serve page: the three empty `CANTUS_SERVE_*_URL` variables made `/docs`, `/openapi.json` and
    `/redoc` return 404, and `POST /tools/echo` still returned 200 with the token.
  - Not run: the PowerShell and cmd forms (checked by reading only), a real browser, Windows, Linux.
  - Evidence: `.scratch/T-0027/stage8-installed-2026-11-29.txt` (local).
- en/zh-tw shell fences: `tests/docs/parity.py`'s `compare_pair_files` reports none differing on the
  channel, serve, tui and quickstart pages (`.scratch/T-0027/fence-parity.txt`, local).
- Known, not changed: the cookbooks run the echo worker as a separate process
  (`python scripts/worker.py`), which cannot drain the server process's in-memory channel queue. This
  is OQ-011's subject, so it is not repeated here.
