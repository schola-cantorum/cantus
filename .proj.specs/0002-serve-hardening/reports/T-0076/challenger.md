# T-0076: the challenger's objections to draft 1, and the answers

`harness-challenger`, fresh context, 2026-12-29, reading only. Verdict: conditional; designs 1 to 3 hold. The numbers are the report's.

| # | Objection | Answer |
|---|---|---|
| 1 | gRPC prints a proxy address without `http://` for Google Chat; the plan said nothing is printed | **Right, run and confirmed** (F11). Design 8, row 12 |
| 2 | At DEBUG httpcore prints the login of a SOCKS proxy; the plan said it found nothing | Right, run (F12). The promise ends at INFO now (design 6) |
| 3 | The user saw "proxy password"; the tokens and the type that `send()` raises go further | Accepted: these go to the user before any test |
| 4 | A1 says one line, but not for an application run by uvicorn | Accepted: A1 names `cantus serve` |
| 5 | `SSLKEYLOGFILE` gets the wrong line | Accepted as a known limit |
| 6 | `NO_PROXY` counts for `websockets` too | Accepted: pages |
| 7 | That a Discord bot with a bad token works today is a guess | Accepted: listed as not run; the choice stands on LINE |
| 8 | Checked after the application is built, warnings come before the line | Right: checked before |
| 9 | Two refused addresses would leave only `OSError` | Right, run. The numbers and `verify_message` are kept |
| 10 | The mandate is not quoted; visible items are missing for the user | Accepted: both are at the top |
| 11 | No migration guide; contract list incomplete | List completed; the guide belongs to the release ticket |
| 12 | No output for F10; no commit named | Output and commit added; `send()` itself is row 13 |
| 13 | `tokens.py` reached the real Telegram | **Right, a mistake of this session.** Made-up token, two requests. Corrected and stated in the plan |
| 14 | Row 11 has no way to loopback, and a weak control | Accepted: transport of the test, host and path, two mutations |
| 15 | Row 14 has no control for `websockets` | Accepted: `proxy=None` |
| 16 | The real `InvalidProxy` may never run in CI; the phase has to be noted anew | Accepted: row 5, and said under "Not verified" |
| 17 | One case has 19 more lines | Accepted: row 6 |
| 18 | OQ-027 speaks of the TUI only | Accepted |
| 19 | The Google Chat page sends readers to `last_error` | Accepted: row 16 |
| 20 | T-0078 lists the Telegram point too | Told to the coordinating session |

Alternatives: A (default level only) is an option of C3; B (every level) not taken, no natural end; C (two tickets) not taken, one ticket is the task given; D, E taken; F (a WARNING at the start for a bad token) not taken: more text for a case that `send()` now explains.

## After draft 2: the two who read it, 2026-12-29, relayed by the coordinating session

| Point | Answer |
|---|---|
| The condition of design 8 is too narrow (`student:…`, characters that gRPC refuses) | Run with 27 values. The condition is now "gRPC cannot use it" |
| Do not change the environment; try gRPC's channel option | Works; the environment variable is struck; row 12 asserts it |
| Migration text for `httpx.HTTPError` | Added |
| C3 is INFO, design 5 stays | Settled |
