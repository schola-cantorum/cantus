# T-0064, stage 6 (2026-12-23)

`/code-review` on `fae26b7..` the first version of the release commit, which was local only and replaced by an amend before the push. Two axes, each a fresh
`harness-reviewer` (`claude-opus-5-6`). The security pass over the same diff is gate 1's second part: `.proj.specs/_reports/release-v0.7.1-security.md`. No high finding on either axis.
"fixed" means in the release commit.

## Standards (6 medium, 15 low, 2 smells)

| Id | Finding | Severity | Disposition |
|---|---|---|---|
| M-1 | serve page: "one of those two" pointed at Linux and Windows after an insertion | medium | fixed, both locales: the parsers are named |
| M-2 | zh-tw 「擋不住所有的已知問題」 can read as "stops none" | medium | fixed on five pages |
| M-3 | pages say a tunnel user *can* stall the server; the CHANGELOG says not tested through a tunnel | medium | fixed: "may", "not tested through a tunnel"; the guide too |
| M-4 | h11 entry mixes the stall and the memory in its later sub-items | medium | fixed: the stall first, each sub-item says which one it means |
| M-5 | zh-tw triple negative on the serve page | medium | fixed |
| M-6 | the ticket's zh-TW section out of date | medium | fixed |
| L-1 | number and length of the requests in the CHANGELOG: within "no request shape"? | low | kept at first; taken out after the check of #115, because a reader does not need them |
| L-2 | status should be `review` | low | fixed |
| L-3 | T-0065 and OQ-026 not in the Deliverable | low | fixed |
| L-4 | T-0065's criteria have no matrix row | low | fixed: the ticket says it needs a spec first |
| L-5 | "left to a later version" promises what is not decided | low | fixed |
| L-6 | errors page: docstrings changed too | low | fixed, both locales |
| L-7, L-8, L-9 | zh-tw wording on the serve page | low | fixed |
| L-10, L-11 | zh-tw wording: provider page, the three settings | low | fixed |
| L-12 | new entries have no pull request number | low | dropped: the neighbouring known issues have none, and the number does not exist before the pull request |
| L-13 | `AGENTS.md` says "on PyPI" before the publish | low | dropped: T-0030's precedent and decision 9; the ticket says what happens if the release stops |
| L-14 | MB and MiB | low | fixed |
| L-15 | serve page still says "effective" | low | fixed, both locales |
| J-1 | the tunnel sentence is repeated on nine pages | smell | dropped: a reader of one page has to see it there |
| J-2 | the known problems sit under "Fail-fast on a missing token" | smell | dropped for this release; a heading of its own is worth a documentation ticket |

## Spec (3 medium, 9 low)

| Id | Finding | Severity | Disposition |
|---|---|---|---|
| S-1 | as M-3 | medium | fixed |
| S-2 | as M-4; no browser test of the memory effect | medium | fixed, and said |
| S-3 | as L-5 | medium | fixed |
| S-4 | diskcache's `PYSEC-2026-2447` not disclosed, no reason recorded | low | not an issue of new installs: they get 5.6.4, for which OSV returns nothing (2026-12-23); the advisory ends at 5.6.3. The ignore in `supply-chain.yml` looks stale: a workflow change, for another ticket |
| S-5 | two ways of measuring memory side by side | low | fixed: the h11 item gives both figures |
| S-6 | OQ-026 and OQ-027 have sentences this change makes untrue | low | fixed |
| S-7 | the module docstring of `factory.py` repeats the wrong claim | low | not changed: the user agreed to the docstring of `load_chat_model` only. For the ticket that adds the hint in code |
| S-8 | as L-15; the word is in docstrings of `introspection.py` and `widgets.py` as well | low | pages fixed; docstrings not changed, as S-7. `introspection.py:484` is the route's summary in `/docs`, also left |
| S-9 | LINE and Discord pages do not name the webhook problem | low | fixed: "or make it hold a lot of memory" |
| S-10 | the Python 3.10 entry does not say what was not checked | low | fixed: `mlx` was resolved and is affected; `dspy` had no hit |
| S-11 | the list of what stays at 0.7.0 is incomplete | low | the full list is in the coverage report |
| S-12 | as M-6 and L-2 | low | fixed |

## Delta review of the fixes (one fresh reviewer, three axes; 2 medium, 13 low)

