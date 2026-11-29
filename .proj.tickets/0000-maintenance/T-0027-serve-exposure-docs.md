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
- **quickstart 的 `PYTHONPATH=.`：** 使用者 2026-11-28 決定，從 T-0020「Known, not changed」清單提前取出這一項處理，
  清單其他項目不動。
- **Google Chat 頁：** 維持 loopback 加 auth `none`，因為它不接 tunnel（Pub/Sub pull），這也是使用者 2026-11-28 的決定。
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

- 2026-11-29, implementation (`99999e6`). Branch rebased on `main` at `2425c0a` (after #75), so the
  OQ entries are OQ-017 to OQ-019.
- Stage 6 (2026-11-29): `/code-review` on `2425c0a..99999e6`, Standards and Spec axes, each a fresh
  `harness-reviewer`. No high finding. Spec: 19 findings (medium F1, F6, F9). Standards: 14 rule
  findings (medium S1, S2) and 7 judgement calls. The worst, confirmed by the main session against
  `2425c0a`: OQ-017 cited `cantus/config.py:58`, a blank line (the default host is at `:59`), and
  described `serve()`'s warning as testing only `auth_mode` and `dashboard`, when it also needs
  introspection on (`cantus/serve/app.py:191`); OQ-018 cited `app.py:234-237` for a description built
  at `:238`. The user chose to fix as proposed. Raw reports stayed in the session; the review packet's
  manifest is `.scratch/T-0027/stage6/manifest.md` (local).
- Stage-6 dispositions, applied in `0842696` unless marked:
  - Fixed: S1/F1, S2, S3/F2 (OQ-017 and OQ-018 line numbers and the warning conditions); S4/F5 and
    the Reason / Not blocked claims (verified / inferred marks added, mixed marks split); F4/J6 (full
    path to `chain-analysis.md`); F3/J5 (OQ-018 now cites this ticket's stage 8 instead of an
    untracked file); J4 (OQ-019's Not blocked no longer calls bearer a mitigation of R2-5).
  - Fixed in the pages: F12 (the TUI step gives the token commands for the third shell); J2 (the
    cookbook token step is skipped when the quickstart token is set, and otherwise prints the value);
    F17 (cmd uses `set "VAR=<token>"`, and the quickstart says why); F15/J3 (`tui.md` "how it relates
    to serve", the opening of the serve page's Authentication section, the `bearer` row naming
    `api-key` too); S5/F14 (the root quickstart links to the serve page without a custom anchor);
    S6 (zh-tw quickstart heading gets `{#serve-via-cli}`, zh-tw links carry it); S7, S8, S9/F18
    (zh-tw wording).
  - Fixed in this file: S10 (the zh-TW section names the `PYTHONPATH=.` decision and Google Chat);
    S11/F11 (inventory rebuilt below); F6, F7, F8, F9, F10, S12, S13, S14 (stage 8 re-run on
    `0842696` with every command logged, both surfaces, and the full checks re-run).
  - Recorded, not changed: F13 (cookbooks rely on `PYTHONPATH=.` from the quickstart; out of the
    deliverable); F16 (three additions beyond the deliverable, all in chain-analysis's direction: the
    `bearer` row, the `/channels/*` sentence in the tunnel note, the `Authorization` sentence); F19 and
    S14's quoting point (`pip install cantus-agent[serve]` unquoted fails in zsh; pre-existing on every
    page); J1 (nine near-identical security notes; to update together when OQ-018 or C2 is settled);
    J7 (`python` must be the environment's interpreter; the page already assumes it).
- Inventory, rebuilt after the fixes (generated by script from the files at HEAD):

Every `cantus serve` / `cantus tui` command inside a fenced block under `docs/site/` and in `docs/quickstart-desktop.md`, HEAD of the T-0027 branch. Line = the line the command starts on. "Credential step" = a fenced command that sets `CANTUS_SERVE_BEARER_TOKEN` appears earlier on the same page. "Tunnel follows" = a `cloudflared tunnel` command appears later on the same page.

| file:line | fence | command (full) | host / URL | auth | credential step | tunnel follows |
|---|---|---|---|---|---|---|
| docs/quickstart-desktop.md:99 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/quickstart-desktop.md:139 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes, a setting command earlier on the page | no |
| docs/site/channels/discord.md:65 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:discord_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/channels/google-chat.md:105 | bash | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_channel` | 127.0.0.1 (default) | none (default) | n/a | no |
| docs/site/channels/line.md:62 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:line_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/channels/telegram.md:56 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:telegram_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/quickstart-desktop.md:105 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/quickstart-desktop.md:145 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes, a setting command earlier on the page | no |
| docs/site/tui.md:13 | bash | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | n/a | no |
| docs/site/tui.md:19 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no setting command on the page (prose names the variable) | no |
| docs/site/tui.md:68 | bash | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | yes, a setting command earlier on the page | no |
| docs/site/zh-tw/channels/discord.md:65 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:discord_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/zh-tw/channels/google-chat.md:105 | bash | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_channel` | 127.0.0.1 (default) | none (default) | n/a | no |
| docs/site/zh-tw/channels/line.md:62 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:line_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/zh-tw/channels/telegram.md:56 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:telegram_channel` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/zh-tw/quickstart-desktop.md:105 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes, a setting command earlier on the page | yes |
| docs/site/zh-tw/quickstart-desktop.md:145 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes, a setting command earlier on the page | no |
| docs/site/zh-tw/tui.md:13 | bash | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | n/a | no |
| docs/site/zh-tw/tui.md:19 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no setting command on the page (prose names the variable) | no |
| docs/site/zh-tw/tui.md:68 | bash | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | yes, a setting command earlier on the page | no |

Rule check (no block binds 0.0.0.0 or precedes a tunnel without bearer/api-key and a credential step): 0 violations.

Excluded, and why: prose mentions of `cantus serve` / `cantus tui` (not command blocks); Python `serve(...)` examples on `protocols/serve.md`; `docs/site/public/interactive/data/knowledge-graph.{json,js}`, which quote the two commands inside a data snapshot (`cantus serve --registry-import ...`, `cantus tui --url http://127.0.0.1:8765`), bind no `0.0.0.0` and precede no tunnel; `docs/migrations/*` (historical, out of scope).

- Stage 8, CLI and HTTP surface (2026-11-29, on `0842696`). A wheel built from `git archive 0842696`
  was installed into a fresh `uv` venv (Python 3.12) outside the repository; `cantus.__file__`
  pointed into its `site-packages`. A generated script ran the bash fences extracted from that
  commit's pages verbatim, echoing each command; the only substitutions were `<token>` (replaced by
  the value the token step printed), placeholder channel credentials of a valid shape, and
  `pip install ...` (replaced by the wheel install). `mytools/app.py` came from each page's own
  Python block; for the quickstart it adds a `Registry` and a test-only marker that records whether
  the tool body ran. Real sockets on `127.0.0.1:8765`, `curl`, macOS.
  - Quickstart: the server stayed up. `POST /tools/add` gave 401 without the token and 200 with it.
    C2's request (`Content-Type: text/plain`, `Origin: https://evil.example`,
    `Host: attacker.example:8765`) gave 401 and the body did not run. `/openapi.json`, `/docs` and
    `/redoc` gave 200 without the token; `/introspection` gave 401. In a third shell started with
    `env -i`, the TUI fence's bash line set the token and the documented `cantus tui` ran under a pty
    for 6 s; the server log shows its `/introspection` polls at 200 (the one 401 is the tokenless probe).
  - LINE and Telegram, each in a fresh shell with no token: the token fence ran as printed, both
    servers started with the documented command, `POST /tools/echo` gave 401 without and 200 with the
    token. Without bearer, LINE's route gave 401 on a bad signature and 200 on a valid one, and
    Telegram's gave 401 on a wrong secret and 200 on the right one. Discord: read only.
  - Serve page: its three empty variables, then the quickstart command: `/docs`, `/openapi.json` and
    `/redoc` gave 404, and `POST /tools/add` with the shell's token gave 200.
  - Evidence: `.scratch/T-0027/stage8-installed-0842696-2026-11-29.txt`, with `stage8.sh` and
    `gen.py` (local). The first run, on the working tree before stage 6, is kept as
    `stage8-installed-2026-11-29.txt`; it is superseded.
