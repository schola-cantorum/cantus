# Epic 0006 tickets: rules shared by every ticket

Read this before starting T-0085 to T-0089 under `.proj.tickets/0006-token-recipient/`. It was written at stage 4, after the review, and checked by `harness-challenger` (verdict: conditional; section 7). It is no part of the reviewed spec. The spec, the matrix and the requirement stay frozen; where a reading below differs from their words, the reading holds.

## 1. Order and process

- **One after the other:** T-0085, T-0086, T-0087, T-0088, T-0089. They share `cantus/tui/client.py`, so no two are worked on at the same time; `blocked_by` says so.
- **T-0080** (`cantus tui` leaves without a crash) lands first. It gives the `cantus` script and `python -m cantus` a new entry, `cantus.cli._command()`, and leaves `main()`, `run_tui()` and the options of `tui` alone, so it changes no line that T-0085 or T-0087 change (read in its plan at `a2428a5`). It is not in `blocked_by`: its file is not on `main` yet.
  What meets: T-0080 wants "one whole traceback" after a crash, which is our report without variables from T-0085 on; the paragraphs of the TUI page about status and crashes; `cantus/cli.py`, in different functions.
- **A reading becomes an acceptance criterion** of its ticket, with the id of the finding, and a row of the test plan that tries the adverse input named in the last column of section 2 (`docs/agents/review.md`, "Adjudication"). A reading marked "deviates" is shown to the user with the pull request of the specs.
- **Pages travel with behaviour,** in both languages, each ticket for its own rows of TR-70, TR-71 and TR-76. T-0089 reads the whole.
- **Contract list.** Each ticket keeps a list of every changed public behaviour in its Comments, also of what section 4 of the matrix does not name. T-0089 builds the CHANGELOG and the guide from it. Beside section 4 it has at least:
  - Who raises what for a refusal: `ValueError` from `IntrospectionClient` only; one line and `SystemExit(1)` from `run_tui`; status 1 and a report that holds the text from a `CantusTUI` that makes its own client (T-0087).
  - The computer's own address in the network, its own name and `0.0.0.0` count as another computer: with a token over `http://` they are refused, and `127.0.0.1` is the way (T-0087).
  - A proxy that somebody uses on purpose for `127.0.0.1` or `localhost`, such as `ssh -D` or a debugging proxy, is passed over: the address now means the own computer, and no option brings the proxy back. For a server at the other end of `ssh`, forward its port with `ssh -L` (T-0086).
  - The LEFT-OUT line; messages in a report are masked and escaped; Textual's log gets the type of an error only (T-0085, T-0088).
  - A number that holds the token is masked in a column for counts as well (T-0088).
  - `--a` is no longer short for `--auth-mode` (T-0087; item 11 of section 4).
  - On Windows, how much later `localhost` answers when the server listens on `[::1]` only, once T-0086 has measured it.
- **Tests of 0.7.2** that a row changes on purpose are listed in the test plan with the row. Every other test of `tests/tui`, `tests/cli` and `tests/docs` at `2580608` stays as it is and passes: that is what "as 0.7.2" means (V2-18). A run of `tests/tui` on an early prototype was stopped after 60 failures; those that were read combine a token with a login, a proxy with this machine, or a name with `http://`.
- `prototype.diff` is no starting point for the code.

**Answered by the user, 2026-12-29: Q3 and Q4,** relayed by the coordinating session. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, below a table with row 8 「用自己的區網 IP 連自己，當成別台電腦」 and row 9 「`localhost` 連上過 `127.0.0.1` 之後，不再試 `[::1]`」. Answer: 「核准合入，九題都照建議」.
This replaces "waiting for the user" at Q3 and Q4 in `requirement.md` and in the spec. Row 9 says "connected"; that a deadline without any connection counts as well (reading 1) was not in it.

**Test plans.** By the same answer the committee settles the test plans of T-0085 to T-0089, until epic 0003 starts (「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」, in T-0079), within the limits of `docs/agents/workflow.md`, stage 5. The ticket's plan quotes the words.

