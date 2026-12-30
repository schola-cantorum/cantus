# T-0086 test plan (settled by the committee)

Ticket: `.proj.tickets/0006-token-recipient/T-0086-this-computer-directly.md`. Base: `fc4f0c5`, with T-0085 in it. The objections of the challenger to draft 1 and the answers: `challenger.md`. Rules: `../../ticket-rules.md`; readings are its section 2.

**Who settles it:** the committee. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3 below it 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, relayed by the coordinating session; T-0079). What the brief to the author held: the order of the tickets, "first the test plan with a challenger's reading", and small findings on T-0085, one of them for this branch; no design and no row. **The user has not read it.**

**Settled 2026-12-29 at `22d758a`:** approved with changes 4 (Astra, Sol, Neon, Sonnet), approved 1 (Opus); the 2 s on Windows accepted as planned and the red run on Windows kept, 5:0 each; record: `.proj.specs/_reports/committee-2026-12-29-t-0086/`. The four changes are in the text below:

1. Row 9: one deadline for both attempts, when `127.0.0.1` refuses late.
2. Row 11: `127.0.0.1` is connected but has not answered; and the head is encrypted but not yet sent.
3. The texts: the risk that stays with `localhost`.
4. The texts: "about 8 seconds", after the advice to write `http://127.0.0.1:8765`.

## What changes

1. **This machine** is the host that `httpx` parsed: `localhost`, or an address that is loopback, also as `::ffff:127.0.0.1`; an address with a zone (`%`) is not. A private function of `client.py`; a test compares it with the rule of `cantus serve`, which needs the `serve` extra.
2. **No proxy setting is asked for** when the host is this machine and the scheme `http` or `https`, nor when such a URL has no host and there is a token (reading 4). `trust_env` of `httpx` is off then, at the start and at each request. For all else it is as in 0.7.2. A request with a token and no host is not sent at all: `ConnectError: …`.
3. **`localhost`:** the request is built as in 0.7.2, for `localhost`, so path, query, login and `Host` are the same. Then only the address in it is replaced: `127.0.0.1`, and after a refusal `::1`. The name in the TLS greeting and in the check of the certificate is `localhost`.
4. **The memory:** one flag for each client, "the first address only". It is set in one place, where httpcore tells how an attempt at `127.0.0.1` ended: connected; failed with anything but a refusal, whatever the type; or ended by the deadline (reading 1). Refused is what has a `ConnectionRefusedError` in its chain. A caller that cancels, also when that is handled after the deadline, and `aclose()` set nothing.
   A deadline that ends an attempt at `[::1]` sets nothing either: the attempt at `127.0.0.1` was refused. The prototype of the epic did set it; that is no reading and is not taken over.
5. **On a connection to `[::1]` every sending looks at the flag,** the TLS handshake included, until the head of the request is out. When another request has reached `127.0.0.1` meanwhile, nothing more goes out: `ConnectError: …` (TR-16).

**Interface.** Nothing public changes beyond the spec and the readings, which the user approved with #136: items 6 and 7 of section 4 of the matrix, the proxy that is passed over on purpose, reading 4. Reading 1, a deviation: 「連 `127.0.0.1` 等到逾時，也算「不再試 `[::1]`」」, accepted with 「都照建議並核准合入」 on 2026-12-29 (`ticket-rules.md`, section 1). No new name, option or dependency.

## Measured before this plan

`probes/`: `direct.*` (what the library and the system do; three machines), `runners.txt` (the same on Windows, Linux and macOS of GitHub, Python 3.10 and 3.13, on a branch that was deleted), `prototype.diff` (throwaway, on `fc4f0c5`), `orders.*` (orders of requests with that prototype), `failing.txt`.

