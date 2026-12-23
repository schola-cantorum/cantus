---
id: T-0061
title: Correct shipped documentation that is false or leads a reader into exposing a credential
epic: 0000-maintenance
status: done
blocked_by: []
lightweight_reason: Documentation text only (CHANGELOG, three site pages and their zh-tw mirrors, the root copy of the desktop quickstart, the 0.7.1 migration guide). No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
---

## Context

Epic 0002's close-out chain analysis found statements in shipped documentation that are false or that lead a
reader into exposing a credential. On 2026-12-23 the user decided to correct the text before 0.7.1
(「開 T-0061」), as relayed by the coordinating session. The behaviours stay as they are here.

Each behaviour was measured again for this ticket, on a wheel of `main` (`970c999`) and on 0.7.0 from PyPI. Raw
output and the scripts: `.proj.specs/0000-maintenance/reports/T-0061/`.

| # | Statement on `main` | Measured |
|---|---|---|
| 1 | CHANGELOG known issue: before running `cantus tui`, unset or correct the proxy settings; for `socks5://`, install `socksio` | With `HTTP_PROXY`, `http_proxy` or `ALL_PROXY` naming a working proxy, the token goes to it, for `http://127.0.0.1` too. `NO_PROXY=localhost` does not prevent that, `127.0.0.1` does; the entry must match the host in `--url`, and a lowercase `no_proxy` wins. With `socksio` installed the SOCKS proxy gets the token. So correcting the proxy, installing `socksio` or removing `NO_PROXY` can end the crash and start the leak. Unsetting every variable lets a macOS system proxy take effect (simulated, not set on the computer); `NO_PROXY=localhost,127.0.0.1` stops both, but does not stop the crash while a bad proxy variable is set. For `https://` the proxy did not get the token. The crash screen shows `--url`, a password in it included, measured without `--auth-mode`; the token with `--auth-mode`. A password in `--url` goes to the proxy or the `[::1]` listener without `--auth-mode`. `NO_PROXY=…` typed without `export` does nothing, and an inherited `no_proxy` beats `NO_PROXY`; `export` of both names works in bash and zsh. It shows a password in the proxy URL only when that URL is itself invalid (bad port, bad IP address), without `--auth-mode` too; with a SOCKS, `NO_PROXY` or certificate cause the password was not found in the output. Same on 0.7.0, except that `socksio` was run on `main` only |
| 2 | `tui.md`: "masks tokens internally, so no tab ever prints their plaintext value" | A server that sends the credential back gets it drawn, both modes: as `cantus_version` on both builds, in the `401` reason on `main` only. With a server that does not, no credential on any of the five tabs; nor, with a real `cantus serve`, any argument value, result or error text of its runs. A server that puts the credential in a trace summary or in `gated_routes` gets it drawn in Inspector and Permissions on both builds. So `tui.md:38`, `:52` and the quickstarts' "safe to inspect even on a tunnelled server" were too strong as well |
| 3 | `serve.md`: `curl http://localhost:8765` examples with a token | A listener on `[::1]`, same port, got the token and relayed the call (`200`). With `127.0.0.1` it got nothing. `cantus tui --url http://localhost` does the same, and the 0.7.1 guide offers it to readers with authentication on. `curl` also hands the token to `http_proxy` or `ALL_PROXY`, for `127.0.0.1` too. One user account, macOS |
| 4 | `serve.md` does not say what is skipped over HTTP | Only the body ran: no `validate_args`, `pre_hook` or `post_hook`. A wrong type reached the function (`200`); a missing or extra argument gave `500`. Through an `Agent` all three ran. Same on 0.7.0 |

| 5 | Desktop quickstart: the first command is `uv pip install …` | In an empty folder and a clean shell it exits 2, `No virtual environment found`. With `uv venv` it installs, but `cantus` and `python` are found only after activation. zsh and bash on macOS |
| 6 | Quickstart: `cantus-agent[serve]` will "wrap your agent behind a FastAPI HTTP endpoint" (close-out D-6) | `serve()` calls the Tool's `run` itself; no agent runs (read, and row 4) |
| 7 | `serve.md`: a web page "cannot run a tool" with auth off (D-7) | `/docs` answers `200` with no header against framing, `401` with auth on. The click itself was not run |
| 8 | 0.7.1 guide, advice for staying on 0.7.0 (D-9) | 0.7.0's import errors name `cantus[...]`, which is another project on PyPI (read) |

