---
id: T-0054
title: No crash prints the token, and a failure exits with a failing status
epic: 0005-tui-availability
status: done
blocked_by: [T-0052, T-0042]
---

## Context

User story 7 and AC-14: Textual prints local variables when the app crashes, and the HTTP library's frames
hold the auth header. Two ways to see it today: a token with a non-ASCII character, and
`ALL_PROXY=socks5://…` without the package it needs. Both end with exit status 0. This corrects C8 of
T-0041's security review. T-0042 is a blocker because it changes the CLI module, which this ticket also
changes. Shared rules: `.proj.specs/0005-tui-availability/ticket-rules.md`.

## Deliverable

Whatever makes `cantus tui` fail, neither the token nor the password in a proxy's address is on the screen, and
the exit status is 1; a token that cannot be sent gets one clear line instead of a traceback.

## Acceptance criteria

- TR-56, TR-82, TR-83 and traceability 2.4. AC-14 is complete with TR-55 of T-0049.
- **Building the client** is one more point at which a crash must not show the token: a SOCKS proxy without
  its package, and a proxy scheme that is not supported (C2-1, R2-2).
- Each of the points of TR-56 has a control that does print the token, or the row says why there is none
  (V2-14). The search for a token uses its printable part, so that an escaped newline does not hide it
  (V2-13).
- The token is checked only for the auth mode in use, and not when a client is injected (C2-11). A leading
  space is accepted for `bearer`, where it can be sent; every token that cannot be sent is refused (K2-9).
- `main()` returns 1 for `tui` as its docstring says, instead of letting `SystemExit` out (K2-2). `run_tui`
  behaves as in traceability 2.4.
- A user name and password in `--url` are masked wherever the client shows its URL (R2-6).
- **The user name and password in a proxy's address are never shown** (added by the user on 2026-12-23, see Comments):
  not in a crash, not in a message, for a proxy from any of the environment's variables, with auth `none`, `bearer`
  and `api-key`. The search covers the password as written, percent-decoded, and inside the base64 of a
  `Proxy-Authorization` header. A control on the code before the change does show it.
- The TUI page and its mirror show the new message and the exit status (C2-14).
- If T-0049 landed first, TR-56 and TR-83 cover crashes from its background work too; if not, T-0049 runs them
  again as guards.

## Review findings carried

C2-1, R2-2 (P1); C2-11, C2-14 (part), V2-13, V2-14, K2-2, K2-9, R2-6 (P2).

## Stage 8

`bad-token` (TR-85), and a new scenario: a real crash through `ALL_PROXY=socks5://…` with a valid token shows no
token and ends with status 1. `control`.

`proxy-password` (added on 2026-12-23): `HTTP_PROXY=http://student:<dummy password>@127.0.0.1:abc`, once with auth `none` and once
with `bearer`: the password is 0 times in the whole output, and the status is 1. The password is made for the run.

## 給使用者（zh-TW）

現在 `cantus tui` 當掉時可能把你的 token 印在畫面上，結束狀態還是 0（代表成功）。例如 token 誤貼了中文，或設了 SOCKS
proxy 但少裝套件。proxy 網址裡的密碼也可能被印出來，沒有用 token 也一樣。做完後，無法使用的 token 會顯示一行清楚的
說明；不論怎麼當掉都不會印出 token 或 proxy 的密碼，結束狀態是 1。要等
T-0042 先完成，因為兩張票會改同一個檔案。

## Comments

