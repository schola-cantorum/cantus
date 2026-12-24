# T-0063: reviews and dispositions

Three readings by fresh subagents, each without a `model` argument; model, effort and version are from their own transcripts. Only `.proj.*` changed after them, so no delta review is due, and none was run.

## 1. The first draft, which was to replace #113

`harness-reviewer` (`claude-opus-5-6`, `high`, 2.1.354) on `30c7dde`, a local commit that was never pushed: 0 high, 7 medium, 12 low. That draft was rewritten after #113 was merged. What lives on: all senders instead of a web page only,
the changed method, `require_auth` on the target, the text of the message before the fourth question, the headers of a real page in `s3.py`, and the stage-5 and stage-8 records.

## 2. The corrections, on top of `5363667`

`harness-reviewer` (`claude-opus-5-6`, `high`, 2.1.354): 1 high, 8 medium, 9 low.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| SP-1 | With auth on, a caller through a tunnel gets through (b) and (c); the texts said so of auth `none` only | high | fixed everywhere; a table by sender and auth |
| SP-2 | A request with the token also passes `require_auth` on the target | med | fixed; run for (b) and (c) |
| SP-3 | The LAN case needs a server that `cantus serve` does not start | med | said |
| SP-4 | "Middleware alone is refused" was wider than the control | med | limited to (a); the JSON rule is back |
| SP-5 | Wrong ticket named for the third and fourth answers | med | fixed |
| SP-6 | The main ground of the inference was not quoted | med | quoted in the ticket and the analysis |
| SP-7 | OQ-024 called K1's remainder approved "by itself" | med | split into (a) and (b), (c) |
| SP-8 | The reopening condition had been reworded | med | the user's sentence is back; the two statements are how to check it |
| SP-9, SP-10 | What the user was told was not fully quoted; the Chinese did not say "not accepted" | low | fixed |
| SP-11, SP-12, SP-14 | Limits of the measurement; no control for the method; (c)'s FastAPI versions | low | said, run, said |
| SP-13 | "Merged before the answers were written" is wrong: `e34c9c4` is ten minutes older than the merge of #112 | low | now: merged without them |
| ST-1 | The stage-4 challenger had not run | med | run, below |
| ST-2, ST-3, ST-4 | Status during review; unnamed checks; a long paragraph | low | fixed |

## 3. Stage 4, late

`harness-challenger` (`claude-opus-5-6`, `xhigh`, 2.1.354), on the text after 2: conditional.

| Id | Point | Disposition |
|---|---|---|
| R1 | A browser cannot send "foreign page with the token": the preflight is refused | right; the preflight and a rebinding page with the token were run, the texts changed |
| R2 | The wider senders were neither accepted, nor ticketed, nor open | right; undecided in OQ-026, and put to the user as a question |
| R3 | "`cantus serve` does not start like this" sounds safer than it is: uvicorn started by hand is not stopped | said |
| R4 | WebSocket was not measured, and `require_auth` cannot help there | run and said |
| R5 | The tunnel with auth on is close to K10 | said |
| R6 | "Measured afterwards" reads as "unknown before" | said in the analysis |
| R7 | This file was out of date | rewritten |
| – | W-14 rests on a weak reason | reworded |

## 4. The coordinating session's check of `d961dce`

Two independent agents of that session, reported by message: no P1, P2 only. Its extra cases were run again here and are at the end of `s3.txt`.

| Point | Disposition |
|---|---|
| "It does not reopen the epic" and a deadline were the session's own rulings | the deadline is dropped; the rest is marked as a proposal, with the declining branch, wherever the epic is called closed next to this group |
| The preflight was run for one shape, and other code can answer it | said, and run; a target that accepts `OPTIONS` runs on the preflight itself, under `bearer` too |
| The tunnel cell needs `allowed_hosts` not to name the tunnel | said and run |
| WebSocket was run for (b) only; `Depends(require_auth)` raises there | said and run |
| `api-key`; 403 with `X-Forwarded-For` | run and said |
| Stale lines in T-0059; OQ-024's count; the inference and the later clarification in Chinese; the quoted proposal; FastAPI's version | fixed, or named in the ticket |

After this, the user accepted the wider group of senders (fifth answer, quoted in the ticket). The records say so now, and the proposal for the declining branch is gone from them. No reviewer has read that change.
