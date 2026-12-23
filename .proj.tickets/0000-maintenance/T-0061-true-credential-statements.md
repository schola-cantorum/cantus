---
id: T-0061
title: Correct shipped documentation that is false or leads a reader into exposing a credential
epic: 0000-maintenance
status: review
blocked_by: []
lightweight_reason: Documentation text only (CHANGELOG, two site pages and their zh-tw mirrors, two migration guides). No change to cantus/ runtime behaviour or public API, and no workflow, dependency, guard-script or test change, so stage 7 does not run either.
---

## Context

Epic 0002's close-out chain analysis found statements in shipped documentation that are false or that lead a
reader into exposing a credential. On 2026-12-23 the user decided to correct the text before 0.7.1
(「開 T-0061」), as relayed by the coordinating session. The behaviours stay as they are here.

Each behaviour was measured again for this ticket, on a wheel of `main` (`970c999`) and on 0.7.0 from PyPI. Raw
output and the scripts: `.proj.specs/0000-maintenance/reports/T-0061/`.

| # | Statement on `main` | Measured |
|---|---|---|
| 1 | CHANGELOG known issue: before running `cantus tui`, unset or correct the proxy settings; for `socks5://`, install `socksio` | With `HTTP_PROXY`, `http_proxy` or `ALL_PROXY` naming a working proxy, the token goes to it, for `http://127.0.0.1` too. `NO_PROXY=localhost` does not prevent that, `127.0.0.1` does; the entry must match the host in `--url`, and a lowercase `no_proxy` wins. With `socksio` installed the SOCKS proxy gets the token. So correcting the proxy, installing `socksio` or removing `NO_PROXY` can end the crash and start the leak. Unsetting every variable lets a macOS system proxy take effect (simulated, not set on the computer); `NO_PROXY=localhost,127.0.0.1` stops both, but does not stop the crash while a bad proxy variable is set. For `https://` the proxy did not get the token. The crash screen shows `--url`, a password in it included, in every mode, and the token with `--auth-mode`. It shows a password in the proxy URL only when that URL is itself invalid (bad port, bad IP address), without `--auth-mode` too; with a SOCKS, `NO_PROXY` or certificate cause the password was not found in the output. Same on 0.7.0, except that `socksio` was run on `main` only |
| 2 | `tui.md`: "masks tokens internally, so no tab ever prints their plaintext value" | A server that sends the credential back gets it drawn, both modes: as `cantus_version` on both builds, in the `401` reason on `main` only. With a server that does not, no credential on any of the five tabs; that server sent empty lists, so for full tabs this rests on reading the code |
| 3 | `serve.md`: `curl http://localhost:8765` examples with a token | A listener on `[::1]`, same port, got the token and relayed the call (`200`). With `127.0.0.1` it got nothing. `cantus tui --url http://localhost` does the same, and the 0.7.1 guide offers it to readers with authentication on. `curl` also hands the token to `http_proxy` or `ALL_PROXY`, for `127.0.0.1` too. One user account, macOS |
| 4 | `serve.md` does not say what is skipped over HTTP | Only the body ran: no `validate_args`, `pre_hook` or `post_hook`. A wrong type reached the function (`200`); a missing or extra argument gave `500`. Through an `Agent` all three ran. Same on 0.7.0 |

## Deliverable

- `CHANGELOG.md` `[Unreleased]`: the crash entry corrected; a new known issue for the proxy and `[::1]`.
- `docs/site/tui.md` and mirror: that one sentence.
- `docs/site/protocols/serve.md` and mirror: `127.0.0.1` in the two examples with a token and in the
  no-token half of the first one, so one block names one host; a paragraph after the examples saying why; a
  paragraph after the description of the tool routes saying what runs over HTTP.
- `docs/migrations/MIGRATION_v0.4.0_to_v0.4.1.md`: `127.0.0.1` in its two examples with a token. No other
  page has a `curl` to `localhost` that carries one.
- `docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`, entry T1: the sentence on `--url`.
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
  現在改成取消 proxy 變數或設好 `NO_PROXY`，並把這件事另列為已知問題。0.7.0 也有同樣的行為。
- TUI 頁原本說任何分頁都不會印出 token。server 把 token 送回來時，畫面會顯示它。
- serve 頁帶 token 的 `curl` 範例改用 `127.0.0.1`。用 `localhost` 時，聽在 `[::1]` 的別的程式會收到 token。`cantus tui` 也一樣，
  所以 0.7.1 遷移指南的那一句一起改。`curl` 同樣會把 token 送給 proxy，頁面也寫明了。
- serve 頁寫明：經由 HTTP 呼叫 tool 時，不檢查引數，也不執行 hook。

沒有實測的：Windows、Linux，以及不同使用者帳號之間的情形。macOS 的系統 proxy 是模擬的，沒有真的改電腦的設定。

## Comments

- Stage 1 (2026-12-23): the user's decision above, recorded instead of a new interview. One ticket, no split.
- Stage 5 (2026-12-23): no test code changes, so there is no test plan to approve (workflow.md, lightweight
  path). Checks run instead: `tests/docs` (parity, page and release-record tests), `npm run docs:build`, a grep
  for AC 2, and the measurement scripts. The new sentences are prose, judged at stage 6 against `measurements.txt`.
- Stage 4 (2026-12-23): `harness-challenger` ran `claude-opus-5-6` at `xhigh`, Claude Code 2.1.354, on the first
  draft of the texts. Verdict: conditional (「有條件」). It showed that the first draft still led to a leak (advice
  to unset the proxy variables; `curl` measured with a flag the examples lack; `localhost` in the 0.7.1 guide). Each
  was measured (`extra_cases.py`) and the texts rewritten. The report and the dispositions went to the coordinating
  session.
- Known, not changed here (reported to the coordinating session): `tui.md:38` and `:52`, the quickstarts' "safe to
  inspect even on a tunnelled server", the 0.5.0 guide `:49` and the 0.5.0 CHANGELOG entry make the same kind of
  claim as item 2; `serve.md`'s `localhost` examples without a credential get `401` with auth on. No ticket or open
  question tracks a code fix for the proxy.