- 2026-12-23, from the coordinating session, which ran it for T-0042 in a pty with a throwaway token (wheel of `818014f`, part of it also on 0.7.0 from
  PyPI; the raw output is local, in `.scratch/t0042/tui-token/` of the worktree `recursing-ellis-ddeba6`). `cantus tui` crashes at its start, shows the token and
  exits with status 0 when:
  - the token holds a character that is not ASCII;
  - `ALL_PROXY`, `HTTP_PROXY`, `HTTPS_PROXY` or `https_proxy` is `socks5://…` without the package `socksio`;
  - `ALL_PROXY` is `socks4://…`, also with `socksio`;
  - **`SSL_CERT_FILE` names a file that does not exist** (not in this ticket before).

  All are exceptions while the HTTP client is built. So the fix and its tests cover **any exception from building the client**, not a list of causes, and
  stage 8 gets two more scenarios: `ALL_PROXY=socks4://…` and a missing `SSL_CERT_FILE`. The CHANGELOG of 0.7.1 lists them as known issues.
  T-0052 moves the loading of the certificates before the headers are made (read, not run), so the last one may no longer show the token there: run it again
  on that base before a control is written for it.
- 2026-12-23, **a server can make the credential appear**, found by the coordinating session for T-0042 (wheel of `b95ddbb` and 0.7.0 from PyPI) and run
  again here on the builds of T-0052 (`fab80ee`) and T-0056 (`bda3e0e`): with `--auth-mode api-key`, an answer that redirects to `//xn--a/` ends `cantus tui` with status 0
  and the API key is once in the crash output. With `bearer` it is not, and neither mode shows it for `about:blank`. Checked: the text of `httpx.Headers`
  masks `Authorization`, but prints `X-API-Key`; a frame that holds the request's headers does the rest. So:
  - every row and stage-8 scenario about "no token" runs with **`bearer` and `api-key`**, and counts the real value in the whole output, 0 times;
    a run with `bearer` alone proves nothing for `api-key`;
  - the fix covers **any exception during a request**, not only while the client is built: what leaves `cantus/tui/client.py` holds no frame with headers. The
    comment above on building the client is one part of it;
  - stage 8 gets `//xn--a/` with `api-key` as a scenario as well.
- Checked in T-0052's records: `review/security-T-0052.md` does not conclude that a crash never shows the token; it leaves that to this ticket. Its test that the
  client keeps no token covers both modes. The outside check of pull request 100 that found no token while connecting, sending, reading and decoding used
  `Authorization: Bearer` in the output it quotes, so it does not speak for `api-key`.
- 2026-12-23, from T-0042's last check in a pty; each showed the token and ended with status 0: `NO_PROXY=localhost,fe80::/10`;
  `HTTP_PROXY=http://127.0.0.1:abc`; `SSL_CERT_FILE` that names a file which exists but holds no certificate. Read, not run: on Windows a SOCKS proxy of the
  system reaches httpx from the registry as `socks4://`.
- **The TUI page, to undo here:** T-0042 adds a clause to the sentence "`cantus tui` masks tokens internally, so no tab ever prints their plaintext value" on both
  pages, which points at the known issue in the CHANGELOG of 0.7.1 (a crash can show the credential). When this ticket has fixed it, take the clause out and make the
  sentence one that is true, for both auth modes and for a crash as well.
- 2026-12-23, **a mistyped address shows the credential**, the way a student meets most easily (T-0042, in a pty): `--url http://192.168.1.500:8765`, no valid IP address, and
  `--url http://localhost:abc`, a port that is no number, show it twice and end with status 0, with `bearer` and with `api-key`; with `bearer` on 0.7.0 from PyPI too. The
  exception is `httpx.InvalidURL` while the client is built. Controls: `http://127.0.0.1:9`, `localhost:8765` and `htp://localhost:8765` do not crash, 0 times;
  `http://127.0.0.1:99999` ends with `OverflowError`, 0 times.
  - **Stage 8 runs these two addresses first**, each with both modes. The user should get one clear line that names `--url`, not a traceback, as for an unusable token.
