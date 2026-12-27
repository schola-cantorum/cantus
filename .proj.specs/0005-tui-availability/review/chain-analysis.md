# Epic 0005 — vulnerability chain analysis

Close-out step 1 for epic 0005 (TUI availability), run on 2026-12-27 against `main` at `2e2979f`, after T-0057 (#122), the last ticket at that time; T-0069 and T-0070 came out of it. The rule is in
`docs/agents/review.md`, "Epic close-out: chain analysis". **Status on 2026-12-27: the user took the recommendations; each decision has its outcome below, those that came later (B to G) too. How the epic was closed is under "The closing".**

## Result

- **J16 (P2, new): one Tool call with a very large argument name can make the dashboards that watch slow `cantus serve` down for everybody, while that run is under their cursor, as the first row is at the start.** Its steps are asked for again at every refresh, and the server builds the whole answer each time. With three dashboards and a name of 50 MB, another client waited 98 % of the time, up to 2.5 s for one answer; on 0.7.1 1 %, where the dashboards themselves did not say `up`. With 200 MB the server answered nobody in time (check). T-0070, before 0.7.2. It needs a caller who may run Tools. Missed by the first version of this file and found by the coordinating session's check.
- **One chain that shows only across two tickets, J13 (P2).** T-0053 accepted that an `https` server can hold the keyboard for about 0.75 s per connection with a dear key exchange. T-0052 gave every request its own connection. So such a server now holds the event loop about half
  of the time, for as long as the TUI watches it: 19 of 40 key presses took over 0.3 s, the slowest 1.6 s. A server that keeps its connections open and does nothing else could do this to 0.7.1 once, at the start; a hostile one closes them, or renegotiates, and could do it to 0.7.1 for about a third of the time.
  So it is a known weakness that got larger, not a new one. `q` still works, but late. The conditions and the size are kept in T-0069.
- **Three chains that carry the credential away are wider than on 0.7.1:** J1 (K2, the system's proxy), J2 (K3, `[::1]`) and the new J3 (the name leads to another address). The cause is the same in all three: a new
  connection, and settings read again, at every request. The guide and the CHANGELOG told of J1 and J2; of J3 since T-0070.
- **K6, the crash that prints the credential, is closed for what the TUI puts there itself,** for every trigger that epic 0002 ran and for those T-0054 added. Two narrow ways are left: a server that sends the token back as a run id, before a trace request ends in a crash (J7), and whatever in `--url` is not masked: a login without `@host`, or a secret in the path or the query (J6).
- **K4, and K5 for the command, are unchanged; K7 is a little narrower** (the version field shows 24 characters of a value).
- **OQ-026:** for K8, K9 and K10 no condition holds by the readings the user confirmed, and for eight others none by the letter. **For K5 the condition holds by the letter:** "the way the client gets its credential changes", and since T-0052 the client reads
  the token at every request. Its risk is the same in `cantus tui`. For Python code with two clients it is wider. Decisions 4 and D.
- Nothing was found that is serious and not already described in public.

## Method and limits

- Inputs: the 65 numbered candidates of the eight security reports and four additions of their checkers (inventory below); the remarks of the `stage6.md`, `test-plan.md`, `challenger.md`,
  `reviews.md` and `contract-items.md` files, gathered by one agent that proposed 24 combinations (list below); the spec's trust boundary; epic 0002's chains.
- **Run** means run by the main session, on `main` and on 0.7.1 from PyPI with the same other packages, with a control; scripts, outputs, limits and the readings that were thrown away are in `reports/close-out/`.
  **Read** means in the code or a record. **Inferred** is said where it applies.
- Grades borrow epic 0002's scale: P1 is medium or higher with preconditions a careful student can meet, P2 the rest. Whether a chain needs a ticket depends on the boundary, not on the grade.
- **Two fresh-context reviewers** (`claude-opus-5-6`). One tried to refute the first version of this file with scripts of its own. It broke two claims, J7 ("not in any report") and J13 ("what 0.7.1 paid once"), found that J13's cost for each refresh was understated by half, that the
  proposed fix does not cover an `https://` proxy, two more ways to J2 on 0.7.1 and two more forms of J11; all were run again here with the committed scripts, and taken in. It reproduced J2 and the cause of J13 and found nothing that is serious and not public. The other checked the
  report and the retrospective against their sources; what it found on this file (J5's exit status, the readings of K9 and K10) is corrected too. The corrections were not reviewed again by them.
- **A reviewer of another model** (Codex, `gpt-6.3-astra`, effort high, started by the coordinating session) read the pull request at `7e246f3`. It ran nothing. What held is taken in: the second consequence of J6, K5 in Python, S7-6, J13 behind a proxy, J11 with T-0055's C7, and the narrower wording of J9, J12 and J15.
- **The coordinating session** checked the same commit with five verifiers and a second one for each finding. It ran most of the committed scripts again with the same results. From it are J16, the cheaper forms of J9 and J15, the secret in the path or query of `--url` (J6), and what is left of J13 after the fix. J6, J9, J15 and J16 were run again here with committed scripts; what is taken over without that is marked (check).
- **The corrections** that came of these two were read by one more fresh-context reviewer (0 high, 6 medium, 14 low, all taken in). The fixes after that were not reviewed again.
- Not run: Windows, Linux, a second machine or user account, a real proxy product, a real change of the system's proxy, a real change of a name, a terminal other than tmux, other versions of Textual or httpx.

## Trust boundaries

The spec has one paragraph (`spec.en.md:309-314`). It gives the first two rows. The third is epic 0002's T5, which this spec does not have; the last is asked by the task of this close-out.

| Boundary | Chains that cross it |
|---|---|
| T4a. A server, or anything between it and the TUI → the user's keyboard, memory, CPU, terminal | J13, J15; S7-6 on old Pythons; J14 does not reach far enough to matter |
| T4b. A caller of Tools → which run the watcher believes they read | J9, J11; J10 |
| T5. The credential → someone other than the server the user means | J1, J2, J3, J4, J6, J7, J8 and K5 |
| T6. A watching TUI, or a caller of Tools by way of it → the server's availability | J16; not J12 |

## Chains that move the credential

| Id | Chain | `main` | 0.7.1 | What users are told | Grade, recommendation |
|---|---|---|---|---|---|
| **J1** (K2) | T-0052 C-2 (proxy settings read at every request) + K2 (an `http://` server is asked through the proxy, on `127.0.0.1` too). A system proxy that is switched on while the TUI runs gets the token at the next refresh. The TUI's own line for a bad proxy setting asks to "check" it, and a repaired proxy leads to the same place | **run:** proxy in the environment: gets the token; system proxy switched on later: **gets the token**; with `NO_PROXY=127.0.0.1`: nothing | **run:** the same in the environment; switched on later: nothing | `CHANGELOG.md:74`, the guide `:30-33`, `docs/site/tui.md:142`; the page warns against repairing the proxy (`:40`), the line of the command does not | P2, **wider.** Under OQ-027; decision 2 |
| **J2** (K3) | T-0052 (a connection per request) + K3 (`localhost` tries `[::1]` first). A program that takes `[::1]` on the port gets the token | **run:** before the start and while it runs: gets the token; `--url` with `127.0.0.1`: nothing | **run:** before the start: the same. While it runs: nothing as long as it refreshes every 2 s, **but the token after a pause of 8 s, after a Tool that takes 7 s, or with `--poll-interval 7`**: the connection is new then too | `CHANGELOG.md:75`, the guide `:34-36`, `tui.md:143` | P2, **wider**, in that it needs no pause and no slow Tool. Under OQ-027; decision 2 |
| **J3** (new) | T-0052 C-6 (a name lookup per request) + an `http://` URL with a name. When the name leads elsewhere while the TUI runs, the new address gets the token. With `https` the certificate protects (read) | **run** (lookup replaced): gets the token | **run:** nothing every 2 s, the token with `--poll-interval 7`; after a pause or a slow Tool as in J2 (inferred) | that a lookup that fails shows "unreachable" (`CHANGELOG.md`, "變更"); not this | P2, **wider**, no entry holds it. Whoever can change what the name leads to can often read plain `http` anyway (inferred). Decision 2 |
| **J4** (K4) | the server stops, another program takes the port and gets the token, which works again when the server is back | **run:** as described; with auth `none` nothing secret is sent | **run:** same | `CHANGELOG.md:75`, `tui.md:143` | P2, unchanged. Under OQ-027 |
| **K5** | the TUI reads the variable of the own server and sends it to whatever `--url` names | **run:** same | **run:** same | `tui.md:144` | P2, unchanged for the command. **In Python it is wider:** a client that is still in use sends a second server's token to the first server once the variable has changed; 0.7.1 read it once (`reports/T-0057/contract-probe-*.txt`, the guide N5, `:483-487`). Decisions 4 and D |
| **J6** | T-0054 S3: `http://stu:12345` has the host `stu` and the port 12345; so has `http://stu:12345/ab@host`. **(1) The token goes to a machine called `stu`,** at every refresh and without any crash, if that name leads somewhere. The same with such a mistake in the address of a proxy. **(2) After a crash** (S2, or any other) the report shows what is not masked: a login without `@host`, or a secret in the path or the query of `--url` | **run** (1, lookup replaced): the machine `stu` gets the token in all three forms; the control with a right login: nothing. **Run** (2): `12345`, and a secret in the query, in the report; in the path (check) | **run:** the same, and the proxy's password in the report too | nothing, and more than is true: `CHANGELOG.md:69` says that a crash no longer prints passwords in `--url` | P2, low: a typing error in a form of login, or a kind of secret, that `cantus serve` does not use. Decisions 3 and B |
| **J8** (K7) | a server repeats the credential in a field, and the TUI draws it | **run:** on all five tabs and in the reason of a `401`; the version field only in part, 24 of 43 characters | **run:** all of it everywhere | `CHANGELOG.md:76`, `tui.md:77`, `:141` | P2, slightly narrower. Under OQ-027 |

J1 to J4 share one fix with the directions the user chose on 2026-12-25 for K2 and K3 (OQ-027): an address of this computer is asked directly, and `localhost` tries `127.0.0.1` first. That would end J1 for a local server and J2 while
the server is up. J3, J4 and J8 need a decision of their own.

## Chains inside the TUI, and between it and the server

**J13 (P2; T4a).**

1. T-0053 D2-2: a TLS server with a trusted certificate can ask for a Diffie-Hellman group of 10,000 bits. The client's half costs about 0.75 s of the event loop. Accepted as "for each connection, as in 0.7.1" (`reports/T-0053/test-plan.md:97`).
2. T-0052: every request has a connection of its own. A refresh makes two, and one more for the run under the cursor. The note under C-6 speaks of the cost of a handshake as time, not as time without a keyboard.
3. So a refresh costs about 2.2 s without the keyboard, more than the default interval of 2 s, in three pieces.

**Run.**

| | `main` | 0.7.1 |
|---|---|---|
| 40 key presses in a terminal, the server keeps connections open | 19 over 0.3 s, slowest 1.63 s | 1 over 0.3 s, at 1.58 s |
| the same, the server closes each | 19 over 0.3 s, slowest 1.55 s | 13 over 0.3 s, slowest 2.39 s |
| the event loop, the server keeps connections open | held 48 % of 14 s, up to 0.77 s at a time; up to 1.6 s and 58 % when two exchanges run one after the other (check) | nothing after the start |
| the same, the server closes each | held 48 % of 14 s | held 37 % of 30 s |
| control: the usual key exchange | none over 0.11 s; nothing held | the same |

The client's own share of one exchange is 0.744 s with both sides in one thread (`exchange-main.txt`), so neither the harness nor the server's work explains it. With `r` pressed every 2 s during the measurement, some presses fell into a running refresh and did nothing: 4 refreshes, not 7. In the first row the TUI had not yet drawn
its first answer after 2 s.

**Bounds.** The figures above are for the servers in the table. An `https://` proxy that the environment names is a case of its own, with an `http://` server too. T-0069 keeps the conditions. `q` and every key work, late. No memory, no secret. The spec promises 1 s only for the servers it names (AC-17, AC-18), so no criterion
is broken. The requirement's goal is: "against any server within D2–D5, a key press takes effect within 1 s" (`requirement.md`, M4). **Against this server M4 is not met. T-0069 is the ticket for it.** A server that renegotiates holds 0.7.1 as well, 40 % of the time over one connection (check). The CHANGELOG's sentence about answers that stop the keys was brought up to date with T-0069.

**Recommendation:** a ticket. The likely fix is a client that does not offer finite-field DHE: it offers four such suites today, and without them the exchange ends at once with `NO_SHARED_CIPHER` (run). Two things for that ticket: a server that has nothing else would no longer be reached; and the TLS **to an `https://` proxy** is set up by
httpcore with a context of its own, so there the hold stays, 0.74 s (run). **What is left after the fix** is recorded in T-0069, with the repair that was chosen. Decisions 1 and G.

| Id | Chain | `main` | 0.7.1 | Grade, recommendation |
|---|---|---|---|---|
| **J5** (K6) | a bad setting, a broken redirect or a broken SOCKS proxy → crash → token and passwords on the terminal, status 0 | **run, the same 8 ways:** no secret in any; 7 end with status 1, and the redirect no longer ends the TUI | **run:** the token or a password in all 8, status 0 | **closed** by T-0054 and T-0053, for what the TUI itself puts into the report; the rest is J6 and J7 |
| **J7** (T5) | J8 (the server sends the token back) + a crash (S2) → the token in the report. T-0054 DR-4 (`reports/T-0054/stage6.md:87`) says that a crash of a trace request prints the run id in full | **run:** in the report when the token is the **run id** and a trace request breaks off; in no other field, 5 of 5 | **run:** the same, and through other fields in 3 of 5 | P2, low, narrower. The server has the token already; the harm is a report that is shared. `tui.md:43` and the CHANGELOG tell people to read a report first. Decision 3 |
| **J9** (T4b) | a caller chooses the argument names of its run, and the TUI has limits: 1 MiB for an answer (T-0053), 500 characters for a value (T-0056) → the caller decides what of its own steps the watcher can read | **run, three forms,** the call answered 500 each time: (a) a name of 1.1 MB: `response too large`; (b) a name of 500 characters hides the names that are sorted after it, and the title says `long text cut`; (c) spaces and the text of a step in a name make **a line that reads like a real, successful step** above the real one, once the width fits | **run:** (a) and (b) show everything; (c) the same | P2. (a) and (b) are new with this epic and visible; the spec accepts (a) (`spec.en.md:310-312`). (c) is not new, not visible as false, and is T-0056's S-09, which a caller can do too. Only the caller's own run is misread, but see J16. Decisions 3 and C |
| **J10** (T4b) | `cantus serve` runs a Tool in its own event loop + the 5 s deadline → while a Tool runs for 14 s the Dashboard cannot be refreshed | **run:** `/introspection timed out`, keys work, up again afterwards | **run:** `server unreachable`, a wrong reason | not a chain of its own: an honest slow Tool does it. `main` is better. An input for epic 0003 (async core), which decides how `serve` runs a Tool. Nothing here |
| **J11** (K18; T4b) | the server's list holds 100 runs, and a call whose body cannot be read is noted as a run and never closed → a caller decides what the watcher sees of the past | **run, three forms:** 105 more calls push the watched run out, and the Inspector goes to the first row, with the right header and no notice; a call and 100 others take 0.1 s, so between two refreshes a run can come and go unseen; after a body that is no JSON, Health says `running 1` and the Tool is marked as in use, although it never ran. **Inferred, not run:** calls that go on push out every run before its steps have come, so the Inspector can stay at `(loading…)` (T-0055 C7) | **run:** the same three | P2, low, unchanged: `cantus serve` does this. It needs a caller who may run Tools. K18 had left "a watching TUI" to this epic. Decisions 3 and C; the third form is an input for epic 0003 |
| **J12** | a connection per request + a short interval | **run:** as many connections as requests, 10 in 10 s at the default, 1907 at `0.01` | **run:** about as many requests (1980 at `0.01`; `main` 1906), no new connection | crosses nothing: who can do this can send requests anyway; the shortest interval is longer than before (T-0068). Nothing |
| **J14** (T4a) | 1 MiB of dear JSON in all three answers + every pane full (T-0053 `stage6.md:154`, T-0056 A-1, T-0055 C4) | **run in the pilot:** longest hold 0.09 s, 5 % of the time; what the terminal costs is not in it | **run:** 0.10 s, 5 % | the sum is no more than its parts for this shape. The slowest known shapes were measured by T-0053 (up to 1.1 s, one result) and T-0056 (0.92 s) alone and **not** together. Nothing |
| **J15** (T4a) | the mouse selection stays at its place (T-0055) while a refresh changes the text below it → `Ctrl+C` copies what the server put there last | **run in the pilot,** with a selection set by the script and Textual's own clipboard, no mouse and no terminal: copies the new text | **run:** same | P2, low, not new, not named in any record. **With several lines of Dataflow marked,** each copied line begins with a label of the server, and the line breaks are real (run): pasted into a shell they could be commands (inferred). Control characters within a value are escaped (read). Decisions 3 and C |

**J16 (P2, medium at most; T6, and through it every client of the server).** J9 + J11 + J12.

1. `cantus serve` keeps the argument names of a call and builds the whole answer anew for each request, partly in its event loop (`cantus/serve/introspection.py`, read).
2. T-0053: the TUI takes 1 MiB and closes the connection. 0.7.1 took the whole answer, was busy with it itself, and so asked rarely (inferred: with 50 MB its dashboards never said `up`).
3. T-0049 and T-0055: every refresh asks for the steps of the run under the cursor. At the start that is the first row, and calls that push older runs out can bring any run there (J11).
4. So one call with an argument name of many megabytes costs the server that work again and again, every 2 s and for each dashboard, for as long as the run is under the cursor. The caller need not stay.

**Run,** a real `cantus serve` with `bearer`, real dashboards at the default interval, `/health` asked by another client for 10 s. The name is made of the character U+007F, which is several times as long when it is shown; no other text was tried here:

| Argument name | Dashboards | That run is | `main`: waiting, slowest | 0.7.1: waiting, slowest | Dashboards that say `up`: `main`, 0.7.1 |
|---|---|---|---|---|---|
| 50 MB | 0 | - | 0 %, 0.01 s | 0 %, 0.01 s | - |
| 50 MB | 1 | under the cursor | **38 %, 0.87 s** | 0 %, 0.01 s | 1 of 1, 0 of 1 |
| 50 MB | 3 | under the cursor | **98 %, 2.45 s** | 1 %, 0.06 s | 3 of 3, 0 of 3 |
| 50 MB | 3 | in the second row | 0 %, 0.01 s | 2 %, 0.12 s | 3 of 3, 3 of 3 |
| 10 MB | 3 | under the cursor | 16 %, 0.34 s | 0 %, 0.04 s | 3 of 3, 0 of 3 (a late start: `up` comes after 8 to 10 s and stays, check) |
| 200 MB (check) | 3 | under the cursor | **100 %, 54 s** | not run | 0 of 3 |
| one letter (control) | 3 | under the cursor | 0 %, 0.01 s | 1 %, 0.07 s | 3 of 3, 3 of 3 |

With 200 MB all three Inspectors say `timed out`, and the server had not ended 15 s after it was told to (check).

So 0.7.1 is not safe from such a run: with 50 MB the watcher's own dashboard never says `up` there (within 40 s, check), and the server is spared by that (inferred).

**Bounds.** The caller must be allowed to run Tools, and could block the server with a slow Tool as well (J10), but would have to go on calling. With a name of 1.2 MB nothing is noticed (check). It ends when the dashboards pause (check), or another run is under the cursor (run). The Inspector says only `response too large`, so nobody sees that
their own dashboard is the cause.
**Recommendation:** a ticket before 0.7.2. The steps of a run that has ended do not change. So: **after `response too large` or `timed out` for the steps of a finished run, ask again only on `Enter` or a new selection.** To stop after `response too large` alone is not enough: with a larger name, or on a busy machine, the request times out, and every refresh asks again. A prototype with both ended it with 200 MB as well: 0 %, 3 of 3 `up` (check). The cost: steps that timed out once for another reason, such as a slow Tool, then need `Enter`.
The first request of each dashboard remains; only a limit in `cantus serve` for what it keeps of a call bounds that, which is for epic 0003. **Decided: T-0070, before 0.7.2** (decision A).

**Done in T-0070** (#128), in the TUI. For the steps of a run that has ended no refresh asks again after such an answer, and after such an answer none asks, for any run, while the server gives no list either: its row can be old then, which this file had not seen. What stays, with its size, and the evidence: the ticket and `reports/T-0070/`.

## OQ-026: does a condition hold on `main`?

`conditions-main.txt` differs from T-0059's output only in line numbers, one more page searched (the 0.7.2 guide), and lines that were read again here. `cantus/serve/` differs from the 0.7.1 tag only in `channels/_realtime.py` (T-0066), and
`docs/site/protocols/` not at all.

| Chain | Holds? | Why |
|---|---|---|
| K1's remainder, K17, K22, K23 | no | the serve page is that of 0.7.1 and names all four |
| **K5** | **by the letter, yes** | "the way the client gets its credential changes (OQ-027)": from the environment as before, but at every request and no longer once (T-0052, guide N5). What the command does is the same (run). "A page recommends watching several servers": no, the guide says how to keep two clients apart |
| K8 | no, by the reading the user confirmed | the flag, `/events` and persistence are unchanged; no new page shows both |
| K9, K10 | no, by the readings the user confirmed | no new page recommends a relay without authentication, no relay was measured to carry a mark, no page shows a student's route behind a tunnel without a check of its own; OQ-011 is open. `conditions.py` does not search for "reverse proxy", so the Discord page was read by hand: its sentence still says to keep bearer on |
| K11 | no | the opt-out is unchanged; the new hits on containers are about Discord and `h11` |
| K12 | no | no ticket limits or generates tokens; the repository has no issue |
| K15, K16 | no | `_guard.py` and the `GET` routes are unchanged; no page shows a student's `GET` route that changes state |

The table is read by a person before the release anyway (OQ-026, "Revisit when"). The other chains of epic 0002: K13, K14, K19, K21 do not touch the client; K20 is about the 0.7.1 guide. The `h11` stall of `cantus serve` (known issue, `serve.md:208`) is unchanged: T-0053's check protects
the client only, and a TUI that watches a stalled server says `timed out` (inferred from J10).

**OQ-027** is not due yet: no epic has entered stage 1 or 4 since 0.7.1. T-0068 joined this epic after its stage 4 without a stage of its own. The next to reach one is `0003-async-core`, at its stage 4.

## Decisions of the user

The numbers and the letter A are those of the evidence report, which has all eight. On 2026-12-27 the user was asked 「Epic 0005 的八項收尾決定都照建議嗎？」, below a table of the eight with recommendations, reasons and what happens without a decision, and answered 「都照建議」, in this close-out's session. On the same day, in the coordinating session, on J13: 「J13 照建議開票，在 0.7.2 之前修好」. On J16, in the coordinating session, the same day: 「「超大紀錄拖慢 server」這個問題，要照建議開票，並在 0.7.2 之前修好嗎？」, after being told that it needs somebody who may run Tools, that 0.7.1 is hardly affected, that the TUI would no longer ask again by itself for a run that was too large, and that it starts after T-0069; the answer: 「照建議開票」. None of them approves a merge.

| # | Decision | Outcome |
|---|---|---|
| 1 | **J13:** a ticket, and does 0.7.2 wait? | T-0069, in a session of its own; 0.7.2 waits for it |
| 2 | **J1, J2, J3:** does OQ-027's exception cover the wider form and J3? | yes; a small epic of its own after 0.7.2. In OQ-027, whose deadline (the first epic that enters stage 1 or 4) stays |
| 3 | **J6, J7, J9, J11, J15:** accept, on conditions? | accepted **as the question and this file then told them**: OQ-028. The question named J6 as a password left in a report, J7, and J9 as "the steps of one's own run cannot be seen"; for J11 and J15 it referred to this file. What came to light later is B and C, accepted afterwards |
| 4 | **K5:** its condition holds by the letter; how is it read? | stays accepted **for the command**. Of the condition in OQ-026 only the first half is read anew: the place the client gets its credential from changes, or it is meant to send it anywhere but to `--url`. The second half, "or a page recommends watching several servers", stays as it is. J1 to J3 are accidents of the network and held by OQ-027. The user agreed to keep it accepted; this wording is the analysis's |
| A | **J16:** a ticket, and before 0.7.2? | T-0070, before 0.7.2, after T-0069 |

## The later decisions, B to G

Found after the first answer, or not told in its question. They were put to the user in this session, each with its recommendation, together with the list in the pull request at `ff8c821`. The user, on 2026-12-27: 「其餘未決的也都照建議接受」. So all six are accepted as recommended; the terms of B and C are in OQ-028, of D in OQ-026. This answer approves no merge.

**The closing.** The user agreed to it as decision 8 (「以上記錄後關閉 epic」, 「都照建議」). Its conditions were checked on 2026-12-27 on the branch of T-0070: decisions B to D are recorded (below, in OQ-026 and OQ-028); the ticket file of T-0069 is on `main` with status `done` (#126), and that of T-0070 comes with the same pull request as this line (#128). The comparison of the merged pull requests with the tickets on `main` (`docs/agents/workflow.md`, "Epic close-out") can only be made after the landing; the coordinating session makes it then. **Epic 0005 is closed with the landing of that pull request and that comparison.** The security findings of the last two tickets were read against the chains above when T-0070 was reviewed (`security-T-0069.md`, `security-T-0070.md`): those of T-0069 belong to J13; those of T-0070 to J16 and J9, and to the texts on J3 and J6. No new chain.

**G, its size.** The first text spoke of about 0.35 s for a connection only. T-0069 then measured that this is about half of the time (54 %), and that a self-signed certificate named in `SSL_CERT_FILE` can count as a certificate authority that the computer trusts, which that chain needs. The user was told that afterwards, in the coordinating session, and answered on 2026-12-27: 「都照建議，繼續做」. The same answer covered a rule against renegotiation, which T-0069 had then. The user later chose another repair for T-0069; G was accepted as it was described then, and T-0069 has the present description.
In that session the user had also accepted B to G: 「都接受並核准合入」. The merge that this names is the coordinating session's to make, on the conditions of its question.

| | Decision | Recommended, and accepted | What was said to happen without a decision |
|---|---|---|---|
| **B** | **J6, the rest:** the token goes to a machine with the user's name after a typing error, and a secret in the path or query of `--url` stands in a crash report | accept with J6. Refusing such addresses would refuse legal ones with an `@` in the path. Comes back when a page shows a login in `--url`, or a ticket changes how a URL or a proxy's address is read, masked or used | the epic cannot close |
| **C** | **J9, J11, J15, the cheaper forms:** a name of 500 characters hides the names after it; a line that reads like a step; calls that go on can keep the Inspector at `(loading…)` (inferred); several copied lines that each begin with the server's text | accept, with wider conditions (OQ-028) | the epic cannot close |
| **D** | **K5 in Python:** with two clients in one process, a second server's token also goes to the first; not so in 0.7.1 | accept: the guide (N5) and the CHANGELOG say it, with the way around it. It can then join the work of OQ-027 | K5 stays reopened for Python, and the epic cannot close |
| **E** | **S7-6:** on Python 3.10.0 to 3.10.6 one number of 1 MiB holds the TUI for about 10 s, as in 0.7.1 (`reports/T-0053/test-plan.md:92-94`; T-0053's session accepted it) | accept until v0.8.0, planned to need Python 3.12 | a limit the user does not know of |
| **F** | **Readings nobody asked about:** AC-01 ("a reused connection" became "a second request", T-0052); the half second of AC-08 that no test waits; the screens of AC-17 to AC-19 that were not kept | accept | departures without an approval |
| **G** | **What is left of J13 after T-0069** | accepted on 2026-12-27 as described then; replaced by what T-0069 records, which the user accepted with pull request 126 (T-0069, Comments) | - |

## Text to correct before 0.7.2

Nothing under `CHANGELOG.md` or `docs/` was changed by the close-out. **Both were corrected with T-0070** (#128), on the TUI pages too. The table and its line numbers show the state before.

| Where | Now | Should say |
|---|---|---|
| `CHANGELOG.md:69` | a crash no longer prints the token it sent, "以及 `--url` 與 proxy 網址裡的密碼" | not when the login in `--url` lacks `@host`, or for a secret in the path or query (J6); and the run id case (J7) |
| `CHANGELOG.md:75`, the guide `:34-36` | `localhost` and a port that is taken over | also: when the name in an `http://` `--url` leads elsewhere while the TUI runs, the new address gets the token (J3) |

## Finding inventory

Candidates by report. "In the ticket" means fixed, dropped with a reason or refuted there, and read again here without finding a partner.

| Report | Items | Feed a chain | Others |
|---|---|---|---|
| T-0052 | C-1 to C-9, two of the checker | C-2 → J1; C-6 → J2, J3, J12, J13; C-1 → J5 | C-3 text fixed; C-4, C-5, C-8 floors and extras; C-7 accepted, gone; C-9 refuted; the checker's token on the client fixed (J5), its count of sockets corrected. Its two hand-overs to T-0054 (a client is built, and so can fail, at every request; a token with a line break in `FetchResult.error`) are done there: exceptions leave clean, and such a token is refused |
| T-0053 | S7-1 to S7-7, one of the checker | S7-7 → J1 (the token has gone out in clear by the time `302` shows; the page says so); S7-6 → decision E, accepted until v0.8.0 | S7-1, S7-2, S7-3 fixed; S7-4 accepted; S7-5 bounded later at 4096 header lines (`reports/T-0053/stage6.md:153`); the checker's is T-0056's, fixed |
| T-0056 | S-01 to S-11 | S-03, S-09, S-10, S-11 (what the watcher can miss) were read with J9 and J11: a caller of `cantus serve` controls argument names only. For S-09 that is enough: J9 (c). S-03, S-10 and S-11 stay with a hostile server, which can lie anyway | S-01, S-02, S-05 fixed; S-04 accepted; S-06, S-07, S-08 refuted, S-08 is part of J11 |
| T-0049 | C1 to C6 | C5 → J3's neighbour: lookups that never end fill threads, bounded; C6 → J4 | C1 done in T-0055; C2 → J5, done in T-0054; C3, C4 fixed |
| T-0055 | C1 to C9 | C1 → J15 (what is left of a selection); C4 → J14; C6, C7 → J11 | C2 fixed; C3 measured later; C5 accepted; C8, C9 text fixed |
| T-0054 | S1 to S6 | S2 → J6, J7; S3 → J6; S1 → J7 (what is left of it) | S1 fixed; S4, S5, S6 text or kept |
| T-0068 | C1 to C6 | C5 → J12; C1 (a login in the frames of `run_tui`, seen only by tools that print variables) was read with J6 | C2, C3, C6 kept; C4 fixed |
| T-0057 | F1, F2, F4 to F12, X1 | F1 → J1, J2; X1 → J8; F2 → J7 for a client of one's own | F4 to F7, F9, F10, F12 text fixed; F8, F11 refuted. F3 is not in the table: the report says in words that one more point was about wording |

9 + 7 + 11 + 6 + 9 + 6 + 6 + 11 = 65 candidates, and four additions (two in T-0052, one each in T-0053 and T-0057).

**The 24 combinations** proposed from the stage-6 files and the plans, in the order of that list: 1 → J2, J4. 2 → J1. 3 → J1. 4, 5 → J6. 6 → J7 (by the run id; DR-3 itself has no known trigger). 7 → K5. 8 (a login and tools that store variables or logs) → J6's
neighbour, needs a tool the student adds. 9 (an `httpcore` that names its events otherwise: the request goes out before it is refused) → the token goes to the server the user named; no boundary; read. 10 → **J13**. 11 → J14. 12 (a SOCKS proxy chooses when the TUI ends, with a long
run id in the report) → J7; the text is escaped. 13 → J15. 14 (silent resolver, then `q`: the prompt comes late) → disclosed, `tui.md:67`; read. 15 (a client of one's own stops the refreshes silently) → the student's own code; guide A2. 16 → J11. 17, 18,
19 (what is left out, an imitated line, look-alike names) → a hostile server can lie without them (`tui.md:111`); a caller of Tools can imitate a step, J9 (c). 20 ("no recorded steps" when the server was not reached) → disclosed, `tui.md:94`. 21 → J9. 22, 23, 24 (many connections, a held key, no pause after a time-out) → J12, and with large steps J16.

## 給使用者（zh-TW）

- **新找到的一條（J16）**：有人呼叫 Tool 時用了非常大的參數名稱，只要那個 run 在游標所在的列（例如清單第一列），每個正在看的 dashboard 每次刷新都會重新要一次它的步驟，讓 `cantus serve` 對所有人變慢。有三個 dashboard、名稱 50 MB 時，別的 client 有 98% 的時間在等，最久 2.45 秒；0.7.1 是 dashboard 自己先卡住，server 幾乎不受影響。前提是那個人本來就能呼叫 Tool。你決定在 0.7.2 之前修，已由 T-0070 修好；還剩下什麼，寫在那張票裡。
- **J16 要怎麼修才夠**：不只「太大」時要停止自動重新要，「逾時」時也要；名稱到 200 MB 時，server 幾乎沒有回應任何人（協調 session 量測）。
- **J13**：惡意的 `https` server 可以用很花時間的加密計算，讓按鍵很慢才有反應；在這次量測的情境裡，大約是一半的時間。0.7.1 也有。條件與程度以 T-0069 的紀錄為準。已由 T-0069 在 0.7.2 之前修好。
- **token 的去向**：因為每個請求都重新連線、重新讀設定，「執行中才打開的系統 proxy」「執行中才佔用 `[::1]` 的程式」「執行中名稱改指向別處」這三種情況，現在的 `main` 都會把 token 送過去；0.7.1 只要一直正常刷新就不會（暫停過，或 Tool 跑太久時也會）。三種都已寫在升級指南與 CHANGELOG 裡（第三種由 T-0070 補上）。
- **當掉時印出 token 的問題修好了**：0.7.1 的 8 種觸發方式都試過，現在一個都不會印出來。剩下的是 server 自己把 token 送回來（J7），以及網址裡沒有遮住的內容（J6）。
- **你已經決定的（2026-12-27）**：編號 1 到 4 與 A，結果在上面的表。
- **後來才查到的 B 到 G**：你在 2026-12-27 回答「其餘未決的也都照建議接受」，全部接受。
- **關閉**：你已同意，條件也都確認過。epic 0005 在 T-0070 的 PR（#128）合入 `main`，並由協調 session 核對過已合入的 PR 與票之後關閉。
- **G 的大小**：這裡原本寫的是 2026-12-27 當時的說明；T-0069 後來改用另一種修法，現在的條件與程度以 T-0069 的紀錄為準。
