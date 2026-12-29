---
id: T-0076
title: Messages of cantus serve do not show the password of a proxy
epic: 0002-serve-hardening
status: review
blocked_by: []
---

## Context

T-0054 took the secrets out of what `cantus tui` prints. `cantus serve` was not looked at then. Gate 1 of release 0.7.2 found, and T-0075's session ran, with a made-up password on 0.7.1 and 0.7.2:

- `cantus serve` makes its HTTP client at every start, with a channel or without. When the address of a proxy in the environment is mistyped, the start fails with the library's traceback, which can hold the password from that address.
- A Discord connection error is logged with the library's text (`Discord Gateway unexpected error: …`), which can hold it too, at every retry.
- With a SOCKS proxy in the environment and no `socksio`, `cantus serve` does not start at all, channels or not. No secret in it, but a long traceback for a missing package.

Whoever reads the terminal, a shared log or a screenshot sees it. Nobody outside can cause it.

The epic is closed. The ticket sits here because this epic's spec covers the server and `0000-maintenance` cannot hold a runtime change.

## Deliverable

`cantus serve` says in one line which setting is wrong, and shows no secret: not at a failed start, and not in the log of a channel. The other messages of the server and the channels are read for the same fault, their own tokens included. The model is T-0054: fixed texts, addresses with the login masked, the type of an error in place of its text.

## Acceptance criteria

Made-up secrets, different for each run, on the lowest and the newest supported Python, with the oldest and the newest `websockets` the extra allows:

- **A1** A start that fails because of a proxy setting or the certificates prints one line with `cantus serve`, which names the settings, and no secret; status 1. An application run by uvicorn itself has the same text at the end of its traceback, and no secret.
- **A2** No secret in the log of a channel, at the first try or at a retry.
- **A3** No token of a channel in what cantus raises, or in the log at INFO and above.
- **A4** What works works as before: a right proxy address with a login, tokens that can be sent, the retries of the Discord bot.
- **A5** The pages quote the lines and give their common causes; the known issue of 0.7.2 is not carried on to the next version.

## 給使用者（zh-TW）

電腦上的 proxy 網址寫錯時，`cantus serve` 啟動失敗，或 Discord 連線出錯，印出的訊息可能含有網址裡的密碼。0.7.2 先列為已知問題；這張票讓 `cantus serve` 改成用一行說明哪個設定有錯，而且不印出密碼。

## Comments

- Question and answer for 0.7.2: T-0075, "Decisions of the user".
- 2026-12-29: the committee wants it before epic 0003, 4 to 1 (Sonnet: later) (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D3).
- 2026-12-29, **no spec and no stage 3 for this ticket, the reviews stay: the user's decision,** reported by the coordinating session. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 6 of the table above it: 「修 proxy 密碼外洩（T-0076）不寫 spec，審查照做」. Answer: 「核准合入，九題都照建議」.
- 2026-12-29: taken up. What today's code prints, the design and the rows: `reports/T-0076/test-plan.md`. Found beside the three points above: the tokens of LINE and Discord in the error of `send()`, Telegram's in httpx's log at INFO (also a row of T-0078), the whole address of a proxy in a line of gRPC with Google Chat, and part of a proxy's password in an error of Google Chat's `send()`.
- 2026-12-29: the test plan is settled, and the user decided what is visible: `reports/T-0076/test-plan.md`, at its top.
- 2026-12-29, stages 5 to 8: `reports/T-0076/coverage-report.md`, `stage6.md`, `stage8/README.md` and `review/security-T-0076.md`. Contract items are listed at the end of the test plan, for the migration guide of 0.7.3.
- The folder that had two failures on a loaded computer was run again on `165fccb`: `tests/serve/channels` 386 passed, 5 skipped; `tests/cli`, `tests/docs`, `tests/env`, `tests/legacy` and the rest of `tests/serve` 2366 passed, 2 skipped.
- Costs and risks for the user at the merge: every start of `cantus serve` looks at the settings first, 5 ms, 20 ms with three proxies; causes of a Discord error are harder to find; Google Chat connects without a proxy whose host or port is wrong, or whose address has a `?` or `#`, where it failed or used it before; at `DEBUG` the libraries still log tokens.
- Points of T-0078 for the coordinating session: its Telegram row is repaired here. For its list: a service account's JSON given as a path is quoted by Python's error, and `httpx` errors of Telegram carry the address in `.request`.
