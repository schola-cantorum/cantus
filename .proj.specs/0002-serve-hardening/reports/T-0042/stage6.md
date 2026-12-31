# T-0042 — stage 6 findings and dispositions

Reviewed: branch `tickets/T-0042/serve-reference-changelog-migration`, base `main` `60371a8` (= merge-base), HEAD
`818014f`, clean work tree. The packet held the shipped diff (sha256 `c8ee8f8a…`), the records diff
(`47db2881…`), the commit list and a manifest. Three fresh `harness-reviewer` invocations on 2026-12-23: Standards,
Spec for behaviour and pages (rows 1–12, 17–19), Spec for the release records (rows 13–16). None had a shell; what
is called "run" below was run by the main session or by the coordinating session. The work tree did not change
while they read.

Model: each was launched with `model: opus`. Every assistant record in their transcripts (`agent-<id>.jsonl`) shows
`model` `claude-opus-5-6`, `effort` `high`, Claude Code 2.1.354.

In parallel the coordinating session checked slices 3 to 5 independently (F = slices 3 and 4, G = guide, C =
CHANGELOG, K = checker and `contract-items.md`). Its findings are in the third table; most repeat a reviewer's.

No finding was graded high; nothing was found wrong in `cantus/`. The fixes are in `cf3d3eb`, `f99c284` and
`47c769b`, the records in the commit that adds this file. Dispositions: **fixed**, **dropped** (with the reason).

Verdicts: row 12, row 16 and row 19 "met after fixes".

## Standards axis

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | CHANGELOG: only dspy and LangSmith users meet `orjson`; OpenHands with observability and the LiteLLM proxy are missing (= Q-7, N5) | med | fixed: the known uses are listed, not presented as the only ones |
| S-2 | "as the quickstart shows … `curl` with a JSON header": the quickstarts have no such `curl` (= K) | med | fixed in the guide and the CHANGELOG |
| S-3 | "Health 分頁": Health is a pane of the Dashboard tab | low | fixed |
| S-4 | Mirror: 「遠端請求的關卡」 beside 「遠端閘門」 (= P-12, F7) | low | fixed |
| S-5 | Serve page `:8`: "every request" (= P-7, F5) | low | fixed, both languages |
| S-6 | CHANGELOG, test clients: 403 only with auth `none` (= Q-13) | low | fixed |
| S-7 | CHANGELOG, C2: 「擋下跨站請求」 is too wide (= Q-8, N4) | low | fixed: requests that run a tool; `GET` named |
| S-8 | The new build check was listed under Fixed | low | fixed: moved to Changed |
| S-9 | Most breaking entries do not state the old behaviour | low | dropped: each links its guide entry, which prints it; the 0.7.0 entry has the same shape |
| S-10 | "The 0.7.0 output was checked once" had no record yet (= Q-11) | low | fixed: S8-3 in `stage8/` |
| S-11 | The guide has no "Status: released" line | low | dropped: true only after the release; the release commit can add it with the date |
| S-12 | `#101` cannot be verified from the checkout | low | checked: it is this ticket's PR |
| S-13 | `sweep.md` misses rule sentences, more in English than in Chinese (= P-2) | low | fixed: the sections on the two subjects are quoted whole |
| S-14 | `sweep.md` cuts two quotes before the package name (= P-20) | low | fixed: sentences are quoted whole |
| S-15 | `6859708` as "the last commit that changes" the pages is doubtful | low | checked: that commit added the `websocket_connect` sentence; the file now names the current one |
| S-16 | Coverage report: no line coverage figure for `cantus/` | low | fixed |
| S-17 | "six parts" and "seven test processes" | low | fixed: the seventh was a coverage run beside them |
| S-18 | `mutations.txt` cuts the evidence; the `gaierror` is not visible | low | fixed: the socket tests report the problems found, every failing id is listed |
| S-19 | `contract-items.md`, last table: merged process changes missing (= K) | low | fixed |
| S-20 | The ticket has no contract list of its own | low | fixed |
| S-21 | The ticket does not point at the stage-5 records or list the skipped blocks (= P-18) | low | fixed |
| S-22 | The ticket's zh-TW section lacks the user's three decisions | low | fixed |
| S-23 | Ratchet docstring does not mention the per-page limit | low | fixed |
| S-24 | An overlong comment line in `runner.py` | low | fixed |
| J-1 | Two ways to cut fences in the docs tests | low | fixed: `guide.py`'s helpers are used |
| J-2, J-3 | A second drifted FastAPI class; a fixture imported from another test module | low | dropped: the other copies belong to T-0040's files, as in its J-1 |
| J-4, J-5, J-6, J-7 | A series as a plain list; `series` named three times; `ParsedPage` built by hand; locale as 0 or 1 | low | dropped: each is local to one helper or test, and D46 leaves `pages.py` alone |

