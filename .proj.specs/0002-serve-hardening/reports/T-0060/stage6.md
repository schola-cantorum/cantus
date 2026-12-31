# T-0060: stage 6 findings and dispositions

Two fresh `harness-reviewer` invocations on 2026-12-23, one per axis, read the same packet: `git diff
origin/main...HEAD`, base `2e59aac`, HEAD `7014c7c` (sha256 `1419eccac6073059…`), nothing pending. `claude-opus-5-6`,
effort `high`, version 2.1.354, read from their transcripts. Neither had a shell. The checkout did not change while
they read. No finding was graded high. Fixes are in `1574426` unless another commit is named.

## Standards axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | zh-tw page said again that nothing is checked under `/channels/` | med | fixed |
| S-2 | `mutations.txt`: no changed lines, no case ids, no failing line | med | fixed: the runner records all three; rerun on `78a9b8f` |
| S-3 | The agreement test covered 10 of the plan's shapes, and the report did not say so | med | fixed: 24 shapes, WebSocket and static files included; `app.frontend` and the preflight keep tests of their own |
| S-4 | Records named no commit | med | fixed |
| S-5 | Coverage report credited M16 to the wrong rows | low | fixed |
| S-6 | Plan said D51–D54 | low | fixed |
| S-7 | 113 cases written before the code, not one slice at a time | low | dropped: true and cannot be undone. Every case was seen red for its own reason first |
| S-8 | `chain-analysis.md` asks this ticket for its result | low | fixed in the record commit |
| S-9 | The ticket was out of date and did not point to the stage-5 records | low | fixed in the record commit |
| S-10 | No record that the CHANGELOG text went through the skill's sanitizer | low | fixed: it ran on the changed lines after every edit and changed nothing; recorded in the ticket |
| S-11 | The ticket file is first committed on its own branch | low | dropped: the coordinating session's brief asked for it ("from its ticket file to an open PR") |
| S-12 | `contract-items.md` 20 and 26: CHANGELOG and guide columns out of date | low | fixed |
| S-13 | D51's accepted refusals are not in the guide or the CHANGELOG | low | fixed: both point to the serve page |
| S-14 | Docstrings did not say where the lookup fails open, nor why "no route" is checked | low | fixed |
| S-15 | Two descriptions left behind | low | fixed |
| S-16 | "channel route" is narrower than the code | low | fixed on the serve page and in `_guard.py`; the quickstart and channel pages keep "a channel's own route": true there, where the reader has only channels |
| S-17 | "A channel of your own" too narrow, its version range too wide | low | fixed, and again in `78a9b8f` |
| S-18 | zh-tw wording | low | fixed |
| S-19 | The page no longer said why `{` is refused | low | fixed |
| S-20 | Guide lines too long; `red-slice-6.txt` without messages; a `rootdir` line | low | guide fixed; the red files are kept as they were produced (the assertion is `quote not in text`) |
| J-1 | `_exempt` and `_route_demands_credential` look alike | low | dropped: their rules differ, and the security filter advises against merging them |
| J-2 | `UNGUARDED_PREFIX` no longer names what it is | low | dropped: private, documented where it is used |
| J-3 to J-6 | Test helpers, sections and comments | low | fixed |
| J-7 | Accepted version differences made tests fail | low | fixed: skipped by version, with the reason |

## Spec axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | The `Host` and `Origin` sections promised that every other request is checked; requests on a remote IP address are not | med | fixed; the `Origin` sentence again in `78a9b8f` |
| P-2 | Same as S-1 | med | fixed |
| P-3 | "has to declare ... on the application itself" is false; the preflight sentence missed the root mount | med | fixed |
| P-4 | Same as S-3 | med | fixed |
| P-5 | Row 2: records not compared for each shape; `//` missing on the static mount | low | fixed |
| P-6 | An exception attached to the wrong clause (serve page, 206) | low | fixed |
| P-7 | "without a trailing slash" is wrong for a route declared with one | low | fixed: "the exact URL that a channel's route answers" |
| P-8 | Same as S-12 | low | fixed |
| P-9 | Docstrings silent on `app.frontend` | low | fixed |
| P-10 | CHANGELOG line 23 unchanged | low | dropped: it says nothing about the exemption |
| P-11 | Same as J-7 | low | fixed |

