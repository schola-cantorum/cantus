---
id: T-0076
title: Messages of cantus serve do not show the password of a proxy
epic: 0002-serve-hardening
status: pending
blocked_by: []
pending_reason: The user decided on 2026-12-27 that 0.7.2 lists this as a known issue and that a ticket follows after the release. It changes runtime behaviour, so it needs a spec of its own first, or the user's word that it goes without one, as for T-0066 and T-0067. That word is still open (2026-12-29).
pending_evidence: cantus/serve/app.py:185, cantus/serve/channels/_realtime.py:254; CHANGELOG.md, known issues of 0.7.2; .proj.specs/_reports/release-v0.7.2-security.md
pending_on: 2026-12-27
revisit_when: The user says whether it goes without a spec. The committee wants it done before epic 0003, for 0.7.3.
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

To be written when the ticket is taken up. At least: made-up secrets, different for each run, appear in no output of a real `cantus serve`, on the lowest and the newest supported Python, and with the oldest and the newest `websockets` the extra allows; a right proxy address works as before; the known issue leaves the CHANGELOG's next section and both serve pages.

## 給使用者（zh-TW）

電腦上的 proxy 網址寫錯時，`cantus serve` 啟動失敗，或 Discord 連線出錯，印出的訊息可能含有網址裡的密碼。0.7.2 先列為已知問題；這張票讓 `cantus serve` 改成用一行說明哪個設定有錯，而且不印出密碼。

## Comments

- Question and answer for 0.7.2: T-0075, "Decisions of the user".
- 2026-12-29: the committee wants it before epic 0003, 4 to 1 (Sonnet: later) (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D3). It did not decide whether a spec is needed: that stays with the user.
