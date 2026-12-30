---
id: T-0088
title: A token that a server sends back is shown as ***
epic: 0006-token-recipient
status: processing
blocked_by: [T-0085, T-0087]
---

## Context

A server that repeats the token gets it drawn on every tab, in the reason of a `401` and in a crash report (K7, J7, J8). `requirement.md`, D8 to D10.

Read `.proj.specs/0006-token-recipient/ticket-rules.md` first; the numbers of readings below are its section 2.

## Deliverable

On the screen that a teacher projects, and in a crash report that a student shares, the complete token of at least 8 characters is `***`. The dashboard works as before: it asks for the right run and marks the right tool. A server cannot slow the keys down with it.

## Acceptance criteria

- AC-07 (TR-40 to TR-44, TR-59), AC-08 (TR-46, TR-47, TR-52), AC-09 (TR-48 to TR-50).
- AC-06: its third control and "masked" in TR-55, which completes it.
- Readings 6 to 12 and 15. Reading 7 is tested by counting characters, with both kinds of value.
- The pages: what is masked and what is not, the advice to use a random token, and that `FetchResult.data` is not masked.
- From stage 7 of T-0085: a very long message does not keep a crash report from being drawn quickly; it is cut after masking and escaping (Comments).

## Review findings carried

V2-2 (P1), V2-4 (P1), C2-8, C2-9, C2-13 (`detail`, `FetchResult.data`), V2-14, V2-15, V2-19 (`SyntaxError`), R2-2 (P1, the masking), R2-3, R2-10, R2-12, R2-1 (P1).

## Stage 8

Every `k7-*`, and those of the tickets before, in the three environments.

## 給使用者（zh-TW）

server 如果把你的 token 原樣送回來，畫面和當機報告會顯示 `***`，投影時全班看不到。

只保證這一點：至少 8 個字元、完整、照原樣送回的 token。比較短、被拆開、截短或換過編碼的，仍可能出現，頁面會寫明。

## Comments
- From the reviews of T-0085, for the report (`cantus/tui/_crash.py`):
  - **Cut every message as well,** after masking and escaping. Rich colours a message in time that grows with the square of its length: 20,000 times `<` take 3.7 s, 100,000 letters more than 40 s, on 0.7.2 too, and no key works meanwhile. The built-in client's exceptions are short; one of a client or an app of one's own can hold a whole answer.
  - A message stands in five places: `exc_value`, the notes, the line and the message of a `SyntaxError`, the errors that led to it, and the members of a group. The drawing of a CSS mistake is put into `exc_value` first, so mask after that. Decide whether a `Traceback` that comes through `panic()` is masked too, and an exception that draws itself when a subclass passes it to `super().panic()` later, through `call_later()`.