Judged by this axis: rows 1, 3 to 14, 16 and 19 delivered; 2, 15, 17 and 18 partly, all met after the fixes.
`_guard.py` does what D51 and D52 say.

## Delta reviews of the fixes

Each by a new `harness-reviewer` (same model, effort and version) on the shipped files of one fix commit.

| Round | Diff | Result | Disposition |
|---|---|---|---|
| 1 | `7014c7c..1574426` | 0 high, 1 medium, 13 low; which requests are exempt did not change. Medium: the agreement test failed on FastAPI before 0.137, where the student's router class is never asked. Low: sentences that claimed too much, among them the preflight and tunnel conditions, "three things", and the version range | fixed in `78a9b8f`, the test rerun on five older versions; the serve page's silence on matchers of a route class was not taken then (docstring and plan name them); done in `d0c2b7d` |
| 2 | `1574426..78a9b8f` | 0 high, 1 medium, 6 low. Medium: the preflight sentence implied that a mount at `/` matters only if it accepts `OPTIONS` | fixed in `2845563`, with the reviewer's wording; the version boundaries 0.137.2 and 0.143.1 run |
| 3 | `78a9b8f..2845563` | no false sentence; 3 low and 3 remarks on style | dropped, listed below |

Round 3. F1 and F2 were dropped, because each point is made elsewhere on the same page:

- F1: with the opt-out, a public name in `allowed_hosts` opens every Tool too, not only "every route without
  `require_auth`" (the `allowed_hosts` bullet warns of it).
- F2: "another IP address of the machine" does not repeat "not loopback" in the `Origin` section (the `Host` section says it).
- F3: a preflight is also checked when a route registered before the channel matches the path without accepting `OPTIONS`.
  **Corrected:** first dropped as something that cannot happen through `serve(channels=[...])`. It can: a channel whose own
  `mount()` adds `GET /{a}/{b}` before `POST /channels/chat` gets 403, in the other order 200. More is checked, nothing
  opens. Fixed in `d0c2b7d`: the serve page names the case, and the preflight test covers both orders.

## Independent verification of PR 109 (coordinating session, on `420abd0`)

No P0, no P1. What it asked for before the merge, fixed in `d0c2b7d` (nothing under `cantus/` changed):

| Finding | Disposition |
|---|---|
| No test registers a student's wider route before the channel's; a guard that exempts when any matching route is declared under `/channels/` passed every test and reopened K1 | fixed: shape `student-before-the-channel`; mutation M21 fails that case alone |
| The boundary test had lost its force since "no route" is checked: comparisons without the slash passed | fixed: four shapes whose declared path only begins like `/channels/`; M22, M23, M24 |
| The serve page did not name a route or router class with its own `matches()` | fixed, both locales |
| F3's disposition was wrong | corrected above, page and test |
| Smaller survivors: last partial match, `except` narrowed to `RuntimeError`, routes frozen at the first request | fixed: M25, M26, M27 |
| Smaller survivor: the `isinstance(path, str)` test removed | dropped: the same behaviour, since `f"{None}/"` does not begin with `/channels/` either |
| `app.router` replaced after the first request: the guard reads the new router, the application serves the old one | dropped: contrived, as the verification says; recorded here |

## Delta review of those fixes

| Round | Diff | Result | Disposition |
|---|---|---|---|
| 4 | `d0c2b7d` | 0 high, 0 medium, 4 low: the test's docstring gave the wrong reason; "outside `/channels/`" missing from the preflight sentence; the advice on classes with their own `matches()` covered one direction only, and not where it applies | fixed in `a5d480e` |
| 5 | `a5d480e` | 0 high, 0 medium, 2 P2, 2 low: the advice did not say that a channel's own route must not be such a class, nor that nested routers count; "do not call that method" is not literally true | both P2 fixed in the commit that adds this table, in the reviewer's own words. The low points were left: one is an addition to a sentence that says "can", one is style |

The two sentences of the last fix (serve page, `matches()`, both locales) had no further `harness-reviewer` run. The coordinating
session, which reads this difference before the merge, was asked to review them. What they say was run: a class that takes or
declines more than FastAPI would opens a route when it shares a router with the channel's route, nested routers included, and is
refused with 403 when it sits in a router of its own.

