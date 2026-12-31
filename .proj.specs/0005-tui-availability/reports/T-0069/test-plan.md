# T-0069 test plan (settled, second draft)

Ticket: `.proj.tickets/0005-tui-availability/T-0069-tls-off-the-event-loop.md`. Base: `19ae3c0`.

**Settled by the coordinating session** on 2026-12-27, at `e29ef2d`, before any test and any product code, under the user's decision of that day (「照建議重做 T-0069，0.7.2 等它」) and their standing words of 2026-12-24 (「三項都照建議」) and 2026-12-26 (「後面都按照你的建議處理」). **The user has not read this plan.**

- Every call in a thread, no ban on renegotiation. The wait of up to 1 s for a given-up call: yes.
- A later anyio that does not call the overridden method: connect as today; row 1 finds it in our CI. The docstring names the method and the versions it was tried with.
- The branch is pushed first with the prototype and `test_leaving.py` (rows 9 and 10), as a trial of the exit on three systems. No other row before its result; a failed exit on any system stops the work.
- Added: the costly certificate chain, which the close-out records as what is left of J13, gets a line in `lag.py`. In the normal suite rows 9 and 10 skip, and say so, when the thread was never alive in ten runs; the job of decision 5 has to have seen it on each system.
  `keys.py` of T-0056 with `r` on the final wheel. The processor time with a plain `http://127.0.0.1` server, before and after: not dearer.

`challenger.md` holds the challenger's report on the first draft and the answer to each objection.

## Measured with a prototype

`probes/prototype.diff`, in a copy of the package; macOS, Apple M1. `probes/lag.py`: the real app without a terminal at the default interval, 6 s a case, one reading each (`lag.txt`). "Held" is the time in which the event loop was away for more than 0.05 s at a time.

| Server or proxy | `main`, 3.13 / 3.10 | the handshake alone in a thread, 3.13 | every call in a thread, 3.13 / 3.10 |
|---|---|---|---|
| usual | 0 % / 0 % | - | 0 % / 0 % |
| costly key exchange (DHE, 10,000 bits) | 49 % / 51 %, up to 1.1 s | 0 % | 0 % / 0 %, at most 0.016 s; the data is shown |
| the same, closes each connection | 53 % / 57 %, up to 1.7 s | - | 0 % / 0 % |
| the same, repeats the handshake (renegotiation) | 49 % / 47 % | **17 %, up to 1.0 s** | 0 % / 0 % |
| an `https://` proxy that asks for it, `http` target | 52 % / 50 % | 0 % | 0 % / 0 % |
| usual, repeats the handshake once, then answers | works | - | works |

- **Existing tests, unchanged, on the prototype:** all of `tests/tui` on 3.13, none fails; `test_client_deadline.py`, `test_client_answers.py` and `test_no_secret.py` on 3.10 as well. After the wait of decision 3 was added these three ran again on 3.13.
- **Cost of a request:** 3.5 → 4.1 ms on 3.13, 3.5 → 4.0 ms on 3.10 (`behaviour.txt`).
- **Given up** (`behaviour.txt`): one thread at most; the next requests fail after 1 s; the first one after its end works. 200 plain cancellations at the worst moment leave nothing stuck.
- **Beside each other** (`behaviour.txt`): 1000 requests while others of the same client are cancelled all the time: none fails. In the first form of the prototype, without the wait, 39 did, with a usual server; in the recorded run 23.
- **Leaving** while OpenSSL is at work (`leaving.txt`, before the wait was added): quiet on Linux and macOS each time. Windows was not run.
- **Framing** (`frames.txt`, run again with the final code): about 519,000 random answers in random pieces, with small limits so that they are met: the same verdict and state as the check on `main` each time.

## Decisions

1. **Every call into OpenSSL goes into a thread, not the handshake alone.** A repeated handshake runs inside a read, so the smaller form would have to forbid it: it would change the context that it was given and lose the servers that ask for one. The larger form is fewer lines, because nothing has to be told apart, and costs 0.6 ms a request.
2. **anyio's own TLS stream stays.** One method of it, `_call_sslobject_method`, is overridden: the call is made in a thread, and anyio then does with its outcome what it does today: sending, receiving, the end of the stream, its errors. No TLS code of our own.
   Price: a private name of anyio, and `_stream` of httpcore's stream. The extra allows `anyio<5` and `httpcore<2`.
   - If httpcore has no such stream: refused with today's `the answer could not be checked`.
   - **Settled: as recommended.** If a later anyio does not call that method, TLS works as today, on the event loop. Row 1 turns red in our CI, users are not told. Recommended, because refusing would take `https` away from everybody for a danger that only a hostile server is. The other way: refuse, or tell in the Health pane; noticing it takes about three lines.
