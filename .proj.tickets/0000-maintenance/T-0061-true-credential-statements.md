---
id: T-0061
title: Correct shipped documentation that is false or leads a reader into exposing a credential
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Documentation text only (CHANGELOG, three site pages and their zh-tw mirrors, the root copy of the desktop quickstart, two migration guides). No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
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

## Deliverable

- `CHANGELOG.md` `[Unreleased]`: the crash entry corrected; a new known issue for the proxy and `[::1]`.
- `docs/site/tui.md` and mirror: the warning at line 89 (now with a short list), and the claims at lines 38 and 52.
- `docs/site/quickstart-desktop.md`, its mirror and `docs/quickstart-desktop.md`: the "safe to inspect" sentence only.
- `docs/site/protocols/serve.md` and mirror: `127.0.0.1` in the two examples with a token, in the no-token half of
  the first one, so one block names one host, and in the `/tools` and `/events` examples, to which a reader with
  auth on adds the header; a paragraph after the examples saying why; what runs over HTTP; that the dashboard
  endpoints need the credential with auth on.
- `docs/migrations/MIGRATION_v0.4.0_to_v0.4.1.md`: `127.0.0.1` in its two examples with a token. No other
  page has a `curl` to `localhost` that carries one.
- `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`, entry T1: the sentence on `--url`.
- Not here: the 0.5.0 guide (`MIGRATION_v0.4.7_to_v0.5.0.md:49`) and the 0.5.0 section of the CHANGELOG, which say the
  token is never leaked. They record what was written for that release (coordinating session, 2026-12-23).
- Not here: the note on shared machines in `serve.md` (T-0060 edits that list) and the channel pages
  (T-0048). The version floor of the channel pages is reported to the coordinating session.

## Acceptance criteria

1. Each new sentence matches `measurements.txt`, or says it was not measured.
2. No page has a command, or advice on one, that sends a credential to `localhost`.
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
- serve 頁帶 token 的 `curl` 範例改用 `127.0.0.1`。用 `localhost` 時，聽在 `[::1]` 的別的程式會收到 token。`cantus tui` 也一樣，
  所以 0.7.1 遷移指南的那一句一起改。`curl` 同樣會把 token 送給 proxy，頁面也寫明了。
- serve 頁寫明：經由 HTTP 呼叫 tool 時，不檢查引數，也不執行 hook。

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
  handed the code side of the proxy (`trust_env`, T-0054) to epic 0005.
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
  | `tests/docs` | 388 | all pass | AC 3 | — |
  | site build | `npm run docs:build` | completes | AC 3 | — |
  | `localhost` | grep | no match | AC 2 | — |
  | paths | `git diff --name-only` | only the listed paths | AC 4 | — |
  | wording | two stage-6 axes and a delta review | `reports/T-0061/stage6.md` | AC 1, AC 3 | Windows, Linux and separate user accounts were not measured |

- Stage 6 (2026-12-23): two fresh `harness-reviewer` runs, Standards and Spec, on commit a42a653. No high-severity
  finding. Findings and dispositions: `reports/T-0061/stage6.md`. Stage 7 does not run: the diff has no workflow,
  dependency or guard-script change.
