# T-0054 test plan (draft 1, not settled)

Ticket: `.proj.tickets/0005-tui-availability/T-0054-no-token-in-a-crash.md`, with its Comments. Spec: AC-14, AC-19 (TR-85), TR-55, TR-56, TR-82, TR-83, traceability 2.4. Base: `945850b`.

**Who decides.** The user's delegation 「可以，之後也照表」, extended on 2026-12-24 by 「三項都照建議」, lets the coordinating session settle this plan with the challenger's report. Design choices that users see, departures from the spec, merges and releases stay with the user. **The user has not read this plan.**

**The user's design choices, 2026-12-25,** reported by the coordinating session. Question: 「兩項都照建議嗎？也就是 T-0054 不改 proxy 與 `localhost`，只記下方向留給之後的 epic，並採用上面的訊息和遮蔽方式。」 Answer: 「兩項都照建議」. The texts are in the ticket's Comments. Nothing here changes who receives the credential.

## Words

- **Secret**: the token of the mode in use; user name and password in `--url`; user name and password in the address of a proxy, from any variable.
- **Searched for as**: written; percent-decoded; the printable part of a value that has other characters; and `user:password` in base64, as a header has it. The whole output counts, with the lines of boxes and all white space taken out, because a box can break a value over two lines.
- **Reason**: one of the five fixed texts (token of each mode, URL, proxy settings, certificates).

## Design

Prototype: `probes/prototype.diff`. It is evidence that this can work, not the code to copy.

1. **One way out of `cantus/tui/client.py` for an exception.** `IntrospectionClient.__init__` and the task of each request catch every `Exception` and raise a *new* one in its place.
   The new one has the same type, no cause, no context, no notes, no attributes of the old one, and one of two texts: a reason, or the type and the module and line where the old one was raised, such as `MemoryError at httpcore._async.http11:88`. Nothing is copied from the message.
2. **It is raised after the `except` block has ended,** in a frame of `client.py` whose variables hold no secret. `raise … from None` inside `except` is not enough: `__context__` would still hold the old one with all of its frames.
3. **The same type** is made with `cls.__new__(cls)` and `args`. A type that cannot be made so, or whose text cannot be read afterwards, becomes `RuntimeError`, with the name of the type in the text. An `ExceptionGroup` is one.
4. **Which message: by the step that failed, never by the text or type of the exception.** The constructor does one thing after the other: (a) the token of the mode; (b) the certificates, `OSError`; (c) an HTTP client for the URL **without** the environment (`trust_env=False`), so that `InvalidURL` can only mean `--url`; (d) the same **with** the environment,
   so that `InvalidURL`, `ValueError` or `ImportError` can only mean the proxy settings. Anything else in any step is unforeseen. In httpx 0.27.0 step (b) ignores a file that does not exist: then there is no error and no message.
5. **A port below 0 or above 65535 is an address that cannot be used** (step c). Today such a client is made and the first request ends the app, with `OverflowError` or an exception group.
6. **What a token may hold** is decided on the value of the header, as httpx and h11 do: ASCII, no white space at its ends, and none of NUL, CR, LF, VT and FF. `probes/probe-313.txt`: 2088 values, no difference to what the two libraries do. The check runs at every request, so also when the environment has changed since.
7. **`run_tui` makes the client before the app.** For a reason it prints one line and raises `SystemExit(1)`. For anything unforeseen it lets the app make the client itself, so that Textual prints its traceback. After `app.run()` it raises `SystemExit` with the app's return code when that is not 0. `_cmd_tui` turns that `SystemExit` into the value that `main()` returns.
8. **`url` is no local variable of the constructor's frame** when it raises, and `repr` of the client masks everything from the scheme to the last `@`, also in a text that is no URL.
9. `_run`, `exit` and `on_unmount` of the app are not touched. Nor is `cantus/serve/`.