## Spec axis, behaviour and pages

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | Quickstarts: "`auth_mode=none` … every request through the tunnel with `403`" is false with the opt-out | med | fixed, three pages |
| P-2, P-20 | = S-13, S-14 | med, low | fixed |
| P-3 | `sweep.md` part 2 misses fixes of T-0037, T-0039, T-0040 and T-0041 | med | fixed: rows added |
| P-4 | Two items moved to this ticket were not done: T-0039's P-15 (`reports/T-0039/stage6.md:70`; `tool.md`: a legacy route's responses "carry two extra headers") and T-0037's DP-15 (`reports/T-0037/stage6.md:97`; serve page: "Backward compatibility") | med | fixed: `tool.md`, its mirror, `docs/api/protocols/tool.md`, and the auth table of both serve pages |
| P-5 | "Testing your server": Starlette warns that `httpx` is deprecated there; the page did not say so | med | fixed: seen in the wheel environment, named as needing no action |
| P-6 | "a `cantus.serve` `WARNING` line that starts with `refused`" is not what Python prints without logging set up | low | fixed |
| P-7 | = S-5 | low | fixed |
| P-8 | `testserver`: the opt-out and auth on were missing (= F6) | low | fixed; run: 403, 400, and 400 on a route that needs no credential |
| P-9 | "every program on the machine counts as local" (= F3) | low | fixed: a request to `127.0.0.1` is |
| P-10 | "Middleware you add yourself" holds for `app.add_middleware` only (= F4) | low | fixed; run |
| P-11 | The route helpers on an application of your own need state; mounting skips the startup work (= F2) | low | fixed; the state was run, the skipped startup read |
| P-12 | = S-4 | low | fixed |
| P-13 | `runner.py`: "no page can make a new socket" (= C12) | low | fixed: `SocketType` and `grpc` named |
| P-14 | Patterns of rows 17 and 18 miss `pip install -U`, `--url=`, `--auth-mode none`, `-sOd` | low | fixed |
| P-15 | Row 11 reads the whole page, not the option list | low | dropped: the row says the pages name every option |
| P-16 | The coverage report did not say that the Linux run predates the serve page | low | fixed; the run on the final commit is in the ticket |
| P-17 | Two statements of the coverage report had no kept output | low | fixed: outputs kept, the wording says what was run |
| P-18 | = S-21 | low | fixed |
| P-19 | The page did not say that a container's requests count as remote | low | fixed |

## Spec axis, release records

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| Q-1 | Guide S1, H2: a request that arrives on another IP address skips the `Host` and `Origin` checks; CHANGELOG: "only auth" is wrong under the opt-out (= C2, G-P1-2) | med | fixed in S1, H1, H2 and the CHANGELOG; run: LAN address, opt-out, foreign `Host` and `Origin`, no credential: 200 |
| Q-2 | The opt-out behind a marked relay gives 400 on every route (= G-P1-2) | med | fixed in S1, X1 and the CHANGELOG; run |
| Q-3 | M2 fails with `*` and, through a tunnel, for the preflight (= G-P1-1) | med | fixed in M2 and R3; run |
| Q-4 | The known issue names `ALL_PROXY` only (= C1, C-P1) | med | fixed: see "The known issue" |
| Q-5 | A server can still end or stall `cantus tui`; the CHANGELOG does not say so | med | fixed after the user's decision of 2026-12-23 to list it: see "The second known issue" |
| Q-6 | S1 lacks the simplest way out and binds a literal `<token>` to `0.0.0.0` (= C4) | med | fixed: bind `127.0.0.1`; the example generates a token; the introduction explains `<token>` |
| Q-7 | = S-1 | med | fixed |
| Q-8 | = S-7; M1 lacks the `GET` rule | low | fixed |
| Q-9 | The guide's notice omits `/docs` and `testserver`, the CHANGELOG's omits `Host` | low | fixed |
| Q-10 | T1: "the `cantus tui` command needs no change" | low | fixed |
| Q-11 | = S-10 | low | fixed |
| Q-12 | R2: "nothing else changes" | low | fixed |
| Q-13 | Three conditions missing in the CHANGELOG | low | fixed |
| Q-14 | C1's example does not verify the request (= C16) | low | fixed: it compares a secret |
| Q-15 | L1: under the CLI the opt-out text goes to stderr | low | fixed |
| Q-16 | D1 advises auth `none` without conditions (= C3) | low | fixed |
| Q-17 | Staying on 0.7.0: the extra and the mitigation were missing (= C17) | low | fixed |
| Q-18, Q-19, Q-20 | The checker accepts a change that changes nothing, does not check the guide's own links, and knows five fence languages (= C15, K) | low | fixed, each with a failing fixture |
| Q-21 | `contract-items.md`: two approved details without a row; items 10 and 15 point at the wrong line | low | fixed |

