---
id: T-0099
title: Close epic 0006, and correct four records of finished tickets
epic: 0000-maintenance
status: done
blocked_by: [T-0089]
lightweight_reason: Changes records under `.proj.*`, one sentence of the manual release list and comments and one docstring in cantus/serve/channels/googlechat.py. Neither the runtime behaviour of cantus/ nor its public API changes. No test, workflow, dependency or guard-script change.
---

## Context

`docs/agents/workflow.md`, "Epic close-out", runs after the last ticket of an epic is on `main`; that is T-0089. Four records of other tickets were found wrong while T-0089 was planned. By "one branch, one ticket" they do not belong on its branch.

## Deliverable

1. The close-out of epic 0006: the comparison of merged pull requests and tickets, the chain analysis, the evidence report and the retrospective.
2. The four corrections below.

## Acceptance criteria

1. Every merged ticket since the epic began is `done`, or the close-out says why not.
2. The chain analysis, `.proj.specs/0006-token-recipient/review/chain-analysis.md`, takes every security finding of T-0085 to T-0089, K2 to K5, K7 (OQ-026, OQ-027), J1 to J4 and J6 to J9 (OQ-028), and says of each whether it ended, stands as accepted with the user's words, or is new. A chain that crosses a trust boundary gets a ticket or goes to the user.
3. `.proj.specs/0006-token-recipient/reports/epic-0006-close-out.html` names for each acceptance criterion the evidence and what limits it.
4. The retrospective is in `.proj.specs/0006-token-recipient/review/retrospective.md`; a proposal is not adopted without the user.
5. `cantus/serve/channels/googlechat.py`, the comment above `_GRPC_PROXY_ADDRESS` and the docstring of `_grpc_cannot_use_the_proxy`: with grpcio 1.86.1 a host with a valid percent escape (`127%2E0.0.1`) and a port with zeros in front did work before T-0076. Since then the first is passed over, and a port that zeros in front make longer than five digits. The syntax trees before and after are the same but for the docstring.
6. `security-T-0093.md` (last line) and T-0093's test plan (line 108) say that the job ran on GitHub: run 52480328540.
7. `docs/DOCS_RELEASE_SIGNOFF.md`: "It stands in" says again what it refers to, the version.
8. T-0098 is `done`: merged as `2326178` (#154), with 30 green checks, `ruff + mypy` among them.

## 給使用者（zh-TW）

epic 0006 的最後一張票合入之後，把它正式收尾：核對每一張票、檢查剩下的小風險會不會串成大問題、整理證據報告和檢討。順便更正四處舊紀錄。不會改變 cantus 的行為。

## Comments

- Opened by T-0089's session on 2026-12-30; the number was given by the coordinating session. An earlier draft with this number was withdrawn and never committed.
- **Criterion 1, compared on 2026-12-30:** 25 pull requests were merged since the epic began, #132 to #156. They name 27 tickets, those of older work included (T-0014, T-0018 to T-0020 stand in titles only). All are `done`; T-0098 was at `review` and is set here. Not merged work with a ticket: T-0065, T-0077 and T-0078 are `pending`, each with its reason. Two points of T-0077 went into the epic and are done; the rest waits.
- **Criterion 2:** a fresh reviewer composed the chains and ran nothing; the main session ran what one computer allows (`reports/close-out/chains.txt`). Six chains wait for the user: `.proj.specs/0006-token-recipient/review/chain-analysis.md`. **The epic is not closed before the answer.**
- **Criterion 5:** the syntax trees of `googlechat.py` before and after were compared by a script, with the docstring of `_grpc_cannot_use_the_proxy` taken out of both: the same. The 93 tests on Google Chat pass.
- No test code changes, so there is no test plan (`workflow.md`, "Lightweight path"). Stage 7 does not run: no workflow, dependency, guard script or permission changes.
- Stage 6: `.proj.specs/0000-maintenance/reports/T-0099/stage6.md`. The ticket is `done` with its landing; the epic closes with the answer of the user on N1 to N6, which goes into OQ-027.
- Answered on 2026-12-30: risks 18 to 23 of OQ-027. T-0100 records it, and with it epic 0006 is closed.