- **A refusal** is the same chain everywhere, `ConnectError` down to `ConnectionRefusedError`. Linux and macOS: within 0.04 s. **Windows: 2.0 s,** the slowest of ten 2.05 s. So a request that goes on to `[::1]` takes about 2 s there, under the 4 s of AC-16.
- **What that costs on Windows, with `localhost` only:** a server on `[::1]` only: 2 s for each request, where 0.7.2 took 0.02 s. No server at all: about 4 s for each request, reckoned from two refusals, where 0.7.2 took 2.3 s; a refresh makes two, one after the other. And a client with a `timeout` under about 2 s never gets to `[::1]`, because its deadline ends the attempt at `127.0.0.1`. `http://127.0.0.1` and `http://[::1]` cost nothing more. Told to the user with the merge.
- The runners have `[::1]`, all three systems.
- No socket left: a `ConnectError` too, with `OSError` 24. So the type that `httpx` gives does not tell a refusal.
- `Host`, path, query, fragment and login stay when the address is replaced. The resolver is not asked for `127.0.0.1` or `::1`.
- The hosts of TR-18 as `httpx` reads them.
- With the prototype: every line of rows 7 and 9 to 13 that `orders.txt` has, and all `k2-*` and `k3-*` that macOS runs, on both Pythons. Not run: the prototype on Linux and Windows.
- **The first prototype failed three of them:** an exception that is no `OSError` left the way to `[::1]` open; a cancellation that was handled after the deadline closed it; and a head for `[::1]` that waited for its turn at TLS went out although `127.0.0.1` had been reached.

## Rows

New files: `tests/tui/test_which_server.py` (W) and `tests/tui/test_this_machine.py` (M). Every row of W has a listener for each address that must not be reached, and says who was connected to and who got a request, with which token. `[::1]` has to be there: without it W fails and is not skipped. Each test has a time limit.
"A" is `127.0.0.1`, "B" `[::1]`, on one port. The client is `IntrospectionClient`. W needs neither `respx` nor the `serve` extra.

**How W makes things happen.** Listeners are real. "Refused" is a port that is bound and does not listen, so nobody else can take it. To let an attempt wait or fail, the connect call of anyio's backend is replaced for one address (`AsyncIOBackend.connect_tcp`), because it gets addresses on the old and the new product alike and lies below all that turns errors into others. The `timeout` is 10 s, and 4 s where a deadline has to come after a real refusal, because Windows needs 2 s for one.