## The coordinating session's checks

| Id | Finding | Grade | Disposition |
|---|---|---|---|
| F1 | Serve page `:132`: code from before the auth gate "keeps working unchanged on loopback" | P2 | fixed, both languages. An old sentence, outside this branch's diff: found by checking each sentence against the code, not by a pattern (`sweep.md` says so) |
| F2–F7 | = P-11, P-9, P-10, S-5, P-8, S-4 | P2 | fixed |
| G-P1-1, G-P1-2, C-P1 | = Q-3, Q-1 with Q-2, Q-4 | P1 | fixed |
| G | The blocks have no visible label | P2 | fixed |
| G | T3: tool and channel names were never row keys; `current_run_id()` is no lookup by id | P2 | fixed |
| G | C1 lacks the webhook URL at the platform; H1 the brackets of IPv6; H2 the extension; X1 "without a credential" | P2 | fixed |
| G | M1, L1 and T2 could be short code blocks | P2 | dropped: their after block would show no step the reader takes; the reasons are reworded |
| C | A relay without the seven headers is not refused; the notice omits `cantus.tui`; the audit's part in the advisories; wording | P2 | fixed |
| K | `contract-items.md`, items 3, 8, 15, 28, 39, 55 | P2 | fixed |
| K | `/docs/oauth2-redirect` satisfies the token `/docs`; a second section that links the guide would fail two tests | — | dropped: both records name `/docs` on its own; the second is the wanted alarm for whoever adds such a section |

## The known issue (Q-4)

D46 names only `ALL_PROXY`. Two reviewers and the coordinating session found that other variables cause the same crash;
on 2026-12-23 the coordinating session agreed to widen the text and said it would tell the user. Measured in a pty with a
throwaway token, `cantus tui --auth-mode bearer`, macOS, Python 3.13:

| Case | Token on screen | Exit |
|---|---|---|
| no proxy, valid address (control) | no | 0, quit with `q` |
| `--url http://192.168.1.500:8765`, `--url http://localhost:abc` | yes | 0 |
| `--url localhost:8765`, `127.0.0.1:8765` (no scheme), `htp://localhost:8765` | no | 0, quit with `q` |
| `--url http://127.0.0.1:99999` (an `OverflowError`), `http://localhost:99999` (no crash) | no | 0 |
| non-ASCII token | yes | 0 |
| `ALL_PROXY`, `HTTP_PROXY`, `HTTPS_PROXY`, `https_proxy` = `socks5://…`, no `socksio` | yes | 0 |
| the same with `socksio` | no | 0, quit with `q` |
| `ALL_PROXY=socks4://…`, with and without `socksio` | yes | 0 |
| `HTTP_PROXY=http://127.0.0.1:abc` | yes | 0 |
| `NO_PROXY=localhost,fe80::/10` | yes | 0 |
| `SSL_CERT_FILE` names a missing file, or a file that is no certificate | yes | 0 |