3. **One call at a time for a client, one thread for each call, no pool.** Python waits at its end for the threads of a pool, not for a daemon thread. Whether a later request may start is read from the given-up thread itself (is it alive), not from a counter that could be wrong. Two requests at once take turns for the computing, not for waiting on the network.
   A request that meets a given-up call waits for it for 1 s at most and then fails. The brief says "at once"; but moving the cursor cancels a request, and a refresh at that moment failed with a usual server too. If the system has no thread left, that is a failed connection, not a crash.
4. **New text in `FetchResult.error`:** `ConnectError: the last TLS connection is still being worked on`. When both requests of a refresh end so, Health shows `down (server unreachable)`, as for any failed connection. It is a contract item (N2 of the guide has the list).
5. **Windows.** Proposal: a second job in `.github/workflows/cross-platform-install.yml`, on `ubuntu-latest`, `macos-latest` and `windows-latest` with Python 3.10 and 3.13, that installs `.[tui]`, `pytest` and `cryptography` and runs the one file of rows 9 and 10 (with `-o addopts=`, because ours need `pytest-cov`).
   `paths` of the workflow gets `cantus/tui/**` and that file; the new checkout has `persist-credentials: false`. Read rights only, no secret, no new package. The change gets its part of stage 7. 3.13 is not in the test matrix today; it is what the project is moving to.
   - On Windows the test starts the program in a console of its own (`CREATE_NEW_CONSOLE`), writes `q` into its input and compares the console's mode before and after, by `ctypes`, as Textual itself reads both. Whether that works on GitHub's machines is not known. If it does not: `pywinpty`, pinned, in that job only.
   - **First step of phase 2:** this job with the prototype, before any other row, because an exit that fails there changes the design. That needs a push of the branch before the rest exists. If an exit fails on one system, work stops and the coordinating session is told.
6. **Not proposed:** a lock and a given-up state for each connection instead of for the client. Requests would not touch each other, but any number of given-up calls could pile up.

## Design

`cantus/tui/_tls.py`, about 90 lines: `Threads` (runs a call, knows the one that was given up, has `start_tls` in place of httpcore's with the same errors) and the subclass of anyio's stream. `client.py`: about 6 lines; the trace hook, which already replaces `read`, also replaces `start_tls` of each new connection, that of a proxy included.
`_framing.py`: about 25 lines; because each read now also pays for a thread, the rest of it should be cheap. A pause of `asyncio.sleep(0)` after each read, spaces and tabs of an unfinished line are counted once, and no copy of the unfinished part is made. `_costly` and `_SPACES` keep their limits.

## Rows

`tests/tui/test_client_tls.py` unless a row says otherwise; through `IntrospectionClient`, on loopback, certificates made at run time. **The held handshake:** `ssl.SSLObject.do_handshake`, `read` or `write`, for the client's side only (the test's server runs in the same loop), waits for an event that the test sets from the event loop.
On `main` that waits for itself, so it gives up after 5 s and the row fails. No row but 13 depends on speed, and that one compares with itself.

| # | Kind | Test intent | AC | Boundary conditions, control |
|---|---|---|---|---|
| 1 | R | The event loop runs on while a call into OpenSSL does not return | A1 | handshake with a server, with a proxy, with a server behind an `https://` proxy; a read; a write |
| 2 | R | A real server with DHE only (2048 bits): the request succeeds, and the client's `do_handshake`, `read` and `write` are never called in the thread of the event loop | A1, A2 | server; proxy for an `http` target. Looking up the chosen protocol stays on the loop |
| 3 | R | At the deadline the caller is told in time although the call goes on; the next request fails with the new text; there is one thread; when the call ends, a request works | A4, A5 | given up by the deadline and by a cancelled task. After `aclose()`: `client closed`, in time |
| 4 | G | A plain cancellation after the work and before the waiter leaves nothing stuck | A4 | the thread is joined before the next request. Mutation: a counter in place of `is_alive()` |
| 5 | G | A refresh over `https` works while another request of the client is cancelled during its handshake | A4, A5 | the held handshake is let go after the cancellation. Mutation: no wait for the given-up call |
| 6 | G | One client in two `asyncio.run()`, each with two requests that meet | A5 | Mutation: the lock is made once |
| 7 | G | The errors are those of httpcore's own `start_tls`, called in the same run: not trusted, another host name, no common suite, no TLS, closed in the handshake | A5 | server and proxy. Mutation: an exception is not turned into httpcore's |
| 8 | G | The context that was given is used, unchanged; no thread to be had is a failed connection; what fails in the thread leaves without secrets | A5 | new points in `test_no_secret.py`. Mutations: a copy of the context; the `RuntimeError` is let through; the cleaning is left out. Deadline, closing and HTTP/2 have tests |
| 9 | G | `tests/tui/test_leaving.py`: `cantus tui` in a real console or pseudo-terminal, `q` while the costly exchange is computed: status 0, the settings of the terminal as before, no further output | A3 | server with DHE, 10,000 bits. The program notes by `atexit` that the thread was alive; if not, the run is repeated, ten times at most, until three were. Mutation: a thread that is no daemon, which has to show as a late end |
| 10 | G | The same with a crash of the app: status 1, one traceback, no message of the interpreter | A3 | as row 9 |
| 11 | R | `tests/tui/test_framing.py`: after each read the event loop has a turn | A6 | a stream whose `read` never waits; the turns are counted |
| 12 | G | The verdict on an answer does not depend on how it is cut into pieces | A6 | the limits of status line, spaces, chunk line and number of lines, one under and one over, whole and cut at each place around a line's end. Mutations: the count is not reset at a new line; a piece is counted twice |
| 13 | R | A piece costs the same however long the unfinished line already is | A6 | processor time of the same pieces after a short and after a long line, at most 4 times as much |
| 14 | R | `tests/docs/test_tui_page.py`: both pages have the sentence on what is still possible | A7 | en, zh-tw |
| 15 | P | CHANGELOG, guide, pages, records, docstrings | A7 | the list under "Texts" |

