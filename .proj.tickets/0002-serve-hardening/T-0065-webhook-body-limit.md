---
id: T-0065
title: The LINE and Discord channels limit a webhook request's size before reading it
epic: 0002-serve-hardening
status: pending
blocked_by: []
pending_reason: The user decided on 2026-12-23 that 0.7.1 lists this as a known issue and that the fix comes in a later version. It changes runtime behaviour, so it needs the full pipeline.
pending_evidence: cantus/serve/channels/line.py:68, cantus/serve/channels/discord.py:236; CHANGELOG.md, known issues of 0.7.1; .proj.specs/_reports/release-v0.7.1-security.md, chain-01
pending_on: 2026-12-23
revisit_when: Before a course makes a webhook public, when OQ-011's epic enters stage 1, or when epic 0003 changes cantus/serve, whichever comes first.
---

## Context

Both handlers call `await request.body()` before they check the signature, and nothing limits the size. Requests under `/channels/` skip the request guard by design, so anyone who can reach the port can make
the server hold a request of any size, with authentication on. Found by gate 1 of release 0.7.1 (chain-01). It is K19's second half and W-10 of epic 0002's close-out, which had no owner.

Measured on macOS on 2026-12-23, `bearer` on, invalid signature, answer `401`: LINE 52 to 363 MB and Discord 53 to 362 MB for one request of 150 MiB, Discord with a wrong signature of the right length 813 MB (coordinating
session, the same on 0.7.0); LINE 61 to 986 MB for one of 400 MB (T-0064's session). Telegram compares its secret header first. That a web page can send such a request is inferred.

The epic is closed. The ticket sits here because this epic's spec covers the server and `0000-maintenance` cannot hold a runtime change; whoever takes it up decides whether it moves.

## Deliverable

A request larger than a limit is refused before it is held in memory, whether or not it states its length, and a request without the signature headers is refused before its body is read.
The limit, its setting and the status code are open, and so is a bound on several requests at once: each below the limit, they could still add up (inferred).

## Acceptance criteria

The epic's spec and traceability matrix do not cover this behaviour, so it needs a spec of its own first. To be written when the ticket is taken up: real server, stated and unstated length, both channels, a valid webhook of ordinary size still accepted, and the known issue removed from the pages.

## 給使用者（zh-TW）

掛了 LINE 或 Discord channel 時，server 會先收完整個 webhook 請求才檢查簽章，沒有大小上限，所以沒有憑證的人也能讓它佔用很多記憶體。0.7.1 先列為已知問題；這張票在之後的版本加上上限。

## Comments

- The number was given by the coordinating session.
- 2026-12-29: the committee postponed it, 5 to 0; the new `revisit_when` is that of its README and, for epic 0003, of two members, Sol and Astra (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, D2). Bots are hardly used in class now, and the limit needs a spec. The user agreed the same day: 「webhook 大小上限（T-0065）延後，最晚在課堂公開 webhook 之前做」 (question and answer: T-0079).