- Stage 8, documentation-site surface (2026-11-29, on `0842696`): the built site under
  `vitepress preview`, in the desktop app's built-in browser. All 18 links to `#serve-via-cli` or
  `#documentation-routes` on the changed en and zh-tw pages resolve to their headings; clicking the zh-tw
  LINE page's link lands on the serve page's section, rendered; no console errors. Evidence:
  `.scratch/T-0027/stage8-browser-0842696-2026-11-29.md` (local).
- Full checks on the final tree (`0842696` plus this file and `OPEN-QUESTIONS.md`, which no check
  reads differently): pytest 1961 passed / 3 skipped, ruff, mypy, `check_no_dev_paths.sh`,
  `verify-project.py`, `npm run docs:build` pass; `npm run docs:api` changes nothing; no file under
  `cantus/`, `tests/`, `scripts/`, `.github/`, `pyproject.toml`, `docs/migrations/`, `docs/adr/`,
  `CONTEXT.md` or the epic 0001 spec directory changed since `main`. Evidence:
  `.scratch/T-0027/full-checks.txt` (local).
- Not covered: the PowerShell and cmd forms (read only), Windows, Linux, a real browser sending C2's
  request, GitHub's rendering of the root `docs/quickstart-desktop.md`.
- en/zh-tw shell fences: `tests/docs/parity.py`'s `compare_pair_files` reports none differing on the
  channel, serve, tui and quickstart pages (`.scratch/T-0027/fence-parity.txt`, local, re-run on the
  final tree).
- Known, not changed: the cookbooks run the echo worker as a separate process
  (`python scripts/worker.py`), which cannot drain the server process's in-memory channel queue. This
  is OQ-011's subject, so it is not repeated here.