**Answered by the user with the merge of the specs pull request (#136), 2026-12-29,** relayed by the coordinating session. Question: 「要照建議接受一和二，並核准在上述條件下合入 PR 138、139 和 136 嗎？」. Answer: 「都照建議並核准合入」. Part one, "epic 0006 升級到 0.7.3 後的改變", had a table of the visible changes and:

- **The breakdown, its order, no split:** 「五張票照順序做，不拆 epic」.
- **Reading 1:** 「連 `127.0.0.1` 等到逾時，也算「不再試 `[::1]`」」.
- **The risks named below and the readings marked "deviates":** 「接受上述風險，以及 spec 定稿後的六處文字調整」. The risks as they were named: 「server 停掉後，搶到同一個 port 的程式仍會拿到 token」; 「`127.0.0.1` 還沒連上過時，`[::1]` 上的程式仍可能拿到 token」; 「加了旗標後，同網路的人看得到 token」; 「太短、被拆開或換過編碼的 token 不會遮住」.

**Not named to the user yet:** the other rows of the tables in `requirement.md` and in section 6. T-0089 puts them to the user by name before the epic is closed.

**The two facts, 2026-12-29,** relayed the same way: 「A 有可能，但可以不要」 (a teacher watches a class server over `http://` with a token in the local network) and 「B 不會」 (several people logged in at once on one class computer). So the refusal by default stays as specified, and the risk of K4 stays accepted; it opens again when a class uses such computers. Teachers are told about the flag with 0.7.3.

## 2. Readings that settle findings of round 2

"Clarifies": the frozen text allowed it. "Deviates": it says something else.

| # | Reading | Kind | Findings | What it lets through, and the input that shows it |
|---|---|---|---|---|
| 1 | **The deadline counts as "not refused".** After an attempt at `127.0.0.1` that the deadline ended, this client never tries `[::1]`, **also when it has never been connected there.** Only a request that the caller cancels, or `aclose()`, decides nothing | deviates from TR-19; wider than Q4 as the committee was asked | C2-1, V2-1, K2-1, R2-9 | A server on `[::1]` only, on a computer that drops packets to `127.0.0.1` without an answer, is not reached with `localhost`; in 0.7.2 it was. And: a connection made while its request is cancelled goes unnoticed |
| 2 | TR-16 holds for every attempt at `127.0.0.1` that ends otherwise than refused | clarifies | C2-2 | nothing |
| 3 | When `[::1]` accepts and then fails, that is the result; the next request tries `127.0.0.1` first again. The name in the TLS greeting is `localhost`. A query or a fragment in the URL behaves as in 0.7.2 | clarifies | C2-3, C2-13 | nothing |
| 4 | A token and a URL without a host: the client connects to nobody, not to a proxy either, reads no proxy setting, and the result is a failed connection. A URL with another scheme and no token behaves as in 0.7.2, proxy settings included. AC-05's sentence about proxies is meant for another computer | clarifies | K2-3, R2-11 | `https://` without a host, with a proxy that has a login: no `CONNECT` |
| 5 | PLAIN reads: `a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1 and its port, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)` | deviates: a public text | R2-7 | A server that listens on the address of the network only: the text sends the user to `127.0.0.1`, where another program may listen. The page says it |
| 6 | **A number is masked as its text, also in a column for counts:** with the token `12345678`, `12345678` is drawn `***` and `9123456789` is drawn `9***9`; never `?` | deviates from "exactly as 0.7.2" | V2-4 | nothing |
| 7 | **Masking stops as soon as the limit is filled.** Tested by counting the characters it looks at, with limit L and a token of n characters: for a value that almost holds the token again and again, at most 2 (L + n); for a value that is nothing but tokens, at most (L / 3 + 2) n, and the pane is filled with `***` up to its limit. The same for a refusal's `detail`. The costly answer is seen drawn | clarifies | V2-2, C2-13 | a token of several thousand characters makes the second bound large; the server's limit for a header bounds it |
| 8 | In `FetchResult.error` these are never masked: the fixed values, the type in front of a message, `HTTP 401`, `not connected within …`, `the proxy settings cannot be used`. In a report the message is masked whoever wrote it | clarifies | C2-8, V2-14 | a token that is the word `MemoryError` shows as `***` in a report |
| 9 | Written forms are replaced from the longest to the shortest. A form with more layers (`repr` of a `repr`) is not promised; the page says "encoded", not "encoded by the server" | clarifies | V2-15, C2-9 | a token with `\` or `'` in the message of an exception that quotes another one |
| 10 | The line of text that a `SyntaxError` carries is masked. A line that Rich reads from a source file is not | clarifies | V2-19 | a token written in the source |
| 11 | **Textual's own errors that draw themselves** (a mistake in the CSS of a subclass) are in our report with their drawing as plain text, masked and escaped like a message. Every other exception with `__rich__` is reported by its message | deviates from TR-54 and D9, which report such an error like any other; nothing is drawn past the masking, as the committee's point 5 wants | R2-2 | no colour. `set_styles()` with a text of the server: the drawing holds the mask |
| 12 | Messages, notes and that line of a `SyntaxError` are masked and then escaped as on the screen; line breaks stay, a tab becomes spaces | deviates: 0.7.2 prints them raw | R2-10 | a server that puts an escape sequence inside the token: the pieces are drawn, visibly cut |
| 13 | A report is turned into text when it is made. When stderr is closed or cannot take a character, nothing or less is printed and the status is still 1. `run_test()` raises the first exception again with its message, not masked; the docstring says so | clarifies | C2-10 | as it says |
| 14 | AC-06's "same report" is meant for the places of TR-37 with an `IntrospectionClient` | clarifies | K2-6 | TR-51 |
| 15 | A client that is an `IntrospectionClient` but never ran its constructor has no known token and must not crash the app | clarifies | R2-12 | nothing is masked there |
| 16 | `CantusTUI(url=…)` without `client=` reads the token when it starts to run, not when it is made. `timeout` behaves as in 0.7.2 | clarifies | C2-5, C2-6 | **Two such apps made one after the other and then run: both use the token of the moment they run.** So "K5 in Python ends" is true for clients, not for these apps |
| 17 | TR-63 does not hold for a `--url` that another row names | clarifies | C2-7, V2-18 | nothing |
| 18 | `[::1%lo0]` and an empty host are the two exceptions from the rule of `cantus serve`; the ADR says so. The list of TR-77 has at least every host that TR-14, TR-18 and TR-20 name | clarifies | K2-2, V2-16 | nothing |
| 19 | A report has no URL of the client in it, but for the fixed `http://127.0.0.1` in PLAIN; "as before" in the table of secrets is about the `repr` of a client | clarifies | K2-11 | an exception of the student's own can hold a URL |
| 20 | When there are more errors than one, the note under the report gives their number. It does not name `textual run --dev`, which would show them unmasked | deviates from TR-56 | R2-4 | nothing |
| 21 | LOGIN reads: `url holds a user name or password, which is sent in the same header as the bearer token and would replace it; take it out of the address, or use api-key at the server and here`. T-0087 changes the line in `reports/probe/probe.py` with it | deviates: a public text; the committee's Q2 asks for the header | found by the coordinating session's check | nothing |

**The pages say from which version on** (P1, R2-1). Every sentence about a behaviour of this epic says "from version 0.7.3 on", and the advice for older versions stays beside it: `NO_PROXY`, `127.0.0.1` for `localhost`, that a token goes over `http://`, and that it is drawn. The question for the reviewer of a page: would somebody on 0.7.2 who follows it lose a token?

**What the pages say beside TR-70:** start the TUI again when a server moves to `[::1]` only, or write `http://[::1]:…`; an attempt that fails in another way than refused never leads to `[::1]` (C2-4, R2-8). `FetchResult.data` is not masked (C2-13). A word on the screen that turns into `***` tells the class what the token is, so use a random one (R2-3). Textual's development tools get the
same messages as its log (R2-4). A Python program that switches on `INFO` logging lets `httpx` write the whole URL, a password and a run id in it (C2-11, R2-5). `localhost` in the address of a **proxy** is not protected (R2-6). Readings 1, 5 and 16.

**Files of TR-71:** `docs/site/tui.md`, `docs/site/quickstart-desktop.md`, `docs/site/protocols/serve.md`, their mirrors, `docs/quickstart-desktop.md`, `docs/tui.md` and `llms.txt` (C2-12, K2-8).

## 3. How stage 8 is judged

- **Skips that are allowed:** on macOS `k2-127.8.9.10-HTTP_PROXY` (only Linux has the address), `k3-squatter-of-another-user` (needs root) and the cases that need `--remote`. A macOS run with these skips counts for AC-15. On Linux nothing is skipped (V2-5).
- The build is the **ticket build** of ADR-0018; the record names the commit, the hash of the wheel and `cantus.__file__` (V2-11).
- **The harness was repaired and the baseline recorded again on the specs branch** (V2-3, V2-5 to V2-8, V2-13, K2-5). A ticket that adds a case runs it on `2580608` as well and adds the result to `baseline.txt`, in the three environments. No case is made weaker. `BROKEN` is never a pass and never an expected failure.
- **Which cases pass when.** All of a ticket's own and of the tickets before it:

| Ticket | Cases |
|---|---|
| T-0085 | `control`, `real-server`, `k5-*`; `k7-crash-in-the-client`, `-short-token`, `-textual-changed`, `-hook-not-called`. The other `k7-crash-*` have to show no variables and the place; that they hold no token waits for T-0088 |
| T-0086 | `k2-*`, `k3-*` |
| T-0087 | `j3-*`, `j6-*`, `t77-*` |
| T-0088 | every `k7-*` |
| T-0089 | all, on one build |

- What the harness still does not run stays stage 5 and the record says so: in TR-08 all but "reset at once", TR-16, TR-17, TR-19, TR-20's IPv6 and odd hosts, TR-39, TR-53, TR-55 to TR-58, and what section 5 of the matrix leaves out.
- **Departure from ADR-0018,** in full: the servers are the harness's own; all cases but `real-server` start the program through `cantus.cli.main()`; some replace a function in it to record or to fail (K2-4). T-0080's new entry is therefore seen in `real-server` only.
- AC-06: the crash cases run with both Textual versions; the rows that are stage 5 only run once more by hand with the oldest (V2-12).
- AC-16: on Windows TR-08 is "reset" and "closed" only. TR-01, TR-05, TR-08 and TR-15 have to be red on `2580608` for the reason that they name, not for an unknown argument; TR-06 and TR-07 pass there (V2-9, V2-10). [Corrected on 2026-12-30, T-0089: on Windows the test of TR-06 failed on `2580608` (run 52484415501), because 0.7.2 asks `[::1]` first.]
- AC-14: a test finds each item of section 4 by a heading of its own in the guide and by its id in the CHANGELOG, and the exact command in both (V2-17). Of `copy` and `pickle` nothing is tested (V2-19). "Spec, after AC-16" in TR-72 is the paragraph "Not verified by this epic".

**A trap that the probe met:** a socket that was reset does not know its peer any more. A client that asks it which address it reached ends in a `TypeError` and takes the dashboard with it. Remember the address that was asked.

## 4. Who completes which criterion

| AC | Completed by | Also in |
|---|---|---|
| AC-05 | T-0085 | |
| AC-01, AC-02, AC-16 | T-0086 | |
| AC-03, AC-04, AC-11, AC-12, AC-13, AC-17 | T-0087 | |
| AC-06 | **T-0088** | T-0085: all of it but the masking (its third control, and "masked" in TR-55) |
| AC-07, AC-08, AC-09 | T-0088 | T-0085 (TR-52) |
| AC-10, AC-14, AC-15 | T-0089 | every ticket |

## 5. Where every finding of round 2 goes

| Ticket | Findings |
|---|---|
| T-0085 | C2-5, C2-6, C2-10, V2-12, V2-19 (TR-36), K2-6, K2-11, **R2-2** |
| T-0086 | **C2-1, V2-1, K2-1**, R2-9, C2-2, C2-3, C2-13 (TLS name, query), K2-3, R2-11, V2-9, V2-10, V2-16, C2-12, K2-8 |
| T-0087 | C2-7, V2-18, R2-7 |
| T-0088 | **V2-2, V2-4**, C2-8, C2-9, C2-13 (`detail`, `FetchResult.data` on the page), V2-14, V2-15, V2-19 (`SyntaxError`), R2-2 (the masking), R2-3, R2-10, R2-12 |
| T-0089 | C2-4, C2-11, C2-12 and K2-8 (read again), V2-11, V2-17, K2-4, K2-7 (epic 0005, section 2.4 and TR-83 end as well), R2-4, R2-5, R2-6, R2-8 |
| every ticket | **R2-1** |
| done on the specs branch | **V2-3**, V2-5, V2-6, V2-7, V2-8, V2-13, K2-2, K2-5, K2-9 |

Not taken: K2-10. The number 0019 belongs to T-0072. On K2-9, the gate of stage 1: the user put a committee in its place on 2026-12-28; the user's own look at the result is the approval of the specs pull request.

## 6. Risks for the user to accept by name, beside those of `requirement.md`

| Risk | Reopens when |
|---|---|
| A connection to `127.0.0.1` that is made in the moment in which its request is cancelled goes unnoticed; the next refusal can then lead to `[::1]` (reading 1) | requests are cancelled more often, or that rule changes |
| A server on `[::1]` only is not reached with `localhost` on a computer that answers nothing on `127.0.0.1` (reading 1) | somebody reports it |
| Two `CantusTUI(url=…)` objects in one program use the token of the moment they run (reading 16) | a page shows two dashboards in one program |
| With `localhost` in the address of a proxy, a program on `[::1]` can take the proxy's place and gets what the proxy would | a page shows a proxy's address |
| Masking shows a weak token: a common word that turns into `***` tells who watches what the token is | a placeholder token is seen in real use (as K12 in OQ-026) |
| Textual's development tools and `INFO` logging of `httpx` write messages, a URL and a run id unmasked, as in 0.7.2 | the TUI or a page switches them on |

## 7. The objections of `harness-challenger`, stage 4

Verdict: conditional. Its ten conditions are met, or put to the user above. Its report is kept outside the repository, with the coordinating session.

| Objection | Answer |
|---|---|
| O1: AC-06 needs the masking of a later ticket | right; AC-06 is completed by T-0088, and section 3 says which cases wait |
| O2: the bound for the masking failed a right program | right; reading 7 is new, with a case for each kind of value |
| O3, O4: readings 11 and 1 changed what the committee or the user decided, unsaid | right; 11 keeps the drawing inside our report, 1 is marked and asked |
| O5: nobody recorded the baseline again, and the harness was repaired last | right; done before the first ticket |
| O6, O7, O8: an unclear reading, findings with the wrong ticket or half settled | right; examples added, moved, completed |
| O9, O10: no column for what a reading lets through; when the pull request may be merged | right; added |
| O11: `CantusTUI` and K5 | right; a risk of its own |
| O12: the crash report could be a ticket of its own, before the client keeps its token | possible. Not taken: with the harness repaired T-0085 is of a usual size, and the two halves meet in the same tests. The user may ask for it |
| O13: "one sentence each" was no reason not to split | right; `review/round-2.md` gives another one |
| O14: small points | taken into readings 8, 12, 19 and 20 and section 1 |