- Schedule, as the coordinating session reports the user's decision of 2026-12-23: the fix for credentials in a crash, the redirect with `api-key` included, stays after 0.7.1.
- 2026-12-23, **the credential goes to a proxy, for a server on this machine too.** Measured for epic 0002's close-out and T-0061 (its evidence: `close-out/processes-main.txt` and
  `processes-v0.7.0.txt` in that epic's reports), and the first point run again here on the code of T-0053:
  - with `HTTP_PROXY` set, a request to `--url http://127.0.0.1:…` goes to the proxy with the token, for `bearer` and `api-key`; `NO_PROXY=localhost` does not stop it,
    `NO_PROXY=127.0.0.1` does;
  - not run again here: with `--url http://localhost:…` another process that holds the same port on `[::1]` receives the token (a shared computer); a crash also
    shows the password in the address of a proxy, with auth `none` too.
  - **A decision for the user, when this ticket is designed,** because it is contract surface: does the TUI use the environment's proxy for a loopback address at all; does it
    use one for any address (`trust_env`); is `localhost` asked as `127.0.0.1`. Put the choices and what each breaks (a classroom behind a proxy) in front of them.
- T-0061 changes three sentences about credentials on the TUI page and its mirror. It comes before the clean-up of that page noted above: read the page again then.
- 2026-12-23, **the scope is wider by a decision of the user: the password in a proxy's address.** They made it in the coordinating session, which reports it (chain K6 of epic 0002's close-out). Asked:
  「3. K6 剩下的部分（當掉畫面印出 proxy 網址裡的密碼）：擴大 T-0054 處理。三項都照建議嗎？」 Answer: 「三項都照建議」. T-0059 records the decision too.
  - Run again here, on 0.7.1's TUI code (`e4d6957`) and on T-0053's (`d8f930d`), auth `none`, a dummy password: with a proxy address whose port is no number the password is ten times in the output, and the status is 0.
    `socks5://` without `socksio`, `socks4://`, and a good proxy with a mistyped `--url` crash as well, with the password 0 times. So those are no controls for this criterion.
  - The frozen spec stays as it is: AC-14 speaks of the token only, and this goes further without contradicting it. There is no approved test plan yet; the plan of this ticket gets the rows.
  - It is apart from the open question above, whether the TUI uses the environment's proxy at all. Schedule and order do not change.
- 2026-12-24, from T-0049's security review (C2): requests run in Textual workers now, so a crash prints other frames than before: `Worker._run` with its local variables, among them the exception itself with its full `repr`. The `repr` of a `UnicodeEncodeError` holds the whole header value. So clearing the frames of
  httpx is not enough: **no exception that carries the credential may leave `client.py`.** Read, not run; no way for a server to cause it was found.
