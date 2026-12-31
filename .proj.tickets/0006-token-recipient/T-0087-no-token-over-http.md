---
id: T-0087
title: A token does not go over http:// to another computer unless a flag allows it
epic: 0006-token-recipient
status: done
blocked_by: [T-0085, T-0086]
---

## Context

A token goes to any `http://` address, in clear, and to wherever the name leads (J3). A wrong `auth_mode` sends no token, and a login in the URL replaces the bearer token, both without a word (T-0077). `requirement.md`, D4, D5, D11, D12; ADR-0020.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

Who types `http://` for `https://` reads one line that says what to do, before anything is sent. A teacher who accepts the risk adds one flag:

```bash
cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http
```

An unknown `auth_mode` and a login beside a bearer token are errors that name the mistake.

## Acceptance criteria

- AC-03 (TR-20, TR-25, TR-26), AC-04 (TR-21 to TR-24, TR-27, TR-28, TR-60, TR-69).
- AC-11 (TR-61), AC-12 (TR-62), AC-13 (TR-63, TR-65), AC-17 (TR-66 to TR-68).
- Readings 5 (the text of PLAIN), 17 and 21 (the text of LOGIN, also in the harness).
- The pages: the flag with the command above, the lines PLAIN, LOGIN and SCHEME with their causes.

## Review findings carried

C2-7, V2-18, R2-7, R2-1 (P1).

## Stage 8

`j3-*`, `j6-*` and `t77-*`, and those of the tickets before, in the three environments. The cases about another computer run in the container only.

## 給使用者（zh-TW）

有 token 時，`cantus tui` 不再把它經由 `http://` 送到另一台電腦，而是用一行說明原因和做法，然後結束。

**老師在區網用 `http://` 看課堂 server 時，升級後要加一個旗標：**

`cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http`

加了旗標，同一個網路上的人仍可能看到 token。沒有 token、使用 `https://`，或 server 在自己的電腦上，都不受影響。

另外兩種錯誤會有明確訊息：驗證模式打錯，以及網址裡的帳號密碼與 bearer token 並用。

## Comments

- The user on class networks, 2026-12-29: 「A 有可能，但可以不要」. The refusal stays as specified (`ticket-rules.md`, section 1).
- T-0080 changes `cantus/cli.py` too, in other functions.
- Moved here by stage 7 of T-0086: C-02, `ws://localhost` with a token (`review/security-T-0086.md`).
- **Contract list** (for T-0089; items are those of section 4 of the matrix):
  1. A token is not sent over `http://` to another computer: refused when the client is made, before a lookup, a proxy setting or a connection. `--allow-token-over-http`, or `allow_token_over_http=True` for `IntrospectionClient`, `CantusTUI` and `run_tui`, allows it, for both modes and any such host. (Items 1 and 2.) A teacher writes `cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http`.
  2. Another computer is every host but `localhost` and the loopback addresses: also the computer's own address in the network, its own name, `0.0.0.0`, `localhost.`, `x.localhost`, `127.1`, `[::1%lo0]`. `127.0.0.1` is the way.
  3. With a token the scheme has to be `http` or `https`; `ws://`, `localhost:8765` and `192.168.1.20:8765` are refused, with the flag too. Without a token all is as before. (Item 4 or 5.)
  4. A user name or password in the URL beside a bearer token is refused, on every host and with the flag. Beside an API key both are sent, as before.
  5. An unknown `auth_mode` raises `ValueError` in Python (`"Bearer"`, `None`); before, no token was sent, without a word. `allow_token_over_http` has to be a `bool`, with or without a token.
  6. Who raises what: `IntrospectionClient` a `ValueError` with the text; `cantus tui` one line on stderr, status 1; `run_tui` the same line and `SystemExit(1)`; a `CantusTUI` that makes its own client status 1 and a report with the text. With `client=` nothing of it is looked at.
  7. The order when there are two mistakes: mode, permission, `timeout`, token, certificates, URL, scheme, login, `http://`, proxy settings. `poll_interval` first in `CantusTUI` and on the command, last in `run_tui`.
  8. `--a` is no longer short for `--auth-mode`: usage, status 2. `--allow` is taken for the new flag. (Item 11.)
  9. `http:/127.0.0.1:8765`, with one slash, is not refused: it has no host. The TUI starts and shows `down (server unreachable)`; nothing is sent.
- Test plan, stage 6 and stage 8: `reports/T-0087/`; stage 7: `review/security-T-0087.md`.
- **Stage 5 coverage report** (final):

  | Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
  |---|---|---|---|---|
  | `IntrospectionClient`, rows 1 to 11, 15, 17 | `tests/tui/test_no_token_over_http.py` (418) | every new line and branch of `client.py` runs with this file and `test_client.py`; 25 mutations | AC-03, AC-04, AC-11, AC-12, AC-13 | - |
  | `CantusTUI`, `run_tui`, the command, rows 7, 12 to 14 | the same file, `test_crash.py`, `test_cli_tui.py` | `cantus/tui/__init__.py` 97 %; 12 mutations | AC-04, AC-17 | `cantus tui` on Windows is not run |
  | the rule for this computer and the modes, rows 10, 21 | `test_this_machine.py` | 2 mutations | AC-11 | - |
  | no secret, row 20 | `test_no_secret.py` | 2 mutations | AC-06 | a tool that prints frames: point 7 below |
  | the pages, rows 16, 18 | `tests/docs/test_tui_page.py` | 4 mutations | AC-10 | the prose was judged in the reviews |
  | the harness, row 19 | `reports/probe/probe.py` | passes on the ticket build, fails on `2580608` | reading 21 | - |

  All tests, macOS, Python 3.13, side by side: 6326 passed, 12 skipped. The new file also with Python 3.10 and httpx 0.27.0. 45 mutations, 38 controls.
- **To name when the merge is asked for:**
  1. **A teacher who upgrades and watches a class server over `http://` with a token is refused until the flag is added.** The line names it.
  2. With the flag everyone on the way, a proxy included, can read the token, and who has it can run every tool of the server. (Accepted with #136; that the tools are included is said on the page now.)
  3. `http:/127.0.0.1:8765` looks like a server that is down. The page explains it; a line at the start would go beyond the spec.
  4. **New, measured:** on macOS a second program can take `127.0.0.1` with the same port although the server listens on `0.0.0.0`, and it then gets the token (two programs of one user; Linux refuses that, Windows was not tried). The line PLAIN sends people to `127.0.0.1`. It is the known risk of another program on `127.0.0.1`, but `--host 0.0.0.0`, the advice of the committee, does not end it there. The page says so.
  5. A program that passes an unknown `auth_mode` worked without a token until now and gets a `ValueError`.
  6. With the flag on, nothing on the screen says so; left in an alias it takes the protection away. The page advises against it.
  7. A tool that prints the variables of a Python frame can show a password in `http://user:12345`, the address without its `@` and host, when the client is refused. The command and the report of the app do not.
  8. The fixes had three reviews. One old test outside the plan changed (`tests/test_install_hints.py`), and one asserts another type than the plan says; both in `stage6.md`.