| # | Kind | Test intent | Where | AC, TR, finding | Boundary conditions, mutation |
|---|---|---|---|---|---|
| 1 | R | A server on this machine is asked directly; the proxy gets no connection | W | AC-01, TR-01 | `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, lower case too; `http`, `https`; `127.0.0.1`, `localhost`, `[::1]`; three modes in pairs, not every product |
| 2 | R | Nobody asks the system for its proxies | W | AC-01, TR-02 | the function that `httpx` asks is replaced and counts: 0 calls while a client is made and used, also when it names a proxy later. **Control:** another computer: it is asked |
| 3 | R | A proxy setting that cannot be used does not matter | W; `test_crash.py` for the command | AC-01, TR-03 | the four of the row, before the start and set later |
| 4 | G | Another computer: the proxy is used, a bad setting has its line | the tests of 0.7.2 below, moved to another host | AC-01, TR-04 | `https` with each mode, `http` without a token (T-0087). Mutation: no proxy setting is asked for at all |
| 5 | R | A alone, A and B, B that comes later: only A is connected to | W | AC-02, TR-05 | `http`, `https`; ten requests; both modes with a token. Red in 0.7.2 with both, green with A alone |
| 6 | R | Refused at A, B accepts: B gets the request, the next one tries A first | W | AC-02, TR-06 | then A comes up: the next request goes to A. The time of each of ten requests is printed, the slowest under 4 s. The first half is green on 0.7.2. Mutation: after B, B stays the first |
| 7 | R | After anything but a refusal at A, a refusal does not lead to B; when A comes back, requests succeed | W | AC-02, TR-15, 08 | A answers and then closes its port; reset at once; closed; bad TLS; no HTTP; silent; the connect call fails with `OSError` 24, and with a `RuntimeError`. Mutations: only a connection sets the flag; only an `OSError` does |
| 8 | R | The result of such an attempt is the result | W | AC-02, TR-08 | the same list; B not connected to |
| 9 | R | The deadline: one for both attempts. When it ends an attempt at A, B is never tried later; when it ends one at B, B is tried again | W | AC-02, TR-09, reading 1; C2-1, V2-1, K2-1 | the connect call to that address waits. **Shared:** A refuses after a part of the time, B then waits; each part is shorter than `timeout`, both together longer: `ConnectTimeout: …` at the deadline, counted from the call, and B gets no request. Mutations: the deadline sets nothing; it sets the flag for B too; the second attempt gets a whole `timeout` of its own |
| 10 | G | A request that is cancelled while connecting to A decides nothing for the next | W | AC-02, TR-19, R2-9 | the next refusal leads to B; also when the cancellation is handled after the deadline. The accepted gap is shown: the listener has the connection, the client does not know. After `aclose()` a client sends nothing, so nothing can be seen there. Mutation: every end without a connection sets the flag |
| 11 | R | While one request is on the way to B, another reaches A: the first sends nothing more to B | W | AC-02, TR-16, C2-2 | the connect call to B waits; B waits in the TLS handshake; the head waits for its turn at TLS; the head is encrypted and the bytes are not yet sent. The other one succeeds; is connected and has no answer yet; or ends at the deadline (reading 2). `ConnectError: …`, and B has no HTTP head. Mutations: no look at all; the flag is set when the other one has succeeded; one look only, before the head is handed over (`http` stays right, the third case fails) |
| 12 | G | What one client has reached does not matter to another | W | AC-02, TR-17 | Mutation: the flag belongs to the class |
| 13 | R | B accepts and then fails: that is the result, and it decides nothing | W | reading 3, C2-3 | reset, no HTTP, no connection. Then A refuses again and B accepts: B gets the request. Red in 0.7.2 where both listen. Mutation: a failure at B sets the flag |
| 14 | G | Neither accepts: one failed result, as in 0.7.2 | W | AC-02, TR-07 | `ConnectError: All connection attempts failed`; the time is printed. Mutation: an exception of the second attempt gets out |
| 15 | G | TLS: a certificate for `localhost` only is accepted at A and at B, one for another name refused; the greeting has `localhost` | W | AC-02, TR-10, C2-13 | the server records the name of the greeting. `loopback.certificate()` always adds `127.0.0.1`: it gets a parameter that leaves it out, and one for `127.0.0.1` only is refused. Mutation: no `sni_hostname` |
| 16 | G | `Host`, path, query, fragment and login are those of 0.7.2 | W | AC-02, TR-11, 13, C2-13 | A and B; the ports 80 and 443 through the replaced connect call: `Host` without a port. The expected heads are written out in the test, and it passes on `2580608`. Mutation: the address stands in `Host` |
| 17 | R | The resolver is not asked for `localhost` | W | AC-02, TR-12 | it has another address, or fails |
| 18 | R | Hosts written oddly, and other addresses of this machine | M for the rule, W for the connection | AC-02, TR-18, 14; reading 18, V2-16 | every host that TR-14, 18 and 20 name, as `httpx.URL(…).host` gives it, once each as `(host, this machine?)`; which address the connect call was asked for, and whether through the proxy. `127.8.9.10` with a real listener where the system has it (not macOS) |
| 19 | G | The rule is that of `cantus serve`, zones excepted | M | AC-01, TR-77, K2-2 | both rules get the parsed hosts of row 18. `cantus.serve` is imported in this one test. Mutations: a mapped address is another computer; a zone is not looked at |
| 20 | R | Windows, and a client without the `serve` extra | the job `leaving` runs W | AC-16, TR-75, V2-9, V2-10; AC-01 of the ticket | see "Windows" |
| 21 | R | A token and no host: no connection, no proxy setting asked for | W | reading 4, TR-28; K2-3, R2-11 | `http://`, `https://`, `http://:8765`, with a proxy that has a login: no `CONNECT`. Without a token, and with another scheme or none, as in 0.7.2. Mutation: only the request is stopped, and the setting read |
| 22 | R | The pages: what they say of `NO_PROXY` for `cantus tui` and a server on this computer names the version; what they say of `curl` stands by itself | `tests/docs/test_tui_page.py` | AC-10, TR-71, R2-1; C2-12, K2-8 | the files of TR-71 and `llms.txt`, both languages. A list in the test names every sentence with `NO_PROXY` by its kind: `cantus tui` and this computer (has "0.7.2"), another computer, the quoted line, `curl` (does not point to a paragraph on `cantus tui`). A sentence that is on no list fails |
| 23 | P | the texts below | - | AC-10 | - |
| 24 | G | Two tests of T-0085 end also when nothing comes: row 6 when a refresh sends nothing, row 19 at `readline()` | `test_token_kept.py`, `test_crash_report.py` | the coordinating session's check of #148, which gave it to this branch | Mutation: the refresh sends nothing: the test fails within its limit |

