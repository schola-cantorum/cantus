---
id: T-0077
title: The TUI keeps working when httpcore or anyio changes, and names what went wrong
epic: 0005-tui-availability
status: pending
blocked_by: []
pending_reason: Low findings of the release review of 0.7.2, which the user moved to tickets after the release (2026-12-27). They change runtime behaviour and, in part, the Python API, so they need a spec first, or the user's word that they go without one.
pending_evidence: cantus/tui/_tls.py:80-82, :127-133; cantus/tui/client.py:210; .proj.specs/_reports/release-v0.7.2-security.md, second table, the TUI rows
pending_on: 2026-12-27
revisit_when: The weekly run of T-0072, or another test, shows that a new httpcore or anyio breaks tests/tui.
---

## Context

T-0069 and T-0053 stand on private names of httpcore and anyio, within the versions the `tui` extra allows. What happens when one changes, read and not run:

- httpcore renames `_stream`: every request fails, over plain `http://` too, because the name is read for each connection (`_tls.py:82`).
- anyio calls `_call_sslobject_method` in another way: `TypeError` or `IndexError`, and the app ends with status 1 at the first `https://` request. T-0069 names only the other outcome, that TLS goes back to the event loop without a word.

In both cases no token leaks. Smaller points from the same review:

- After a TLS call that is still busy, Health says `down (server unreachable)`; the text that names the cause never reaches the screen. After a broken connection the Inspector says that there are no recorded steps. The page explains both.
- (Moved to epic `0006-token-recipient`.) `IntrospectionClient(auth_mode="Bearer")`, a value that does not exist, is taken without an error and sends no token.
- (Moved to epic `0006-token-recipient`.) A login in `--url` is sent in place of the token, and nothing says so.
- "Never more than one call that nobody waits for" holds for each client, not for the process.

## Deliverable

A change in those libraries costs `https://` at most and is said in one line; it does not end the app. The smaller points are settled one by one: repaired, documented or dropped.

## Acceptance criteria

To be written when the ticket is taken up. At least: `tests/tui` with an httpcore whose private name is gone, and an anyio that passes one more argument, end in a line and not in a crash; plain `http://` goes on working. The weekly run that notices such a change is T-0072's.

## 給使用者（zh-TW）

`cantus tui` 用到兩個套件沒有公開保證的內部名稱。套件改版時，TUI 可能連不上任何 server，或直接結束（token 不會外洩）。這張票讓它在這種情況下只影響 `https://`，並用一行說明原因；另外整理幾個小缺口，例如畫面沒有說出連線失敗的真正原因。

## Comments

- 2026-12-29: the committee postponed the rest, 5 to 0; the weekly run of T-0072 watches for a break (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D4). Two points move to epic `0006-token-recipient`: the `auth_mode` that does not exist, and the login in `--url`. The other small points wait with the rest.