- 2026-12-25, **the user's decision on the design choices**, reported by the coordinating session. Question: 「兩項都照建議嗎？也就是 T-0054 不改 proxy 與 `localhost`，只記下方向留給之後的 epic，並採用上面的訊息和遮蔽方式。」 Answer: 「兩項都照建議」. This answers the comment of 2026-12-23 above that asks for a decision when the ticket is designed.
  - **Nothing changes about where the credential goes.** Directions for the later epic (OQ-027): an address on this machine is always asked directly; other addresses stay as they are; `localhost` tries `127.0.0.1` first and then `[::1]`. The cost was named: the next release still sends the token to a proxy, and the TUI page says so and how to avoid it.
  - **Four messages,** each one line on stderr after `cantus tui: error: `, status 1, without repeating what was typed:
    `CANTUS_SERVE_BEARER_TOKEN holds a character that cannot be sent in an HTTP header` (the spec's; the variable of the mode in use);
    `--url is not an address that can be used; check the host and the port`;
    `the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system`;
    `the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR`.
  - A user name and password in `--url` are shown as `***`, as in `http://***@127.0.0.1:8765`. Any other crash keeps Textual's traceback, without the token and the password of a proxy, with status 1.
  - So `ALL_PROXY=socks5://…` without its package, which the stage-8 section calls a real crash, ends with a line and no traceback.
- 2026-12-25, measured for the test plan: `trust_env` of httpx's client has no effect on `SSL_CERT_FILE` here, because the TUI loads the certificates itself; and httpx 0.27.0 and 0.29.0 do not read `.netrc` for it.
- 2026-12-25, **the test plan is settled** (`reports/T-0054/test-plan.md`, at `0ac0362`) by the coordinating session under the user's delegation (「可以，之後也照表」, extended by 「三項都照建議」). The user has not read it.
- 2026-12-25, **two departures from the spec and one addition, approved by the user,** reported by the coordinating session. Question: 「1. 沒料到的當掉，只顯示錯誤類型和程式位置，不顯示原文。2. 其他不能用的網址，也顯示 `--url` 那一行說明。3. 修改那一個和 spec 衝突的既有測試。都同意的話，回「都照建議」就可以」 Answer: 「都照建議」.
  Shown with it: for 1, that causes are harder to find, with a proxy's port 99999 as the example (`OverflowError` stays, "port must be 0-65535" goes); for 2, a port out of range and the host `xn--a`; for 3, `test_a_token_that_becomes_unusable_is_not_taken_for_something_else`, its expected type and text only. Nothing else is covered.
- 2026-12-26, **one more existing test changes, approved by the user,** reported by the coordinating session. Question (2026-12-25): 「要照 A，核准改 `tests/test_install_hints.py` 的 `test_cantus_tui_runs_with_only_the_tui_extra` 嗎？」 Answer (2026-12-26): 「核准改測試」.
  Shown with it: an internal function returns the status, no signal is caught; in the test only the replaced function changes, and its stand-in returns a status; the two assertions stay: the command succeeds, and the URL arrives. Nothing else is covered. Why: ADR-0002, see the plan's departure 3.
- **Contract items for T-0057** (ticket-rules, section 2):
  - `IntrospectionClient(...)` and its calls: an exception has the type it had, or the nearest base type that can be made again, and a fixed text or its type and places; no message of the library, no `__cause__`, and no attributes such as `errno`, `filename`, `name` or `request`. A group stays a group, with members treated the same. `UnicodeEncodeError` for the token is `ValueError` now.
  - Tokens refused at once. Most could not be sent before either: with a space at the end the TUI used to say `unreachable`. New is the refusal of a tab or another control character inside.
  - `FetchResult.error` for a wrong scheme has a fixed text. It is for callers of the client; the TUI does not show it.
  - Refused by the constructor, where the first request failed or ended the app: a port out of range (`httpx.InvalidURL`), a host such as `xn--a` (a `ValueError`).
  - `repr` of the client masks user name and password. An `@` in a path or query is masked as well, and the host it then shows can be wrong.
  - **`cantus tui` and `run_tui` print one line on stderr and do not start** when the token, the URL, the proxy settings or the certificates cannot be used. The four texts are in the ticket's Comments. For the certificates that is `SSL_CERT_FILE` only: a mistake in `SSL_CERT_DIR` gets no line, although the text names it.
  - `run_tui` raises `SystemExit(1)` after such a line and after a crash; `cantus tui` has status 1 and `main()` returns 1. Before, 0. It still returns `None` when the user leaves.
  - `run_tui` makes the client itself and hands it to `CantusTUI`. The CLI no longer calls `cantus.tui.run_tui`, but an internal function that does the same.
  - A SOCKS proxy that breaks off still ends the TUI with a traceback, now with status 1. The CHANGELOG's known issue says that installing `socksio` avoids the crash; that is true of the start only.
  - When not even the type of a failure can be told, a `RuntimeError` with a fixed text leaves the client.
  - The report of a crash no longer has the message of the library, nor the first answer of a refresh while the second one is awaited.
- **Stage 5 coverage report**, on `283b78b`, the last commit with a shipped file. It should have been there before stage 6 (`stage6.md`, S-5).

  | Seam | Tests | Measured | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | the exception that leaves the client, rows 1 to 4c, 6 to 11b | `tests/tui/test_no_secret.py`, 497 cases | with the three other files of the client: 99 % of `client.py` with branches. 73 mutations and a clean control, `reports/T-0054/mutations.txt`, each caught | AC-14; TR-56, TR-82; C2-1, R2-2, C2-11, V2-13, V2-14, K2-9, R2-6 | the fixed `RuntimeError` inside the replacement: no type was found that gets there |
  | the app, `run_tui` and `main()` in processes of their own, rows 5, 6c, 12 to 15 | `tests/tui/test_crash.py`, 66 cases, with the control of TR-56 | not measured, other processes; their mutations are in the same list | AC-14; TR-55, TR-56, TR-83; K2-2 | Windows |
  | the CLI's arguments, after the check of the pull request | `test_the_interval_and_the_client_reach_the_app` | three mutations | - | that `on_mount` uses the client it was given is held by the other tests |
  | pages, rows 17 to 19 | `tests/docs/test_tui_page.py`; the prose was judged in the reviews | one mutation | C2-14 | - |
  | T-0055's two gaps, rows 20 and 21 | `tests/tui/test_inspector.py` | one mutation each; the drag also on Textual 8.0.0 | - | Textual 8.2.5 to 8.2.7 |
  | full suite | 4830 passed, 4 skipped, Python 3.13, macOS | - | - | - |
  | Python 3.10 with httpx 0.27.0 | the files of the client, `test_crash.py`, `test_background.py`, `test_inspector.py`, `test_cli_tui.py`, `test_install_hints.py`: 1198 passed, 44 skipped (eager tasks need 3.12) | - | - | - |

  Red before green: `reports/T-0054/red-green.txt`. Rows 6 and 6b were taken before the end of slice 1. Rows 3d, 4, 6c, 7b, 7c, 9c, 11b, 14, 16 and 20 are guards. Row 16: T-0049's tests are part of the full suite; its own mutations were not run again.
- Stage 6: `reports/T-0054/stage6.md`, with six reviews of what changed after it. Stage 7: `review/security-T-0054.md`. No finding is open.
- **Stage 8,** on the wheel of `c1b6cd8` (`reports/T-0054/stage8/`), in tmux on one Mac. **`cantus/` on this branch differs from that wheel in two docstrings and one comment only** (`git diff c1b6cd8 -- cantus`), so stage 8 was not run again. The coordinating session ran its own wheel of `3daa0be`: 47 of 47.
  - Python 3.13, httpx 0.29.0: all 47 scenarios pass, `bad-token`, the thirteen new ones and `control` among them. The slowest digit key took 0.54 s. `label` was not run.
  - The new ones: each start that cannot succeed says its line; a proxy's port 99999 ends in a crash that nobody made, with `OverflowError`. Token, user name and password: 0 times, in `bearer`, `api-key` and `none`; status 1.
  - Python 3.10, httpx 0.27.0: 20 scenarios pass. With `socksio`: `socks-crash` passes.
  - The same on the wheel of `945850b`: `bad-token`, the thirteen and `socks-crash` fail; they print the secrets where the plan's table of controls says so, and the status is 0. `redirect` passes there too, T-0053 repaired it.
  - `keys.py` was not run: this ticket does not touch how panes are drawn.
- **Seen, not of this ticket:** `tests/cli/test_auth_mode_mapping.py::test_bearer_kebab_maps_to_bearer_enum` fails when `tests/serve` runs before `tests/cli`, on `945850b` as well. A comment in `tests/test_internal_paths_silent.py:388` names `run_tui`, which the CLI no longer calls.

- **Merged on 2026-12-26** as `1d5e8e4`, by squash, https://github.com/schola-cantorum/cantus/pull/120; same tree as its head `799cbdc`, 10 of 10 checks green before the merge. The user approved that merge in the coordinating session. Question: 「要核准把 T-0054 的 PR（120 號，版本 `799cbdc`）合入 main 嗎？」 Answer: 「核准合入」. It covers that merge only.
- 2026-12-27, **the user accepts** that `bearer` takes a token with a space at its start, against the traceability's definition of an unusable token (K2-9). Asked with four others at the close-out of the epic: Question: 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with a recommendation, a reason and what happens without a decision. Answer: 「都照建議」 (2026-12-27, in the close-out's session). The row said only 「五件由 session 決定、沒單獨問過使用者的事（列在報告）」; this item was named in the evidence report alone.
