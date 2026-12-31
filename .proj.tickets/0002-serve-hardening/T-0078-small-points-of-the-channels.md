---
id: T-0078
title: Settle the small points of the channels that the release review of 0.7.2 left
epic: 0002-serve-hardening
status: pending
blocked_by: []
pending_reason: Low findings of the release review of 0.7.2, which the user moved to tickets after the release (2026-12-27). Most change runtime behaviour and touch what OQ-011 decides, so they wait for that epic or a spec of their own.
pending_evidence: .proj.specs/_reports/release-v0.7.2-security.md, second table, the serve rows; .proj.specs/0002-serve-hardening/review/security-T-0066.md and security-T-0067.md
pending_on: 2026-12-27
revisit_when: OQ-011's epic or T-0065 enters stage 1, or a student meets one of these.
---

## Context

All are low or info. All were read, not run, unless a record says otherwise.

| Channel | Point | Where |
|---|---|---|
| Discord | the same channel object listed twice in `--channels` makes two clients, so the limit on logins in 24 hours does not hold; the CHANGELOG says so | `cantus/cli.py`, `cantus/serve/channels/discord.py` |
| Discord | no time limit while waiting for HELLO or READY, and none on a reconnect after every RESUME: the bot can be offline without a message; the CHANGELOG says so | `_realtime.py:317` |
| Discord | a public key of the wrong length is taken at the start, and every interaction is then refused; the age of a request's timestamp is not checked | `discord.py:163`, `:244` |
| Discord | the points that T-0067's stage 7 recorded | `security-T-0067.md` |
| LINE | a signed request can be sent again (K19) | `line.py` |
| Google Chat | some malformed messages end the pull or come again without end; cantus prints nothing about it | `googlechat.py:363-375` |
| Telegram | with httpx's log at INFO, which `cantus serve` does not turn on, the address of a call holds the bot token (known since 0.7.1) | `telegram.py` |
| serve | the log's advice at a refused `Host` names `http://localhost` before `http://127.0.0.1`, against what the pages say since 0.7.3 (found by the review of release 0.7.3) | `cantus/serve/_guard.py:512` |
| all | the Queue pane shows `—`, because no shipped channel has `queue_depth()`; Discord's gateway path drops an event of a limited queue without the warning that the HTTP path gives | `introspection.py:302`, `discord.py:197` |
| all | at the shutdown one channel after the other is closed, and an error of one leaves the rest open | `app.py:200-204` |

For the Discord page, both languages: a slow tool or a stalled server takes the bot offline as well; close `cantus tui` and the tunnel before you restart cantus.

A limit for the queue, and a worker that receives the events of the shipped channels, are OQ-011's and not part of this.

## Deliverable

Each row is repaired, documented or dropped with a reason. The first and the last two rows and the page can go first: they do not depend on OQ-011.

## Acceptance criteria

To be written when the ticket is taken up, row by row.

## 給使用者（zh-TW）

整理 0.7.2 安全審查留下的 channel 小問題，都是低風險，例如同一個 Discord channel 列兩次會重複登入、Google Chat 出錯時沒有任何訊息、儀表板看不到佇列長度。每一項會修好、寫進文件，或說明為什麼不處理。

## Comments

- 2026-12-29: the committee postponed it, 5 to 0 (`.proj.specs/_reports/committee-2026-12-29-before-0003/README.md`, first row). T-0079 took T-0076 out of `revisit_when`, because the committee wants T-0076 before epic 0003 and this one after it.