| 9 | Desktop quickstart, "to your first `Agent.run(...)` reply" with only `cantus-agent` installed | Step 5 stops with `ModuleNotFoundError: No module named 'openai'`. With `cantus-agent[openai]` it prints the answer (fake endpoint) |
| 10 | Nothing says that a program taking the port of a stopped server gets the credential (K4) | `cantus tui` kept polling and sent it 8 times in about 4 s; `curl` sent it too. Same on 0.7.0 |
| 11 | `serve.md`, own origins: a page of the student's own is not named (F3) | A page that echoes its input ran a Tool for a page on another port, auth `none`; escaped, or with `bearer`, it did not. Same on 0.7.0 |
| 12 | `serve.md` does not warn about `include_router` (F4) | With a plain outer application uvicorn did not start. With `app.state.channels` set there, or with lifespan off, it did, and the checks were gone: with lifespan off and auth `none`, a foreign `Host`, a foreign `Origin` and `text/plain` each ran the Tool; with `bearer`, `500`. `mount` kept the checks |

| 13 | `serve.md` does not say what `/events` returns (K8) | The events as stored: argument value `ARGVALUE-1` and result `RESULTVALUE-1` of an agent's run, without a credential when auth is `none` or `dashboard_requires_auth=false`. A Tool call over HTTP stored nothing. Same on 0.7.0 |
| 14 | Nothing says that `cantus tui` and `cantus serve` read the same variable (K5) | `CANTUS_SERVE_BEARER_TOKEN` went to a server that had nothing to do with it (`tui_cases.py`); `cantus/tui/client.py` names both variables |
| 15 | `tui.md:99`: a web page "cannot read `/introspection` or run a tool" (D-11) | as row 7 and row 11 |

## Deliverable

- `CHANGELOG.md` `[Unreleased]`: the crash entry corrected; a new known issue for the proxy and `[::1]`.
- `docs/site/tui.md` and mirror: the warning at line 89 (now with a short list), the claims at lines 38 and 52, that `cantus tui` and `cantus serve`
  read the same variables (K5, in that list), and the claim
  about web pages in the last paragraph.
- `docs/site/quickstart-desktop.md`, its mirror and `docs/quickstart-desktop.md`: the "safe to inspect"
  sentence, creating and activating a virtual environment before the first install, "from a clean `pip`", and what
  `serve()` offers; the `openai` extra in the first install, without which step 5 fails.
- `docs/site/protocols/serve.md` and mirror: `127.0.0.1` in the two examples with a token, in the no-token half of
  the first one, so one block names one host, and in the `/tools` and `/events` examples, to which a reader with
  auth on adds the header; a paragraph after the examples saying why; what runs over HTTP; that the dashboard
  endpoints need the credential with auth on; `127.0.0.1` for `/health` too; one sentence in the note on shared
  machines; what the Inspector shows; how a web page can
  still get around the checks with auth off; a program that takes the port; no `include_router`; that `GET /events`
  returns events as stored (K8).
- `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`, entry T1: the sentence on `--url`; the note for
  readers who stay on 0.7.0: which package to install.
- Not here, historical documents (coordinating session, 2026-12-23): the 0.5.0 guide (`MIGRATION_v0.4.7_to_v0.5.0.md:49`)
  and the 0.5.0 section of the CHANGELOG, which say the token is never leaked, and the 0.4.1 guide
  (`MIGRATION_v0.4.0_to_v0.4.1.md:52`, `:67`), whose two `curl` examples send a token to `localhost`. They record what was
  written for those releases. The 0.4.1 lines were changed in a42a653 and restored before the PR.
- Not here: the sentences on `/channels/` (T-0060), the channel pages, whose version floor (D-8) belongs in the release
  commit: `>=0.7.1` cannot be installed before the release (measured).

## Acceptance criteria

1. Each new sentence matches `measurements.txt`, or says it was not measured, or rests on reading the source, and then
   the table above or `stage6.md` says so (rows 6 and 8; `[::1]` with `api-key`).
2. No current page has a command, or advice on one, that sends a credential to `localhost`; the 0.4.1 guide is
   historical and keeps its two.
3. English and zh-tw say the same; `tests/docs` passes; `npm run docs:build` completes.
4. No file changes outside the ones above, this ticket and its reports directory.
5. Stage 8: the measurements repeated on a wheel of the ticket commit, and the changed pages read in a
   browser from the built site.