**Windows (row 20).** The job installs `.[tui] pytest cryptography`; one more step runs W with `-rA`, so that the times of row 6 are in the log, on the job's two Pythons and three systems. The paths of the workflow get the new file. Nothing else of the workflow changes: no permission, no secret, no action, no package. Stage 7 looks at it.
Red on Windows: W and the step run once on `2580608`, on a branch that is never merged and has no pull request, with read permission only; the run is read, copied into `red-green.txt`, and the branch deleted. Red there, for the reason that the rows name: 1, 5, 7, 8 (TR-01, 05, 15, 08). TR-06 and TR-07 pass (V2-10). [Corrected on 2026-12-30, T-0089: the test of TR-06 failed there (run 52484415501), because 0.7.2 asks `[::1]` first.] So the order red, then green, one slice after the other, stays as `/tdd` wants it on this branch.
If row 6 takes over 4 s there, work stops and it goes back.

### Tests of 0.7.2 that change on purpose

All of them name a proxy for a server on this machine. Found by running all of `tests/tui` with the first prototype: 170 cases of 16 tests (`probes/failing.txt`).

| Tests | Now |
|---|---|
| `test_no_secret.py`: `test_a_proxy_that_cannot_be_used` (126 cases), `test_an_exception_from_the_proxy_that_cannot_be_used`, `test_nothing_that_fails_while_the_client_is_built_shows_a_secret[proxy]`, `test_a_step_gives_its_reason_only_for_what_means_that[proxy]`, `test_nothing_that_fails_during_a_request_shows_a_secret[CONNECT]` | the URL is `https://server.invalid`; what they assert stays, but for the name. `https`, because T-0087 refuses a token over `http://` there, and httpx reads every proxy setting whatever the scheme |
| `test_client_answers.py`: `test_a_proxy_that_refuses_is_a_failed_connection`, `test_nor_one_whose_tls_nobody_looks_at` (behind a proxy); `test_client_tls.py`: `test_the_context_that_was_given_is_used_as_it_is`, `test_the_event_loop_runs_on_while_openssl_works` (behind a proxy) | the same. The test certificate gets the name `server.invalid` beside `localhost`; the proxy of the test leads to the server whatever name it is asked for |
| `test_client_deadline.py`: `test_the_time_to_connect_counts`, `test_a_proxy_that_never_answers…`, `test_a_handshake_that_is_never_answered…`, `test_unfinished_requests_do_not_use_up_the_client` (5), `test_cancelling_closes_the_connection[handshake behind a proxy]`, `test_a_proxy_setting_that_becomes_unusable…` | the same |
| `test_crash.py::test_a_setting_that_cannot_be_used_is_one_line[proxy]` | the same; row 3 has the other half |

**Tests that go on passing and would show nothing** move in the same way: in `test_client_answers.py` `test_a_proxy_that_speaks_tls_itself_works`, the one on slow answers "through" and "from the proxy itself", and `test_nor_one_whose_tls_nobody_looks_at[connection, proxy]`; in `test_client_deadline.py` `test_cancelling…[handshake behind a proxy]` where it still passes; in `test_no_secret.py` the routes "through a proxy" and `test_no_result_shows_a_secret`.
**Every test that moves asserts that the proxy was reached.** Before the product changes, each `setenv` of a proxy in `tests/tui` is looked at, and `stage6.md` lists what became of it. A test that is not named here and breaks is a finding.

### Mutations for the R rows, after they are green

`trust_env` on for this machine at the start only, and at requests only (1, 2, 3); the name `localhost` left to the library (5, 17); B tried after any `ConnectError` (7, 8); the two addresses raced (5). Each names the assertion that has to fail; the same test runs without the change. All run again after review fixes.

## Texts (row 23)

