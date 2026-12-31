# T-0053 test plan

Ticket: `.proj.tickets/0005-tui-availability/T-0053-answer-size-limit.md`. Branch: on top of T-0052's (`e4ed572`, pull request 100).

**Adopted on 2026-12-23 by the session under the user's delegation** (「授權一路做到 v0.7.1 結束 中間所有都可以自己做」) after the
`harness-challenger` gate (`claude-opus-5-6`, conditional; its objections are answered at the end). The user started the ticket (「開始 T-0053」) and has not read
this plan.

Seams, all confirmed at `/to-spec`: `IntrospectionClient` against a loopback server that controls timing and bytes (S4,
`tests/tui/loopback.py`); `CantusTUI` through Textual's pilot with an injected client; the TUI page; the installed command in a
terminal (stage 8). Tests of the client are in the new `tests/tui/test_client_answers.py`. T is 2 s, and 4 s where a row says T/2, as the spec has it.

| # | Kind | Seam | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | client | A body of 1,048,576 bytes is the normal result, one of 1,048,577 is `TOO_LARGE` with the answer's status | AC-03; TR-09, TR-10 | snapshot, health, workflow; with `Content-Length` and chunked |
| 2 | R | client | Reading stops at the limit, and nothing of the request is left | AC-03; TR-11, TR-12 | the server goes silent after 1,048,577 bytes: less than T/2; it offers 100 MB: its writes fail before 20 MB. With garbage collection off the connection closes within 1 s and no task is left |
| 3 | G | client | What the server declares is not used | AC-03; TR-13 | `Content-Length` of 10 MB and a slow body: `TIMED_OUT`. Mutation: refuse on `Content-Length` |
| 4 | R | client | An error answer over the limit is `TOO_LARGE` with its status | AC-03; TR-14 | 401, 404 (trace), 500 |
| 5 | R | client | Every request asks for `Accept-Encoding: identity`, once and nothing else | AC-04; TR-15 | the three requests |
| 6 | G | client | An answer that is not encoded is a normal one | AC-04; TR-16 | header absent, empty, `identity`, `Identity`, `identity, identity`, twice. Mutation: any `Content-Encoding` is refused |
| 7 | R | client | An encoded answer is `COMPRESSED` with its status, before its body is read | AC-04; TR-17, TR-18 | `gzip`, `br`, `deflate`, `zstd`, an unknown word, `identity, gzip`; 200, 401, 404 (trace), 500; with a slow body in less than T/2 |
| 8 | R | client | A redirect is a failed answer `HTTP 302`, whatever its `Location` is | R2-1 | the three requests. Red today: `about:blank`, `mailto:x`, `http://xn--a/`, `//xn--a/`, a relative path of 65,531 characters, a port that is no number. Green today: empty, not ASCII, `/login`, another host; the target is never asked. Mutation for these: follow redirects |
| 9 | R | client | A TLS error after the handshake is a failed connection: `ok` False, no status, not `TIMED_OUT` | the deliverable; verification of T-0052 | a damaged record before the headers and in mid-body |
| 10 | G | client | An answer that breaks the protocol is unreachable; `100 Continue` without end is `TIMED_OUT` | C2-7 | no HTTP at all; headers over the library's limit; closed before the headers; a proxy's 407 and 502 to `CONNECT`. Mutations: catch only `httpx.ConnectError`; no deadline |
| 11 | R | client | `Set-Cookie2` is not parsed | R2-5 | 80 kB of `a,` beside one `Set-Cookie`, without which the standard library parses nothing: the best of three calls takes less than 20 ms more than with a header of the same size and another name; 0.36 s today |
| 12 | G | client | No request carries a `Cookie` | AC-03; TR-71, V2-15 | 12 normal answers with 3000 new `Set-Cookie` each; the control, one `httpx.AsyncClient`, does send one. Mutation: one HTTP client for all requests with a default jar |
| 13 | R | client | What is done after the last byte stays short | the note on parsing in the ticket | a server that compresses when it is asked to: 175 kB of gzip at 0.9 T, 120 MB when unpacked, holds the loop for over a second today; and 1 MiB of the slowest plain JSON known (`[[],[]],…`) at the same time is a normal result, with the loop held less than 0.5 s |
| 14 | R | pane | Health's texts for all 49 pairs, `— down` only for unreachable × unreachable | AC-05; TR-19 | the 7 results on each side |
| 15 | R | pane | The same text for every status | AC-05, AC-06; TR-72 | too large and compressed with 200, 401, 404, 500; Health and Inspector |
| 16 | G | pane | The other panes keep the last good data | AC-05; TR-20 without the notices | timed out, too large, compressed after a good refresh. Mutation: draw an empty snapshot |
| 17 | R | pane | The Inspector says `response too large`, `compressed response` below the run's header | AC-06; TR-21 | - |
| 18 | R | exports | `TOO_LARGE` and `COMPRESSED` are in `__all__` | C2-13 | - |
| 19 | R | pages | Both pages quote the two Health texts and the two Inspector texts exactly as drawn, and state 1 MiB for each answer | AC-15; TR-57, TR-58, TR-60 | extends `tests/docs/test_tui_page.py` |
| 21 | R | client | Spaces in the framing do not hold the loop: a failed connection. In a body they are normal, however many | stage 7, S7-1; its delta review, D-1 and D-2; M4 | 20,000 spaces with a character that h11 refuses after them: in a header, in folded lines, after a `100`, in the line of the first and of a later chunk (with a lone line feed), in a trailer; at once, in pieces of 700 and of 7 bytes; over TLS; behind a proxy and from the proxy; after the greeting of a SOCKS proxy. 1000 runs of 99 in a header, 1500 in the line of a chunk. 90 are normal, and so is a header with a similar name. 50,000 in a JSON string after a colon are normal, with a length, in large and small chunks, and until the connection closes |
| 22 | R | client | A server that picks HTTP/2, which nobody offered, is a failed connection | stage 7, S7-2 | whether the package `h2` is installed or not; the choice is simulated in Python's `ssl` |
| 23 | R | client | The reason of a failed connection has 500 characters at most | stage 7, S7-3 | 60,000 control characters in a header |
| 24 | R | client, framing | A status line of more than 4096 bytes, or a header or trailer with more than 4096 spaces and tabs, is a failed connection; **what is taken keeps little memory, on macOS with every supported Python** | outside check of pull request 110, F-1; the deliverable | the limits at their edge, also after a `103`; a header with the lines that continue it, in one piece and cut inside the lines. 15 headers of 6000 characters, and one of 80,000 without spaces, are normal (row 11, and R2-1's `Location` in row 8) |
| 25 | R | client | When the check could not be put on the connection, the request is not sent; when it saw nothing of the answer, the answer is not taken; neither ends the app | the same check, P2-1 | as with an httpcore that names its events otherwise; also when only the events of TLS have other names |
| 26 | R | framing | A head or a trailer with more than 4096 lines is a failed connection | attack of `526c0e2`, P1-1 | at once and in pieces; 3000 lines are normal (row 12), also in each of three heads |
| 20 | P | pages, docstrings | What to do. Too large: a server that holds more than 1 MiB cannot be shown; fewer Tools or shorter descriptions, or its own answer. Compressed: something in between compresses; connect without it. `HTTP 302`: check whether the address needs `https`. The client's docstring no longer names answers that raise | TR-57, TR-58 | both languages |

Existing tests have to pass unchanged. By hand, once: the client's tests on httpx 0.27.0 with Python 3.10.

## Design

- **The body is read as it comes** (`stream` and `aiter_raw`), counted, and given up one byte over the limit. Nothing is ever decompressed: an
  answer with a `Content-Encoding` is refused on its headers.
- **A response hook of httpx takes `Location` off the answer** before httpx looks at it. httpx builds the next request of a redirect even when it does
  not follow it, and that raises `InvalidURL`, `idna.IDNAError` and more. Taking the header away leaves nothing to raise, instead of a list of
  exceptions that would have to be complete. The client never used it.
- **A cookie jar that refuses everything,** with both protocols switched off, so that the standard library returns before it parses.
- **`ssl.SSLError` is caught** beside `httpx.HTTPError`, because the library does not turn it into its own error after the handshake. Any other
  exception still ends the app (AC-14); its output is T-0054's. **This departs from the spec's** "errors are not caught more widely than in 0.7.1" (contract surface); the ticket's deliverable,
  that no answer ends the app, needs it.
- Not taken: a list of exceptions to catch, which cannot be shown to be complete; httpx's transport without its client, which would mean to do
  the proxy settings of the environment ourselves.
- **The framing of an answer is looked at before h11 reads it** (`cantus/tui/_framing.py`). h11 matches a header, and the line in front of a chunk, with patterns that take time by the
  square of the spaces in a row: 90 kB held the loop for up to a minute, with `q` and the deadline without effect. Found at stage 7; 0.7.1 has it too. The trace callback, which already gets each
  connection, puts the check in front of `read`. It follows head, chunks and trailer the way h11 does, and refuses 100 whitespace characters in a row there and a line of a chunk over 4096 bytes, never anything in a body. The limits on the status line, on the spaces of one header and on the number of lines came later: rows 24 and 26.
  The repair for h11 is public and not merged, https://github.com/python-hyper/h11/pull/233; it covers both patterns.
  The first version only looked for a colon and 1000 spaces, anywhere. It missed the lines of chunks, and refused honest JSON: whoever calls a Tool could have hidden the steps of that run.
- Not taken: a limit on the length of the head, which would refuse the 3000 cookies of TR-71; other limits of httpcore, which are the same for every user of the library in the process.
- `FetchResult.error` gets two constants. They come before the status in `app.py`, so that a status of 200 does not read as an invalid response.

## Measured before the plan

On httpx 0.29.0 with Python 3.13 and httpx 0.27.0 with 3.10, with a prototype (Apple M1):

- Ten odd `Location` values give `HTTP 302` through the hook. Without it `//xn--a/` ends the TUI, and with `api-key` shows the key (T-0054).
- 100 MB offered: the server got rid of 3.4 MB. Endless `100 Continue`: `TIMED_OUT` at 2.04 s. Endless chunks of one byte: 1 MiB in 4.7 to 6.4 s.
- A damaged TLS record raises `ssl.SSLError`, no `httpx.HTTPError`, before the headers and in mid-body.
- `Set-Cookie2` of 80 kB: 0.36 s with the default jar, 0.0001 s with the refusing one.
- `json.loads` of the slowest 1 MiB found: 0.06 s, 0.09 s on 3.10. So parsing after the deadline, 1.2 s with gzip today, is bounded by the size.
- 19,000 answers with random status lines, headers and bodies, on both versions: nothing but `httpx.HTTPError`.

## Stage 8

On the ticket build, with the harness of T-0051: `control`, `gzip`, `toolarge`, `chunks`, `informational`, `real-server`, `poll-slow`, and a new one, `redirect`: `/introspection` answers
302 to `//xn--a/`, with `api-key`; the TUI stays, Health says `/introspection answered HTTP 302`, the key is 0 times in the output. The control is the same on the baseline, where
the key has to appear.

## Not covered

**Reading 1 MiB of JSON can take longer than "Measured before the plan" says.** That gave the parsing alone, 0.06 s. Half a million small lists are garbage-collected as well, on 3.13 once after the
parsing: 0.05 s mostly, and 0.25 to 0.3 s when it is a full collection; 0.45 to 1.1 s on a busy machine and with three such results kept, each of 42 MB. It is so in 0.7.1. Turning the collection off meanwhile only
moves it. A limit on the number of lists would need to read the strings apart, because a Tool's arguments may hold any brackets. So it stays, bounded by 1 MiB; the stage 8 answer that T-0049 has to pass is full of small objects.

**Only the body is limited to 1 MiB.** A head can have the 100 KiB of httpcore, and an endless run of chunk framing or `1xx` answers ends with the deadline; reading 8 MB of the dearest legal framing
took 0.85 s in all, in small parts (outside check). The check keeps an unfinished head as h11 does, and relies on that limit of 100 KiB. If a later httpcore reads by another method than `read`, the check would
not see it; the tests would.

The pages do not say how to save a server's own answer; T-0056 adds that. On Python 3.10.0 to 3.10.6,
which put no limit on the digits of a number, a number of 1 MiB holds it longer (0.8 s when simulated on 3.13, 10 s on 3.10). That drawing an answer within
1 MiB can hold the loop is T-0056's.

An answer whose head is one line of 168 kB takes about 48 MB for a moment while h11 matches it; the objects of 1 MiB of JSON take up to 46 MB.
A TLS server with a trusted certificate that asks for a Diffie-Hellman group of 10,000 bits costs 0.8 s of the loop for each connection, as in 0.7.1; an untrusted one cannot do it.

**A SOCKS proxy that closes early or answers with something else** ends the TUI: `socksio.ProtocolError`, which neither httpx nor httpcore turns into its
own error (run with a fake proxy; the same before this ticket). It needs the package `socksio`, which no extra of cantus installs. Left to T-0054, which has to cover
any exception. A proxy or a tunnel that is a real product; Windows. That Linux, too, lets a server get rid of less than 20 MB is shown by CI only. The size of the headers is the library's limit, not ours. A crash through anything else than an answer is
T-0054's.

## The challenger's objections

| Id | Objection | Answer |
|---|---|---|
| CH-1 | row 13 was no G row, and `TIMED_OUT` would have passed it | taken: R, with the gzip case, and the plain case has to be a normal result |
| CH-2 | 65,000 characters do not reach the limit; some cases are green today | taken: each case was run on the code of today and marked |
| CH-3 | T/2 needs T = 4 s | taken |
| CH-4 | 3000 cookies in each answer, not in all | taken |
| CH-5 | row 11 needs a `Set-Cookie` too, and a control | taken |
| CH-6 | the mutation cannot break the `100 Continue` half | taken: a second one |
| CH-7 | a reading of the spec and two contract items are missing | taken: above, and in the ticket |
| CH-8 | a generator left behind by stopping early | taken: row 2 looks at the tasks |
| CH-9 | SOCKS | confirmed by running; not covered, to T-0054 |
| CH-10 | the harness has no auth for a scenario, and "0 times" needs a control | taken |
| CH-11 | the page names a cause and no way out | taken: row 20 |
| CH-12 | rows 1 and 14 mix cases that pass today | 1,048,576 bytes and 25 of the 49 pairs are green today; the others red |

## Notes added during the work

- Rows 21 to 23 were added after stage 7, each red first. Row 8 has 301, 303, 307 and 308 as well, and one case that looks for the credential in the result.
- Row 13 sends its last byte at 0.85 T, not at 0.9 T; its first version did at 0.75 T. Its two cases send the same answer now, because this client does not ask for gzip: the first one is for the
  code before, and for a mutation.
- Row 21: the pieces of 7 bytes carry 2000 spaces, not 20,000. Its cases that are green without the check (90 spaces, bodies, similar names) guard against refusing too much. The usual spelling
  `Transfer-Encoding`, heads that end with line feeds alone, and the end of a chunk's line were added after the outside check.
- Row 22 has no case with the package `h2` installed. A real server cannot show it: Python's TLS server does not pick what was not offered, and then goes on with HTTP/1.1.
- `framing.py` holds 29 shapes of hostile framing: 0.06 s of processor time at most, where three of them took up to a minute.
- `agreement.py` sends random answers through the check and h11 at once: over 230,000 legal ones, none refused; as many hostile ones, no call over 0.05 s, against seconds without the check. A limit of 1000 let
  many runs of 999 take 0.36 s.
- Row 13 failed on CI with Python 3.10 (0.69 and 0.84 s) and 3.11 (0.64 and 0.68 s), and passed with 3.12. Before 3.12 a full garbage collection can run while JSON is read, and it goes through every object
  of the process. `json.loads` of this 1 MiB on an M1: 0.03 s; with five million other objects up to 0.23 s on 3.10 and 0.19 s on 3.11, 0.04 s on 3.12. With six million the test measured 1.3 s, and under 0.1 s since it
  sets aside (`gc.freeze`) what the suite holds. The TUI's own process holds few objects; the limit is unchanged.
- The limits of row 24 were 16,384 and 8192 at first, measured on Python 3.13 only. Where h11's patterns begin to keep memory depends on Python: from 15,500 characters of a status line on 3.10 and from 17,300 on 3.11 to
  3.14; from 14,000 to 24,000 gaps of a header (`memory_h11.py`, last part of `memory.txt`). So 16,384 bytes let 3.10 keep over 300 MB. The limits are 4096 now, and a test measures the most that the check takes, on the Python that runs it, with a control that does keep over 100 MB.
- **The memory is a matter of macOS.** On the Linux of CI (3.10 to 3.12) 100 answers with a status line or a header of 40,000 characters or gaps, without the check, leave 10 to 12 MB; the same on macOS over 100 MB. So the test and its control run on
  macOS only and are skipped elsewhere, where they would show nothing, and **CI, whose tests run on Linux, would not notice a limit that is too high.** Whoever changes these limits has to run the tests on a Mac, on 3.10 as well. Windows was not measured.
- **What row 25 can promise.** With the httpcore of today the check is on every connection before the request goes out. With another one inside `<2` that reports no events at all, the request, with its credential, has gone
  out before that shows, and h11 has read the answer: only then is it refused. If it also left out the `network_stream` of its answers, by which they are told from those of a mocked transport, it would not be refused at all.