## 給使用者（zh-TW）

這張票只改文字，把文件裡不正確、或會讓人照做就洩漏 token 的幾句話改對，程式行為不變：

- 變更紀錄原本建議把 proxy 設定「改正」。實測後，proxy 一旦能用，`cantus tui` 就會把 token 送給它，連 `http://127.0.0.1` 也一樣。
  現在改成：取消有問題的 proxy 變數，並且設好 `NO_PROXY` 與 `no_proxy`，兩件都要做；這件事也另列為已知問題。0.7.0 也有同樣的行為。
- TUI 頁原本說任何分頁都不會印出 token。server 把 token 送回來時，畫面會顯示它。同一頁另外兩句，以及桌面版 quickstart 說觀測 tunnel 上的 server「很安全」的
  那一句，也一起改成量到的事實。
- serve 頁帶 token 的 `curl` 範例改用 `127.0.0.1`。用 `localhost` 時，在 `[::1]` 上監聽的別的程式會收到 token。`cantus tui` 也一樣，
  所以 0.7.1 遷移指南的那一句一起改。`curl` 同樣會把 token 送給 proxy，頁面也寫明了。
- serve 頁寫明：經由 HTTP 呼叫 tool 時，不檢查引數，也不執行 hook。

- 桌面版 quickstart 補上建立與啟用虛擬環境的步驟。原本照頁面從頭做，第一個安裝指令就會失敗。
- 收尾清單的另外三項：`serve()` 提供的是 tool，不是 agent；沒開 auth 時，網頁可以把 `/docs` 嵌進 iframe 誘導點擊；留在 0.7.0 的人
  看到安裝 `cantus[...]` 的提示時，要裝的是 `cantus-agent[...]`。
- quickstart 第一步改裝 `cantus-agent[openai]`，否則第 5 步會因為沒有 OpenAI SDK 而失敗。
- serve 頁另外寫明三件事：server 停止後佔用 port 的程式會收到 token；你自己的頁面若把輸入原樣輸出，別的網站就能執行你的 tool；
  不要用 `include_router` 取 `serve()` 的 router，檢查不會跟著過去。
- serve 頁寫明 `GET /events` 會照存進去的樣子回傳事件，包含引數值與結果值，沒有遮蔽（K8）。
- TUI 頁寫明 `cantus tui` 和 `cantus serve` 讀同一組環境變數，所以會把你的 server token 送到 `--url` 指定的任何位址（K5）。

範圍比你當初決定的大。原本是收尾找到的四項文字；其餘是主 session 在 2026-12-23 分批加入的，並表示已向你回報：TUI 頁與 quickstart 的
同類說法、dashboard 範例、虛擬環境步驟、收尾清單的 D-1 到 D-9 與 D-11、K4、K5、K8、自己寫的頁面、`include_router`。另外兩處是我多改的，
主 session 事後同意：quickstart 第一個安裝指令的 `[openai]`，以及 0.7.1 遷移指南 T1 的 `localhost`。

只讀了程式碼、沒有實跑的：`serve()` 不執行 agent、0.7.0 的安裝提示寫 `cantus[...]`、`api-key` 模式下 `[::1]` 的情形。誘導點擊 `/docs` 沒有實跑。

沒有實測的：Windows、Linux，以及不同使用者帳號之間的情形。macOS 的系統 proxy 是模擬的，沒有真的改電腦的設定。

## Comments

- Stage 1 (2026-12-23): the user's decision above, recorded instead of a new interview. One ticket, no split.
- Stage 4 (2026-12-23): `harness-challenger` ran `claude-opus-5-6` at `xhigh`, Claude Code 2.1.354, on the first
  draft of the texts. Verdict: conditional (「有條件」). It showed that the first draft still led to a leak (advice
  to unset the proxy variables; `curl` measured with a flag the examples lack; `localhost` in the 0.7.1 guide). Each
  was measured (`extra_cases.py`) and the texts rewritten. The report and the dispositions went to the coordinating
  session.