## Texts

- CHANGELOG under 安全性, a new item: `https` server 或 `https://` proxy 不能再用很花時間的加密計算，讓按鍵變慢；這些計算改在另一個執行緒裡做。The guide: C5 and N2 (the new error text, a daemon thread, nothing to change).
- What stays, one sentence, en: "Over `https://` the other side can still keep one processor core busy and leave the dashboard without data; press `q` to leave." zh-TW: 「使用 `https://` 時，對方仍可能讓一個 CPU 核心很忙，也讓畫面沒有資料；按 `q` 就能離開。」
- Sentences on `main` that describe the state before this change are brought up to date in the same pull request: `CHANGELOG.md` and the guide where they say which waits leave the keys working, the same sentence on both TUI pages, and in the records of the close-out (`chain-analysis.md`, `epic-0005-close-out.html`, `OPEN-QUESTIONS.md`) what is said about J13, its remainder and the first version of this ticket. The records then point to this ticket.

## Stage 8

One wheel, in tmux, Python 3.13 and 3.10, `2e2979f` as the control; the servers of the first version of this ticket are taken over into `stage8-probe/` (`tls_server.py`, with their tests).

| Scenario | Expected | Control |
|---|---|---|
| `tls-usual` | `up ·`, keys at most 0.3 s | the same |
| `tls-dhe`, `tls-dhe-close`, `tls-dhe-proxy` | `up ·`, keys at most 1 s and the event loop free (`lag.py`), `q` status 0 | keys late, loop held |
| `quit-tls`: `q` while the exchange is computed | status 0, screen as before | the same status, later |
| the default scenarios | as at T-0057 | - |

## Size

Product about 130 lines, tests about 350, workflow about 30, harness about 150 taken over, texts about 15 places. No new dependency of the package.

## Not covered

- Windows by hand; other terminals. A free-threaded Python.
- One core stays busy as long as such a server is asked, and a call that was given up runs until OpenSSL is done.
- A name lookup that hangs: unchanged.

## Changes since the plan was settled

- The trial of the exit put the prototype before the tests, as settled; so red was shown afterwards, with the two files of `main` (`red-green.txt`).
- **The wait for a given-up call counts from the moment it was given up,** not from the later request (stage 6). Two requests that wait get their answer together, and those after the first second fail at once, as the brief wanted.
- The sentence for users names both ways to TLS, the URL and the proxy.
- Rows 3 to 7 got more cases after the coordinating session's check: four requests given up together, two clients, a call that ends after its event loop, a reset.
- Row 3 has `aclose()` as a test of its own. Row 8: "another httpcore" is a stream that cannot be taken over. Row 12 found no difference to `main`, which its tests pass as well. The mutation of row 4 is a given-up call that counts for ever, which is what a stuck counter would do.
- Rows 9 and 10: three runs with the thread alive end the test early; one is enough in the job, none is a skip elsewhere, as settled. The mutation "no daemon" shows because no thread is left at the end, not as a late end.
- Stage 8: every TLS server is reached now, and the limit for a key is the 0.3 s of `control`. With 1 s the control on `2e2979f` would pass (0.76 to 0.99 s when the first version was tried), because one exchange takes less than a second.
  There is no `quit-tls`: `test_leaving.py` is the real program in a console, with `q` at that very moment, on more systems.
- The sentences "the keys work while the dashboard waits for a server" stay in the CHANGELOG, the guide and the pages: with this change they hold.