- `docs/site/tui.md`, `docs/site/quickstart-desktop.md`, `docs/quickstart-desktop.md`, `docs/tui.md`, `llms.txt` and the mirrors: from 0.7.3 on no `NO_PROXY` for `cantus tui` and a server on this computer; the advice for 0.7.2 stays beside it. The serve page speaks of `curl` and stays.
- `docs/site/tui.md`, new: what `localhost` means; start the TUI again when the server moves to `[::1]` only, or write `http://[::1]:…`; an attempt that ends otherwise than refused never leads to `[::1]`; another program on `127.0.0.1` gets the token when the server listens elsewhere; a proxy that somebody uses on purpose for this machine is passed over, `ssh -L` in its place; `localhost` in the address of a **proxy** is not protected (R2-6, a sentence).
  The lines in the table on proxies and on "server unreachable": which hosts they are about.
- **"To another program"** on both pages is written anew, the advice for 0.7.2 stays: from 0.7.3 on, with `localhost`, a program on `[::1]` still gets the token as long as every attempt of this client at `127.0.0.1` was refused, for example when the TUI is started before the server; every new client begins anew; write `127.0.0.1`.
- First the advice to write `http://127.0.0.1:8765`, then: on Windows, with `localhost` and no server, one refresh takes about 8 seconds.
- `curl` gets a complete sentence of its own where it now points to "To a proxy". On Windows: with `localhost` and no server on `127.0.0.1` each request takes 2 s longer, and a `timeout` under 2 s does not reach `[::1]`; `http://127.0.0.1` does not have that.
- Docstrings: `client.py`, `IntrospectionClient`.
- The contract list in the ticket's Comments, the times on Windows in it.

## Stage 8

The ticket build, three environments, control `2580608`: `control`, `real-server`, `k2-*`, `k3-*`, and the cases of T-0085. Linux skips nothing; macOS skips the two of `ticket-rules.md`, section 3. On Windows there is stage 5 only.

## Changes since the approval

No row went, none got weaker. Found while writing them or by the reviews (`stage6.md`):

- **How W refuses:** nobody holds the port. On macOS a port that is bound and does not listen gives no answer, so it does not refuse. Another program could take the port meanwhile; a test that fails for that is run again.
- **Point 4:** whether it was a refusal is judged in the event only, and by `__cause__` only: httpcore cuts that off when the error leaves its pool, and `__context__` can hold a refusal that the caller is handling (row 7 has the case).
- **Point 5:** every write looks, also after the head. The end of the check had no effect that a test could show.
- **Row 9** has one more case, the deadline and the caller at the same moment. **Row 11** has one more, another request that fails. **Row 21** has the URLs without a token and of other schemes.
- **Row 13** is red on 0.7.2 because that asks `[::1]` first.
- **The row on Windows:** the new file ran there with the product before the pull request as well: TR-06, the slowest of ten 2.02 s; TR-07 4.0 s.

## Risks and what stays open

- **Windows refuses when the queue of a listening server is full.** A program on `[::1]` that can fill the queue of a busy server gets the token of a new client that was given `localhost`. The user accepted that a program on `[::1]` can get the token as long as `127.0.0.1` was never reached; this cause was not known then. It is on the page and named with the merge.

- Accepted by the user with #136: a program that takes the port of a stopped server; one on `[::1]` before `127.0.0.1` was ever reached; a deadline at `127.0.0.1` also ends the way to `[::1]`. To name before the epic closes (T-0089): the connection made in the moment of a cancellation (row 10), a proxy's address with `localhost`.
- The flag is as good as `httpx`' chain of exceptions. If a later version drops the first cause, a refusal looks like something else, and a server on `[::1]` only is not reached: safe, and row 6 shows it.
- The names of httpcore's events decide how an attempt ended. If `connect_tcp.complete` changes its name, the check of T-0053 ends every request. If only `connect_tcp.failed` does, or the private `_stream` of a connection, which `_tls.py` relies on already, rows 7 and 11 fail in the weekly run with new packages.
- Weighed and not taken: `localhost` as `127.0.0.1` only, without a memory. It is simpler, but D2 and the text that the user approved promise `[::1]` after a refusal.