- Scope (2026-12-23): after the challenger's report the coordinating session added `tui.md:38` and `:52`, the three
  quickstart sentences and the two dashboard examples to this ticket, agreed to the change in the 0.7.1 guide, and
  asked epic 0005 to note the code side of the proxy (`trust_env`) in T-0054. Where that work goes is the user's
  decision, still open (close-out PR #107, decision 2).
- Scope (2026-12-23), second addition by the coordinating session: the virtual environment step, the note on shared
  machines, and the close-out list D-1 to D-9, of which D-6, D-7 and D-9 were still open.
- Scope (2026-12-23), third addition by the coordinating session: rows 10 to 12, and later rows 13 to 15.
  Row 9 came from the second delta review. The coordinating session says it reported all three additions to the user.
- D-8, for the release commit of 0.7.1 (agreed by the coordinating session, 2026-12-23): `line.md:8`, `telegram.md:8` and
  `discord.md:9` under `docs/site/channels/` and `docs/site/zh-tw/channels/`, both the words "0.7.0 or later" and the
  command's `>=0.7.0`, become 0.7.1; `google-chat.md:11` for consistency. Not before: `uv pip install --dry-run
  "cantus-agent[serve]>=0.7.1"` answers "only cantus-agent[serve]<=0.7.0 is available" today.
- The first install command of the quickstart is `"cantus-agent[openai]"`, because the walkthrough uses
  `openai/gpt-4o-mini` and `OPENAI_API_KEY`. This goes beyond what the coordinating session asked for; it agreed.
- Stage 5 (2026-12-23). No test code changes, so the table needs no approval (workflow.md, lightweight path); it is
  recorded here.

  | Kind | Seam | Test intent | Scope | Acceptance criterion | Boundary conditions |
  |---|---|---|---|---|---|
  | check (existing) | `tests/docs` | parity, page blocks, guide and release records | all pages | AC 3 | says nothing about whether prose is true |
  | check (existing) | `npm run docs:build` | the site builds | site | AC 3 | — |
  | check (one-off) | grep for a credential near a `localhost` command | none left | `docs/`, READMEs | AC 2 | prose advice is read by a reviewer |
  | check (one-off) | `git diff --name-only` against `main` | only the listed paths | branch | AC 4 | — |
  | P | each new sentence against `measurements.txt` | supported, or says it was not measured | changed text, both languages | AC 1, AC 3 | judged at stage 6 |

- Coverage report (2026-12-23).

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `tests/docs` | 509, after merging `main` | all pass | AC 3 | — |
  | site build | `npm run docs:build` | completes | AC 3 | — |
  | `localhost` | grep | no match outside the 0.4.1 guide | AC 2 | the 0.4.1 guide is historical |
  | paths | `git diff --name-only` | only the listed paths | AC 4 | — |
  | wording | two stage-6 axes and the delta reviews of every later fix | `reports/T-0061/stage6.md` | AC 1, AC 3 | Windows, Linux and separate user accounts were not measured |

- Left as they are, reported to the coordinating session: `tui.md:3` (its tone about a "misbehaving server"), and the
  `pip install` blocks at `tui.md:12` and `serve.md:20`, which do not work in an environment made by `uv venv`. Pasting the
  quickstart's activation block into an interactive `zsh -f` prints `command not found: #` for its comment lines, and
  activation still works; the page's older blocks are written the same way.
- Stage 6 (2026-12-23): two fresh `harness-reviewer` runs, Standards and Spec, on commit a42a653. No high-severity
  finding. Findings and dispositions: `reports/T-0061/stage6.md`. Stage 7 does not run: the diff has no workflow,
  dependency or guard-script change. Every later commit that changed a shipped page got a
  delta review, in the same file; two high findings: the quickstart's missing OpenAI SDK, fixed in 7a72c42, and, conditional,
  the TUI page not naming SOCKS proxies (on 6b4eead), fixed in 9a5907f. All runs were `claude-opus-5-6` at `high`.
- Stage 8 (2026-12-23): `reports/T-0061/stage8.txt`. The measurements repeated on a wheel of the branch in a fresh
  environment outside every checkout; the quickstart followed from an empty folder in zsh and bash, with a real install
  and a fake OpenAI endpoint; the changed pages read from the built site in a browser, at 0041de8 and,
  because later commits changed them, again at e2e2bcd. The code side of the proxy and
  the port is not decided: see the first scope entry.
- Merge of `main` 493a7c2 (T-0060, PR 109) on 2026-12-23: one conflict, in `serve.md` and its mirror, two neighbouring bullets. The
  middleware bullet is `main`'s and "An application of your own" is this branch's, both word for word, so no page text is new and
  no delta review ran. None of this ticket's statements is about the `/channels/` exemption. The measurements that touch the
  server were repeated on the merged code: `stage8.txt`, last part.