| Id | Finding | Severity | Disposition |
|---|---|---|---|
| SEC-1 | serve page: "the same requests" on Linux followed the 2 GB figure, but only the smaller set was tried there (also found by gate 1's check) | medium | fixed, both locales |
| SEC-2 | `llms.txt`: a module that holds the example starts its own open server when `cantus serve` imports it | medium | fixed; the new text was followed step by step on a real server |
| SEC-3 | K7 entry: whose credential to replace is unclear; the TUI page does not say it | low | fixed, with both TUI pages |
| SEC-4 | only LINE and Discord mention memory beside the stall | low | fixed on every tunnel note |
| SEC-5 | one h11 sub-item does not say which problem it means | low | fixed |
| SEC-6 | README: with bearer on, the next `curl` answers 401 | low | fixed, both READMEs |
| SEC-7 | `mlx` applies to Apple Silicon only | low | fixed |
| SPEC-1 | the zh-TW section says everything else is decided | low | fixed |
| SPEC-2 | OQ-026's evidence sentence names K9 only | low | fixed |
| SPEC-3 | this file pointed at an id it does not hold | low | fixed |
| SPEC-4 | a sentence of the session's own stood among the user's decisions | low | fixed: marked as the session's |
| STD-1 to STD-4 | wording: zh-tw twice, `llms.txt`, OQ-027 | low | fixed |

## Second delta review (one fresh reviewer; nothing above low)

Every row above confirmed as fixed. Three low points were left at first and fixed later with the corrections below.

| Id | Finding | Disposition |
|---|---|---|
| F-1 | serve page: the larger set also had longer headers; only the CHANGELOG says so | fixed after the check of #115 |
| F-2 | README: the new `curl` needs a terminal that holds the token (bash or zsh); otherwise the answer is 401 | fixed after the check of #115 |
| F-3 | zh-tw serve page, permissions row: a little more than the English says | fixed after the check of #115 |

## Corrections after the independent check of #115 (coordinating session, 2026-12-23)

Four agents checked `da4fb88`: no P0; the package, the code and the pages hold. Taken into the next push:

- `CHANGELOG.md` and both serve pages: the h11 memory figures without number and length of the requests; the larger set differed in both; the time after the requests stop; a triple negative; upstream's severities for pillow.
- Both READMEs: the terminal that runs `curl` needs the variable; an absolute link, because `README.md` is the PyPI page.
- `model-providers`: the API key comes first. `serve`, permissions row: both locales say the same. `llms.txt`: the TUI needs its extra.
- `discord`: "10 consecutive failures" was false; the count never resets (`cantus/serve/channels/_realtime.py:139-183`, `:314`). The same words on the Google Chat page are true, since that counter resets (`googlechat.py:260`).
- Records: the documentation site is up; the counts and commits in gate 1's report; upstream severities; the credibility of two rows and the list of questions in gate 2's report.
- The user's answers a and b of 2026-12-23 (T-0064): Python 3.11 on the install pages and in both READMEs; `SECURITY.md` names the newest release only.

Delta review of these corrections (one fresh reviewer: 1 medium, 5 low):

| Id | Finding | Severity | Disposition |
|---|---|---|---|
| D-1 | Discord page: a wrong token is not among the 10 counted rejections; cantus keeps retrying | medium | fixed, both locales; run with a fake gateway that closes with 4004, and read in Discord's documentation |
| D-2 | zh-TW README: 「（bash 或 zsh）」 reads as the value | low | fixed |
| D-3 | serve page: "the smaller test" before two tests were introduced | low | fixed, both locales |
| D-4 | the ticket's follow-ups named points that were fixed | low | fixed |
| D-5 | the log line, a docstring and the 0.4.6 guide say "consecutive" | low | follow-up in the ticket, with the reconnect loop |
| D-6 | the page says the log prints `last_error` in every case | low | fixed with D-1 |

Second delta review of the corrections and of answers a and b (one fresh reviewer: 1 medium, 6 low, 2 for information):

| Id | Finding | Severity | Disposition |
|---|---|---|---|
| F-1 | Discord page: a missing MESSAGE CONTENT INTENT closes with 4014 and is retried too; two other places say the content only arrives empty | medium | fixed in three places, both locales; run with a fake gateway, and read in Discord's documentation |
| F-2 | the reason not to leave it retrying is unclear | low | fixed: Discord resets the token at the limit (its documentation) |
| F-3, F-4, F-6 | the follow-up says "without end" and yet ends; found after answer d; the 0.4.6 guide is wrong, not only loosely worded | low | fixed in the ticket and in gate 1's report |
| F-5 | AC 5, AC 10 and the list of commits are out of date | low | fixed |
| F-7 | the pages recommend 3.11 without saying how to choose it | low | follow-up; the user agreed to one sentence |
| F-8, F-9 | scope of the reason; tone of the two READMEs | info | left |

Review of the Discord wording (one fresh reviewer): nothing above low in the change. Left for a documentation ticket after the publish: attachments also give an empty `content`; `4014` can name another intent when
you pass your own; 「重試不會自己好」 is awkward; after a reset the reader needs a new token. Not from this change: line 76 of both pages promises an `IDENTIFY → READY` log line that cantus never prints (medium for a reader who waits for it; 0.7.0 has the same code).

## The last change: Discord as a known issue (user, 2026-12-23)

One fresh reviewer read the prepared text before it was applied: 2 medium, 4 low, all fixed with the reviewer's own wording: "both cases" and "two cases" meant different things on the Discord page; the 17 hours are
computed, not waited for; whether a login with a wrong token counts is said on all three pages; a failed connection counts too (then run: nothing listening, the loop ends at the 1,025th). Also run: 1,025 accepted sessions that
close cleanly (1000) end the same way, so nothing but a restart resets the count. The built pages of `71501f6` were read again in a browser: 22 of 22 show their changed text.