Every row was run with `--auth-mode bearer`, and all but the `socksio` one with `api-key` too, with the same result. On the PyPI 0.7.0
(`bearer`) the invalid addresses, the non-ASCII token, `HTTPS_PROXY`, `HTTP_PROXY` with a bad port, `socks4`, `NO_PROXY` and
`SSL_CERT_FILE` gave the same. `SSL_CERT_FILE` was proposed
by the false-positive reviewer of stage 7; T-0054 does not list it yet. Not run: Windows' system proxy, which that
reviewer expects to end the same way. The raw outputs are local (`.scratch/t0042/tui-token/`).

## The second known issue (Q-5)

On 2026-12-23 the user decided to list it. Each case not marked "wheel only" was reproduced, in a pty, on the wheel of `b95ddbb` with `[serve,tui]` and
on the PyPI 0.7.0, both with Python 3.13 on macOS (httpx 0.29.0 and httpcore 1.0.9 beside the wheel); the two gave the same:

| The server's answer | `cantus tui` |
|---|---|
| ordinary answer over HTTP and over TLS, and a redirect to `/elsewhere` (controls) | runs; `q` ends it in 0.3 to 0.4 s |
| redirect to `about:blank`, `mailto:x`, a relative path of 65,531 characters, `http://xn--a/`, `//xn--a/` | ends by itself with a traceback, exit 0 |
| redirect to an absolute address or a relative path of about 70,000 characters, or to a host of 71 `é` | runs: these are handled (wheel only) |
| a corrupt record after the TLS handshake and the request | ends by itself, `SSLError`, exit 0 |
| 357 KB of gzip, 105 MB of JSON when unpacked, in a field the TUI ignores | `q` takes 1.9 s (0.7.0: 1.5 s) |
| the same amount as sessions to display | still running 60 s after the start, `q` without effect (wheel only) |
| one byte a second for 15 s on each of two requests | `q` takes 30 s |

Whether the crash screen shows the credential was measured with `--auth-mode bearer` and `api-key` and a throwaway value, on both
versions: with `api-key` and `//xn--a/` **it does, once**; in the other five cases that end the TUI, and with `bearer` in all six,
neither the value nor a part of it was there. The cause is in httpx: that address fails later than the others, in a
frame that holds a copy of the request's headers, whose text form hides `Authorization` and `Proxy-Authorization` only. The first wording of the entry
(`746c0f9`) said that no token was printed in the cases measured; the delta review found this one (K-1). Two `Ctrl+C` do not end
the TUI, with an ordinary server either (wheel only), so the entry tells the reader to close the terminal. Raw outputs and the
scripts are local: `.scratch/t0042/tui-availability/`.

## Delta reviews of the fixes

Fresh `harness-reviewer` invocations, one per fix commit unless a line below says otherwise, each on the fix diff alone and on the axes the findings came
from; same model, effort and version as above.

**First, `818014f..cf3d3eb`: 0 high, 3 medium, 17 low.** Fixed in `f99c284`.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| DR-1 | T1 told `cantus tui` users of a tunnel to put its name in `allowed_hosts` | med | fixed: with the credential a marked tunnel needs none |
| DR-2 | S1: "the opt-out alone gives 400" is false for a relay that rewrites `Host` to loopback | med | fixed |
| DR-3 | S1 read as if a tunnel needed no authentication | med | fixed |
| DR-4, DR-5, DR-8, DR-9 | Conditions missing: a valid credential, "the relay marked", the preflight on the serve page, the opt-out | low | fixed, both languages |
| DR-6, DR-7 | R3's list of opened routes is incomplete; `*` also lets pages run tools | low | fixed |
| DR-10, DR-11, DR-12, DR-13 | CHANGELOG: `GET` with an `Origin`, row keys, when the token is shown, which tests fail | low | fixed |
| DR-14 | `tool.md`: not only the handler's responses carry the headers; `docs/api` gets a dead link | low | fixed; the link is left: the generator rewrites none and the file had one before |
| DR-15, DR-20 | An ambiguous 「它」; one pane under two names; line wrapping | low | fixed |
| DR-16 | C1's example raises `TypeError` for a non-ASCII header | low | fixed |
| DR-17 | The 0.7.0 output has no record for the changed blocks | low | fixed: S8-3 ran on the final text |
| DR-18, DR-19 | The widened patterns have no cases; a `None` run hides its reason; a row the pattern does not match is skipped | low | fixed (the last one in `47c769b`) |

