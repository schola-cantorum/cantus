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
| L-1 | number and length of the requests in the CHANGELOG: within "no request shape"? | low | kept: both were in the draft the user's decision was about. The coordinating session is told |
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
| SEC-1 | serve page: "the same requests" on Linux followed the 2 GB figure, but only the 300 were tried there (also found by gate 1's check) | medium | fixed, both locales |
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

Every row above confirmed as fixed. Three low points are left for a documentation ticket: the text is not wrong, and a further change would need a further review.

| Id | Finding | Disposition |
|---|---|---|
| F-1 | serve page: the 2,000 requests also had longer headers than the 300; only the CHANGELOG says so | left |
| F-2 | README: the new `curl` needs a terminal that holds the token (bash or zsh); otherwise the answer is 401 | left; it fails closed |
| F-3 | zh-tw serve page, permissions row: a little more than the English says | left |
