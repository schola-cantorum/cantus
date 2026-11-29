---
id: T-0027
title: Document safe exposure of cantus serve (chains C1, C5; interim mitigation for C2)
epic: 0000-maintenance
status: done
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
- Stage-6 dispositions. The page and OQ fixes landed in `0842696`; OQ-018's `/docs` and `/redoc`
  evidence in `bc9fbc3`; the ticket records in `bc9fbc3`. Later corrections are listed under the delta review below.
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
  - Recorded, not changed: F13 at first (cookbooks relied on `PYTHONPATH=.` from the quickstart);
    the delta review showed OQ-016 records the user's decision that T-0027 adds it to the commands it
    rewrites, so `405831a` adds it to the cookbooks' serve fences; F16 (three additions beyond the deliverable, all in chain-analysis's direction: the
    `bearer` row, the `/channels/*` sentence in the tunnel note, the `Authorization` sentence); F19 and
    S14's quoting point (`pip install cantus-agent[serve]` unquoted fails in zsh; pre-existing on every
    page); J1 (nine near-identical security notes; to update together when OQ-018 or C2 is settled);
    J7 (`python` must be the environment's interpreter; the page already assumes it).
- Delta review (2026-11-29), at the user's request after stage 6 (which was otherwise not re-run):
  one workflow over `99999e6..bc9fbc3`. Eleven skeptics each checked one stage-6 finding group
  against the files on `bc9fbc3` and `2425c0a`; three finders (code truth, a student following the
  pages, bilingual and standards) looked for new defects, and each new finding faced two refuters; a
  completeness critic closed it. Result: 7 groups fixed, 4 partial; 19 new findings, none refuted;
  the critic added 10. Run `wf_2e5a0926-06a` (session-local transcript). Corrections in `405831a`:
  - Pages: the cmd form is unquoted again, because a quoted `set "VAR=<token>"` pasted literally would
    start a server with the public token `<token>`, while the unquoted one fails closed; the quickstart
    now says to replace `<token>` with its angle brackets. The third shell is opened in the same folder
    with the same Python environment, and `/health` is named beside `/introspection` as answering 401
    (`cantus/serve/dashboard.py:89-94`). The cookbooks say "skip the token command below" (not "this
    step"), give `echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` to check without printing, warn that the
    printed token is a password, and add `export PYTHONPATH=.` to the serve fence. The serve page names
    the Google Chat exception, limits "examples" to the quick start, and no longer says the code
    requires bearer behind a tunnel.
  - OQ-017 to OQ-019: locators name chain-analysis's real sections; Reason says what has to happen
    first; OQ-017 cites the design comment at `cantus/serve/app.py:194-196`; OQ-018's range is
    `app.py:269-285`, its "every server" is narrowed, and its 404 claim names the form that was run;
    OQ-019 marks the bearer sentence and cites OQ-010's Reason.
  - Records: stage 8 re-run on `405831a` (below) with every probe's command logged, all tokens
    redacted, the build commands, the TUI screen text and the fences not run; the inventory rebuilt
    by a saved script with its SHA; this list.
  - Recorded, not changed: the unquoted `pip install cantus-agent[...]` now follows a new lead-in
    sentence (same as F19, pre-existing); a token typed into `export`/`$env:` lands in shell history;
    the LINE cookbook also calls the worker's shell "a third shell"; `protocols/serve.md`'s own
    examples still use `openssl rand` (outside the serve-page deliverable); `llms.txt:204` shows
    `cantus serve` without auth (outside the inventory's scope); the quickstart never shows how to
    write `mytools/app.py`, so stage 8 adds it as a fixture (pre-existing); ADR-0018 (`proposed`)
    asks for keys pressed and full request records, which this stage 8 meets only in part (no keys,
    status codes only).
- Inventory, rebuilt after the delta review:

Generated by `.scratch/T-0027/inventory.py` on `405831a`. Line = the line the command starts on. Credential step = a fenced command setting `CANTUS_SERVE_BEARER_TOKEN` appears earlier on the page. Tunnel follows = a `cloudflared tunnel` command appears later on the page.

| file:line | fence | command | host / URL | auth | credential step | tunnel follows |
|---|---|---|---|---|---|---|
| docs/quickstart-desktop.md:99 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes | yes |
| docs/quickstart-desktop.md:139 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes | no |
| docs/site/channels/discord.md:68 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:discord_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/channels/google-chat.md:105 | bash | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_channel` | 127.0.0.1 (default) | none (default) | n/a | no |
| docs/site/channels/line.md:65 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:line_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/channels/telegram.md:59 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:telegram_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/quickstart-desktop.md:105 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes | yes |
| docs/site/quickstart-desktop.md:145 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes | no |
| docs/site/tui.md:13 | bash | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | n/a | no |
| docs/site/tui.md:19 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no (prose names the variable) | no |
| docs/site/tui.md:68 | bash | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | yes | no |
| docs/site/zh-tw/channels/discord.md:68 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:discord_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/zh-tw/channels/google-chat.md:105 | bash | `cantus serve --registry-import mytools.app:registry --channels mytools.app:google_chat_channel` | 127.0.0.1 (default) | none (default) | n/a | no |
| docs/site/zh-tw/channels/line.md:65 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:line_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/zh-tw/channels/telegram.md:59 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry --channels mytools.app:telegram_channel` | 127.0.0.1 | bearer | yes | yes |
| docs/site/zh-tw/quickstart-desktop.md:105 | bash | `cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry` | 127.0.0.1 | bearer | yes | yes |
| docs/site/zh-tw/quickstart-desktop.md:145 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | yes | no |
| docs/site/zh-tw/tui.md:13 | bash | `cantus tui --url http://127.0.0.1:8765` | http://127.0.0.1:8765 | none (default) | n/a | no |
| docs/site/zh-tw/tui.md:19 | bash | `cantus tui --url http://127.0.0.1:8765 --auth-mode bearer` | http://127.0.0.1:8765 | bearer | no (prose names the variable) | no |
| docs/site/zh-tw/tui.md:68 | bash | `cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer` | https://<slug>.trycloudflare.com | bearer | yes | no |

Rule check (no block binds 0.0.0.0, or precedes a tunnel, without bearer/api-key and a credential step): 0 violations.

Excluded: prose mentions; Python `serve(...)` examples on protocols/serve.md; `docs/site/public/interactive/data/knowledge-graph.{json,js}` (a data snapshot quoting the two commands, no 0.0.0.0, no tunnel); `docs/migrations/*` (historical, out of scope); `llms.txt` (outside docs/site/). Google Chat keeps auth none on loopback with no tunnel (it pulls from Pub/Sub), as the user decided on 2026-11-28.

- Stage 8, CLI and HTTP surface (2026-11-29, on `405831a`; supersedes the runs on the working tree and
  on `0842696`). `git archive 405831a`, `uv build --wheel`, a fresh `uv` venv (Python 3.12) outside
  the repository, the wheel installed with `[serve,tui]`; `cantus.__file__` pointed into the venv. A
  script generated from that commit's pages ran their bash fences verbatim with `set -v`; the only
  substitutions: the quickstart token command's output is captured into a variable, `<token>` is
  replaced by that value, channel credentials get placeholder values of a valid shape, and
  `pip install` is replaced by the wheel install. Fixtures: the cookbooks' `mytools/app.py` is their
  own Python block; the quickstart's is its step-3 tool plus a `Registry` and a test-only marker
  that records whether the tool body ran. Every probe prints its `curl` command. macOS, real sockets
  on `127.0.0.1:8765`.
  - Quickstart: server up. `POST /tools/add` 401 without the token, 200 with it. C2's request
    (`Content-Type: text/plain`, `Origin: https://evil.example`, `Host: attacker.example:8765`) 401,
    and the body did not run. `/openapi.json`, `/docs`, `/redoc` 200 without the token;
    `/introspection` and `/health` 401. A third shell (`env -i bash`) ran the TUI fence's bash line,
    then the documented `cantus tui` under a pty for 6 s with no keys pressed: its screen shows the
    five tabs and the Sessions list with the `tool:add` run, and the server log shows its
    `/introspection` and `/health` polls at 200.
  - LINE and Telegram, each from a shell with no token and no `PYTHONPATH`: the check printed an empty
    result, the token fence ran, and the serve fence (with its `export PYTHONPATH=.`) started the
    server. `POST /tools/echo` 401 without the token, 200 with it. Without bearer, LINE's route 401 on a
    bad signature and 200 on a valid HMAC; Telegram's 401 on a wrong secret and 200 on the right one.
  - Serve page: its three empty variables, then the quickstart serve command: `/docs`,
    `/openapi.json`, `/redoc` 404; `POST /tools/add` with the shell's token 200.
  - Not run: the `cloudflared tunnel` fences (no public tunnel), platform-API `curl` fences,
    `python scripts/worker.py`, the PowerShell and cmd lines, the Discord page, `Settings(... = None)`.
  - Evidence (local): `.scratch/T-0027/stage8-installed-405831a-2026-11-29.txt`,
    `stage8-tui-screen-405831a.txt`, `stage8-405831a.sh`, `stage8-gen.py`, `stage8-fences.py`.
- Stage 8, documentation-site surface (on `405831a`): the built site under `vitepress preview` in
  the desktop app's built-in browser. All 232 same-site links inside `<main>` on the changed pages, en
  and zh-tw, answer 200, and every fragment resolves to an element. On `0842696`, a click on the zh-tw
  LINE page's serve link landed on the rendered section with no console errors. Evidence:
  `.scratch/T-0027/stage8-browser-405831a-2026-11-29.md` (local).
- Discord, checked by reading on `405831a`: en and zh-tw section 4 carry the same token fence and the
  same serve fence as LINE apart from `--channels mytools.app:discord_channel`; the serve fence has
  `--auth-mode bearer` and `export PYTHONPATH=.`; the tunnel note is present; the interactions route
  is mounted without `dependencies` (`cantus/serve/channels/discord.py:286`). PowerShell and cmd lines
  of the quickstart were read for syntax only.
- Full checks: run on the pushed commit, the one that adds this line; the output names its SHA:
  `.scratch/T-0027/full-checks-final.txt` (local).
- en/zh-tw shell fences: `tests/docs/parity.py`'s `compare_pair_files` finds none differing on the
  channel, serve, tui and quickstart pages; recorded in the full-checks output.
- Known, not changed: the cookbooks run the echo worker as a separate process
  (`python scripts/worker.py`), which cannot drain the server process's in-memory channel queue. This
  is OQ-011's subject, so it is not repeated here.

## Coverage report

| AC | Evidence | Result |
|---|---|---|
| Inventory of every serve/tui block; none binds `0.0.0.0` or precedes a tunnel without bearer and a credential step; reviewed at stage 6 | Inventory above (`inventory.py` on `405831a`); stage 6 and the delta review | met |
| Quickstart sequence runs as written on an installed build: server up, 401/200, `/openapi.json` 200, C2 401 with no body run; then `cantus tui` | `stage8-installed-405831a-2026-11-29.txt`, `stage8-tui-screen-405831a.txt` | met on macOS; the module `mytools/app.py` is a fixture the page does not show |
| LINE and Telegram start with placeholder credentials and bearer; Discord by reading | stage 8 above; Discord reading above | met |
| Docs routes switched off with empty variables answer 404 on an installed build | stage 8 above | met for the bash form; `Settings(... = None)` not run |
| en/zh-tw shell fences identical; no `/skills` text; `Bearer <token>` placeholders | parity output in `full-checks-final.txt`; `tests/test_rename_sweep.py` and `check_no_dev_paths.sh` in the same run | met |
| No Python block added to or removed from an executed page | `vv_skip_baseline.json` unchanged (full-checks output) | met |
| OQ entries mark each claim; every `path:line` resolves on the branch base | stage 6, delta review, fixes in `0842696` and `405831a` | met after fixes; the fixes after the delta review were not re-reviewed |
| pytest, ruff, mypy, dev-path guard, verify-project, docs build pass on the pushed commit | `full-checks-final.txt` | see that file; it names the commit |
| Frozen spec, `CONTEXT.md`, ADR-0004, ADR-0017 unchanged | out-of-scope path check in `full-checks-final.txt` | met |

Not covered: Windows and Linux, the PowerShell and cmd forms beyond reading, a real browser sending
C2's request, GitHub's rendering of the root quickstart, and a public tunnel.