**Second, `cf3d3eb..f99c284`: 0 high, 0 medium, 9 low** (E-1 to E-9). E-1 to E-8 fixed in `47c769b` with the reviewer's wording: where
R3 and T1 hold, two CHANGELOG conditions, two sentences on the serve page, wrapping, DR-19's second half. E-9 = DR-17.

**Third, `f99c284..47c769b`: 0 high, 0 medium, 1 low** (F-1): the CHANGELOG said that with auth on "only" tests against open routes
fail; a missing path and a foreign `Origin` change too. Fixed with the reviewer's wording in `b95ddbb`, which
replaces those few characters and nothing else. Its review came later: an independent agent of the coordinating session
(`claude-opus-5-6`) read and ran the sentence while it verified PR #101 at `0df1a28` and found it right (its report, `criteria/report.md`,
is local to that session); the seventh review below read it as well.

**Fourth, `0df1a28..746c0f9` (the second known issue): 0 high, 3 medium, 1 low.** Fixed in the commit after `746c0f9`.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| K-1 | A redirect to `//xn--a/` puts the API key on the crash screen; the entry read as if these crashes were safe to share | med | fixed after running it: confirmed for `api-key` on both versions, not for `bearer` |
| K-2 | "`Location` cannot be parsed" is too wide: several unusable values are handled | med | fixed: examples that were measured |
| K-3 | "for a while" understates it: a slow server has no time limit, and `Ctrl+C` does not help | med | fixed; `Ctrl+C` was run |
| K-4 | The control on `/elsewhere` had no 0.7.0 output; the output of the 60 s case was not kept | low | fixed: both run again and kept |

**Fifth, `746c0f9..e39f988`: nothing on the CHANGELOG; 1 low** (L-1): the ticket and the stage-8 record still called earlier commits the
last to change a shipped file. Fixed in the commit that adds this line.

**Sixth**, on two sentences for the CHANGELOG that the coordinating session asked for (use `bearer` rather than `api-key` with a server you do
not fully trust; the startup crash shows the credential in both modes): 0 high, 0 medium, 3 low. M-1 (say that the server still
receives the credential), M-2 (more causes, by then measured) and M-3 (name the other issue) are fixed in `34ee4fc`.

**Seventh, `e39f988..34ee4fc`: 0 high, 1 medium, 3 low.** Fixed in `9a3f57e`.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| R-1 | An invalid IP or port in `--url` prints the credential too; the entry named two causes | med | fixed after running it |
| R-2 | "crashes at start" also covers the redirect, which contradicts the next entry | low | fixed: "cannot build its HTTP client" |
| R-3 | The dashboard sentence linked a section that does not say when `Host` is checked | low | fixed, both languages |
| R-4 | A docstring of `guide.py` did not follow the change | low | fixed |

**Eighth, `34ee4fc..9a3f57e`: 1 low** (T-1): "an invalid port" is wider than measured; a port out of range does not print the credential.
Fixed in `898fb6d` with the reviewer's wording. **Ninth, `9a3f57e..898fb6d`** (that wording, `--url` named first, and the rule that any
crash means the credential was shown): no finding.

## The independent verification of PR #101

On 2026-12-23 the coordinating session verified the pull request at `0df1a28` with agents of its own: no P0 and no P1. Its P2:

| Id | Finding | Disposition |
|---|---|---|
| A1 | More settings cause the token crash (`NO_PROXY`, a bad port, a file that is no certificate) | fixed: measured, written as a class, with a rule for every crash |
| A2 | The TUI page said that no tab ever prints a token, without the crash screen | fixed: one clause, both languages; the coordinating session made this exception to leaving `tui.md` alone |
| A3, A4 | Serve page: two sentences without their condition (`Host` on the open dashboard; loopback) | fixed, both languages |
| A5 | Guide: `api-key` names, the credential in J1's `curl`, the cost of `allowed_hosts` in M2, `[::1]` | fixed |
| B1 to B6 | Records and the PR text | fixed in the commit that adds this section |
| B7 | `guide.py`: an exempt fence before the first entry was accepted and not counted | fixed, with a case |
| B8 | Follow-ups without a ticket | listed in the ticket and in the final report |

Mutations and stage 8 were run again on `9a3f57e` after these fixes.