**Where the promise ends.** It holds for `IntrospectionClient` as cantus makes it, and for `cantus tui`.

- An exception from an injected client is that client's; the app passes it on as today.
- A subclass's own frames: what goes through the request's task or the constructor of the base class is cleaned; variables of the subclass's own methods outside it are not.
- `CancelledError`, `KeyboardInterrupt` and `SystemExit` pass unchanged. Textual does not print them, and Python's own traceback has no variables.
- What a server or proxy sends back is K7 of OQ-027.
- An attribute read on purpose, such as `client._base_url`, still has the password.

Not chosen: removing the frames of httpx from the traceback (the ticket's last Comment: the `repr` of the exception is printed too); replacing the secret in the text of an exception (each encoding would have to be known); one type for all (callers catch the types that are documented today).

## Measured on the prototype

`probes/matrix.txt` (Python 3.13, httpx 0.29.0) and `probes/matrix-python310-httpx0270.txt`: the real app through `app.run()`, 18 places where the library fails, 9 settings that cannot be used, the modes `bearer`, `api-key` and `none`, a token, a password with `/` in it, both made for the run. "Control" is the new code with the replacement switched off.

- New: no secret in any of the 108 runs of each version, return code 1; `run_tui` ends with status 1. On 3.10 a missing certificate file is no error, and `socksio` was installed, so `socks5://` was none either.
- Base and control print the token for: building, sending, `socks5`, `socks4`, a bad port of a proxy, `NO_PROXY=fe80::/10`, a mistyped URL, and through a proxy also connecting and the answer's head. They print the password as typed for a bad port, and in base64 for connecting, sending and the head.
- **With a plain `MemoryError` they print none** for: connecting directly, the head of a direct answer, the body, the JSON, the certificates, a port of 99999. Textual cuts long lists there, or no frame holds it. **So these places get a second kind of exception, which carries the secret itself** in its arguments, its cause and its notes: `probes/matrix-carrying.txt`, where base and control print it everywhere it was tried but in the JSON place,
  because that carrier is a `ValueError`, which there means "invalid JSON". The tests use one that is not.
- `probes/socks.py.txt`, run by hand with `socksio`: a SOCKS proxy that breaks off or answers nonsense ends the app with `ProtocolError`; base: password three times; new: 0.
- Of the existing tests that were run on the prototype (`test_client`, `test_client_deadline`, `test_client_answers`, `test_background`, `test_failed_answers`, `test_app`, `test_cli_tui`), one fails, in its three cases; see "Existing tests that change". The rest of the suite was not run on it.
- Making a client takes 3.4 ms, before and after.

## Seams

- **S1** the exception that leaves `IntrospectionClient(...)`, `snapshot()`, `health()`, `workflow()`. Judged by a helper that renders it with Rich's traceback with all variables, **no limit on lengths**, so stricter than Textual, and that also walks `args`, `vars`, `__cause__`, `__context__`, `__notes__` and the variables of each frame.
- **S2** `CantusTUI` through `app.run()` in a process of its own, 200 columns.
- **S3** `run_tui` and `cantus.cli.main()`, in a process of their own where the exit status is meant.
- **S4** the installed command in a terminal (stage 8).

## Rows

"Modes" is `bearer` and `api-key`; "all modes" adds `none`. Each row about a secret has a control: the replacement switched off must print it, in the same form.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|---|
| 1 | R | S1 | A token that cannot be sent is refused | AC-14; TR-82, V2-13 | `天` inside, newline inside and at the end, space and tab at the end, space alone; for `api-key` also a space at the start; modes. `ValueError`, exactly the reason with the variable of the mode, no request at a loopback server. Search for the printable part |
| 1b | G | S1 | What can be sent is not refused | K2-9 | a leading space with `bearer` arrives at the server as today; every character up to 255 and five others, at the start, in the middle and at the end: the same verdict as httpx and h11 give. Mutations: `strip()` of the token; the check of the ends left out |
| 2 | G | S1, S2 | Only the token of the mode in use counts | C2-11 | bad values in both variables with `none`; in the other variable; unset and empty; an injected client. Mutations: both variables checked; checked in the app |
| 3 | R | S1 | A token that becomes unusable later | AC-14; TR-82 | all three calls: `ValueError` with the reason, not the proxy's result |
| 4 | R | S1 | A URL that cannot be used | AC-14, R2-6; Comment on the mistyped address | `192.168.1.500`, port `abc`, `-1`, `65536`, `99999`; each with a user name and password as well; a password with `/`, which httpx reads as a port; all modes. `httpx.InvalidURL`, the URL's reason. Ports 0 and 65535 and none are accepted (G) |
| 5 | R | S1 | Proxy settings that cannot be used | AC-14, C2-1, R2-2, the user's addition | `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, each in both cases, with a bad port, `socks4://`, `socks5://` with `socksio` made unimportable, each with user name and password; `NO_PROXY=fe80::/10`; all modes. The types of today (`InvalidURL`, `ValueError`, `ImportError`), the proxy's reason |
| 5b | R | S1 | The steps are told apart | the coordinating session's point 2 | both the URL and a proxy bad: the URL's reason; a good URL and a bad proxy: the proxy's, also when both raise `InvalidURL`. Mutation: step (c) with the environment |
| 5c | G | S1 | Settings that change under the TUI stay a failed request | T-0052 | the existing test; no secret in `error` |
| 6 | R | S1 | Certificates that cannot be loaded | Comment on `SSL_CERT_FILE` | a missing file, a file without a certificate. Where httpx itself raises: the same type and the reason; where it does not (0.27.0, missing file): a client. The test asks httpx first, so it holds in both |
| 7 | R | S1 | **Anything while the client is built** | AC-14; first Comment | `MemoryError`, and an exception that carries the secret, in each of the steps (a) to (d); all modes; secrets in URL and proxy. Same type, only the type and the place in its text |
| 8 | R | S1 | **Anything during a request** | AC-14; TR-56, V2-14 | both kinds of exception while: the HTTP client is made, connecting, the `CONNECT` of a proxy, sending, the head, the body, the JSON, closing the connection; direct, through an `http` proxy, `https` through a proxy; all modes |
| 9 | R | S1 | Nothing hangs on the new exception | the coordinating session's point 3 | `__cause__`, `__context__`, `__notes__`, `vars`, `request`, `object` of a `UnicodeEncodeError`; also when the caller is itself inside an `except`; its frames are of `client.py` only. Mutations: raised inside `except`; `from None` there; the old object raised again |
| 10 | G | S1 | The types stay | contract | `MemoryError`, `RecursionError`, `NotImplementedError`, `OSError` and a subclass, `SSLError`, `InvalidURL`; `except httpx.InvalidURL` in `workflow()` still gives `invalid run id` for an id that is far too long |
| 10b | R | S1 | Types that cannot be made again | design 3 | one with arguments of its own in `__new__`, an `ExceptionGroup` (3.11), one whose `str` raises, one whose `str` shows a class attribute with something else: `RuntimeError` with the name of the type |
| 11 | G | S1 | The results have no secret either | R2-6, Comment on redirects | `FetchResult.error` for a URL with user name and password that is refused, times out, has the wrong scheme; a redirect to `//xn--a/`, modes: `HTTP 302`. Mutation: the redirect's `Location` kept, which T-0053 has |
| 12 | R | S1 | `repr` masks the URL | R2-6 | with and without scheme, without password, `@` and `/` in the password, IPv6, upper case, a line break: `***`; a URL without `@` as it is |
| 13 | R | S2 | **A crash prints no secret, and Textual's traceback is still there** | AC-14; TR-56, the user's addition | building, connecting, sending, head, body, JSON; the settings of rows 4 to 6; URL, `http` proxy, `https` proxy with a password; all modes. In the output: a frame of `cantus/tui/client.py` with its variables, `Traceback`, return code 1. Also with eager tasks, on Python 3.12 and later |
| 13b | G | S2 | A crash from somewhere else, with a password in `--url` | R2-6, the coordinating session's point 1 | an exception in the app's own code: in `on_mount` after the client is made, in a key's action, in a pane's update outside `_draw`; the constructor's own `ValueError` for `timeout`. No secret. Mutation: `repr` without the mask; `url` kept in the frame |
| 14 | R | S3 | One line, before anything is drawn | AC-14; TR-83, 2.4, the user's choice | each of the five reasons: stderr is exactly `cantus tui: error: ` and the text of the ticket's Comment, one line; stdout empty; no `Traceback`; the app is never run; status 1 |
| 14b | R | S3 | Something unforeseen while the client is built | AC-14, 2.4 | Textual's traceback, no secret, status 1 |
| 15 | R | S3 | A crash ends with status 1 | AC-14; TR-83 | a crash in a refresh, in a trace, in the app's own code: `SystemExit(1)` from `run_tui`, status 1 of the process |
| 16 | G | S3 | Leaving with `q` | TR-83 | `run_tui` returns `None`, status 0, stderr empty. Mutation: `SystemExit(0)` raised; a return code of `None` taken for a failure |
| 17 | R | S3 | `main()` returns 1 for `tui` | K2-2 | after a reason and after a crash: returned, not raised; `q`: 0; the missing extra: 1 (G); `--help` and a wrong flag still raise `SystemExit` (G) |
| 18 | G | S2 | TR-55 | AC-14 | T-0049's tests hold it; run with their mutations |
| 19 | R | pages | Both pages quote the four lines and the status | C2-14 | taken from what row 14 prints |
| 20 | P | pages | What the pages say about a crash | Comments on the TUI page; T-0061 | the item **On the screen** no longer says that a crash prints the token for the new release, and says that 0.7.1 does; true for both modes, a proxy's password, and `--url`; what a server sends back can still be shown; the items on a proxy and another program stay. The sentence "does not write the token into any tab itself" is read again. No new executable block, nothing on the form of headers |
| 21 | G | `CantusTUI` | `Up` between two rows with the same id | T-0055's check, gap 1 | from the second of two rows with one id to the first: the first one's `source`, `(loading…)`, one request. Mutation: only downward moves are counted (passes every test today) |
| 22 | test repair | `CantusTUI` | the drag from the border on Textual 8.0.0 | T-0055's check, gap 2 | there a drag that begins on the border selects nothing. The test accepts both, nothing selected or below the text, and asks in both that the app goes on. Run on 8.0.0 and 8.2.8, T-0055's mutation of the guard again on 8.2.8 |
| 23 | R | harness | New scenarios and verdicts | V2-14 | counting in the forms above; a run whose command did not start, or whose secret was empty, is `NOT VERIFIED`; tests in `test_harness.py` |
| 24 | stage 8 | S4 | see below | AC-19; TR-85 | |

**Each R row fails first on the code before its slice, by its own assertion.** One that is green there becomes G with a mutation. For the places that print nothing on the base with a plain `MemoryError`, the one that carries the secret is the red case.

**Slices:** 12; 1, 3; 6, 4, 5, 5b; 7, 9, 10b; 8; 13; 14, 14b; 15, 17; 19; then the G rows and mutations; 21, 22; 23.

**Mutations beside those named:** each of the two places that replace, switched off; the message copied into the new text; the old exception's `args` kept; a reason for an unforeseen exception; the check of the token at a request left out; `_cmd_tui` returns 0; `run_tui` prints and returns.

## Stage 8

Wheel of the last product commit, in tmux, Python 3.13; the scenarios with `*` on 3.10 with httpx 0.27.0 as well. Tokens and passwords are made for the run and reach the program through the environment only. `bearer` and `api-key`, for passwords `none` too. Expected: 0 times in the whole output, status 1. Scenarios 1 to 6 run on the wheel of `945850b` as control: there the secret has to appear, but for the two marked (c), and the status is 0.

1. First, as the Comment asks: `--url http://192.168.1.500:8765` `*` and `http://localhost:abc` `*`. The URL's line, no `Traceback`.
2. `bad-token` (TR-85) `*`, both variables.
3. The proxy's line: `ALL_PROXY=socks5://…` and `socks4://…`, `NO_PROXY=localhost,fe80::/10`; `proxy-password`: `HTTP_PROXY=http://student:…@127.0.0.1:abc` `*`.
4. The certificates' line: a missing `SSL_CERT_FILE` (c), and one without a certificate (c). On 3.10 a missing file is no error.
5. `--url` with a user name and password and a bad port.
6. **A real crash,** without changing the program: an environment with `socksio`, `ALL_PROXY=socks5://student:…@127.0.0.1:<port>` whose listener breaks off. `Traceback`, a frame of `client.py`, password and token 0 times, status 1. On the base the password is there; the token was not, in the run by hand.
7. The redirect to `//xn--a/`, both modes: `HTTP 302`, no crash (fixed by T-0053, a guard).
8. `control`, then all other scenarios but `label` as guards.

## Existing tests that change

- `test_a_token_that_becomes_unusable_is_not_taken_for_something_else` in `test_client_deadline.py` expects `UnicodeEncodeError`. TR-82 asks for a `ValueError` that names the variable; `UnicodeEncodeError` is a kind of `ValueError`, but its text is made from the value itself. The test will expect `ValueError` with the reason.
- `test_a_drag_from_the_border_below_the_text_does_not_end_the_app`: row 22.

By running seven files on the prototype, no other one. If more show up, this session lists them here and reports.

## Readings

1. Traceability 2.4 names a line for the token only. The lines for URL, proxy and certificates are the user's choice of 2026-12-25; "after a crash: Textual's traceback" holds for everything else.
2. TR-56's "cantus/tui/client.py frame with local variables" is a frame of the request's task or of the call, not of the library: the library's frames are gone on purpose.
3. The ticket's stage-8 "real crash through `ALL_PROXY=socks5://…`" gets a line now; scenario 6 is the real crash.
4. Design 5, a port out of range, uses the approved line for a mistyped URL. The Comment lists `:99999` as a crash without a token; it asks for no line there.

No departure from the spec was found.

## Contract list, for T-0057

- `IntrospectionClient(...)` and its calls: an exception has the type it had, but a fixed text or its type and place, no message of the library, and no `__cause__` or `__context__`. `UnicodeEncodeError` for the token is `ValueError` now. A type that cannot be made again is `RuntimeError`.
- Tokens refused at once: those that could not be sent before either. With white space at the end the TUI used to say `unreachable`.
- `httpx.InvalidURL` for a port out of range.
- `repr` of the client masks user name and password.
- `run_tui` raises `SystemExit(1)` after a crash or a reason; `cantus tui` has status 1 and `main()` returns 1. Before, 0.
- `run_tui` makes the client itself and hands it to `CantusTUI`.
- A socks proxy that breaks off still ends the TUI with a traceback, now with status 1.

## Not covered

- **Textual's own header** (handover of T-0055, from reading only): six drags over the tall header, then `Ctrl+C`, did not end the app on Textual 8.2.8 (`probes/header.txt`). The title is one line high there, so a selection cannot begin below its text. Not reproduced, no row.
- With a URL such as `student:…@host`, without `http://`, httpx takes the user name for the scheme, and `FetchResult.error` names it. The password is not there, and the TUI does not draw that text.
- Windows; terminals other than tmux; the proxy settings of a system.
- The place in the text of an unforeseen exception is its innermost frame; the frames between are lost for whoever looks for the defect.
