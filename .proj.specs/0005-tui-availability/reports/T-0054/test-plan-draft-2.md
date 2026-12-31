# T-0054 test plan (draft 2, not settled)

Ticket: `.proj.tickets/0005-tui-availability/T-0054-no-token-in-a-crash.md`, with its Comments. Spec: AC-14, AC-19 (TR-85), TR-55, TR-56, TR-82, TR-83, traceability 2.4. Base: `945850b`.

**Who decides.** The user's delegation 「可以，之後也照表」, extended on 2026-12-24 by 「三項都照建議」, lets the coordinating session settle this plan with the challenger's report. Design choices that users see, departures from the spec, merges and releases stay with the user. **The user has not read this plan.**

**The user's design choices, 2026-12-25,** reported by the coordinating session. Question: 「兩項都照建議嗎？也就是 T-0054 不改 proxy 與 `localhost`，只記下方向留給之後的 epic，並採用上面的訊息和遮蔽方式。」 Answer: 「兩項都照建議」. The texts are in the ticket's Comments. Nothing here changes who receives the credential.

The first draft, which the challenger read (`challenger.md`), is `test-plan-draft-1.md`. Its objections with the answers are at the end.

## For the user, before the first test

1. **What a crash still says.** The traceback stays, but the last line has no message of the library any more, only its type, a number of the system if there is one, and the places in the code, such as `MemoryError at cantus.tui.client:346 > … > httpcore._async.http11:88`. The message can hold the secret in any form. The user was told that the traceback stays without the secrets, not that the message goes. The spec (`spec.en.md:204`) says "same type, no cause or context" and nothing about the message.
2. **`--url http://127.0.0.1:99999`** gets the approved line for a mistyped address. The ticket's Comment lists it as a crash without a token and asks for no line.

Recommended: both as written.

## Words

- **Secret**: the token of the mode in use; user name and password in `--url`; user name and password in the address of a proxy, from any variable.
- **Searched for as**: token, user name, and each part of the password on both sides of a `/`, all made at random; percent-encoded and decoded; the printable part of a value that has other characters; `user:password` and `user:` in base64, as a header has them. The whole output counts, with the lines of boxes and all white space taken out, because a box can break a value over two lines.
- **Reason**: one of the five fixed texts (token of each mode, URL, proxy settings, certificates).

## Design

Prototype: `probes/prototype.diff`. It is evidence that this can work, not the code to copy.

1. **One way out of `cantus/tui/client.py` for an exception.** `IntrospectionClient.__init__` and the task of each request catch every `Exception` and raise a *new* one in its place.
   The new one has the same type, no cause, no context, no notes, no attributes of the old one, and one of two texts: a reason; or the name of the type, `errno` when it is a number, and `module:line` of every frame. Nothing is copied from the message.
2. **It is raised after the `except` block has ended,** in a frame of `client.py` whose variables hold no secret. `raise … from None` inside `except` is not enough: `__context__` would still hold the old one with all of its frames.
3. **The same type** is made with `cls.__new__(cls)` and `args`. When that fails, or the text cannot be read from it afterwards, the nearest base type for which it works is taken, so `except ValueError` still catches what was a `UnicodeEncodeError` (`probes/edge.txt`).
   When the replacement itself fails, a fixed `RuntimeError` leaves instead, and never an exception chained to the old one.
4. **Which message: by the step that failed, never by the text or type of the exception.** The constructor does one thing after the other: (a) the token of the mode; (b) the certificates, `OSError`; (c) an HTTP client for the URL **without** the environment (`trust_env=False`), so that `InvalidURL` can only mean `--url`; (d) the same **with** the environment,
   so that `InvalidURL`, `ValueError` or `ImportError` can only mean the proxy settings. Anything else in any step is unforeseen. In httpx 0.27.0 step (b) ignores a file that does not exist: then there is no error and no message.
5. **A port below 0 or above 65535 is an address that cannot be used** (step c). Today such a client is made and the first request ends the app. The port of a proxy is not looked at: such a setting ends the app with a traceback, without secrets, status 1.
6. **What a token may hold** is what the spec says (`traceability.md:26`, "Unusable token"): printable ASCII, no space at its ends; with K2-9's exception, a leading space with `bearer`, because there it is not the end of the header's value. The check runs at every request, so also when the environment has changed since.
7. **`run_tui` makes the client before the app.** For a reason it prints one line and raises `SystemExit(1)`. For anything unforeseen it lets the app make the client itself, so that Textual prints its traceback. After `app.run()` it raises `SystemExit` with the app's return code when that is not 0. `_cmd_tui` turns that `SystemExit` into the value that `main()` returns.
8. **The wrong scheme** gets a fixed text in `FetchResult.error`, because httpx names what stands before the first colon, which in `student:…@host` is the user name.
9. **`url` is no local variable of the constructor's frame** when it raises, and `repr` of the client masks everything from the scheme to the last `@`, also in a text that is no URL.
10. `_run`, `exit` and `on_unmount` of the app are not touched. Nor is `cantus/serve/`.

**Where the promise ends.** It holds for `IntrospectionClient` as cantus makes it, and for `cantus tui`.

- An exception from an injected client is that client's; the app passes it on as today.
- A subclass's own frames: what goes through the request's task or the constructor of the base class is cleaned; variables of the subclass's own methods outside it are not.
- `CancelledError`, `KeyboardInterrupt` and `SystemExit` pass unchanged. Textual does not print them, and Python's own traceback has no variables.
- What a server or proxy sends back is K7 of OQ-027.
- An attribute read on purpose, such as `client._base_url`, still has the password.

Not chosen: removing the frames of httpx from the traceback (the ticket's last Comment: the `repr` of the exception is printed too); replacing the secret in the text of an exception (each encoding would have to be known); one type for all (callers catch the types that are documented today); a crash screen of our own without variables, which would cover injected clients and the app's frames too, because it needs a private method of Textual and AC-14 asks for the frame with its variables.

## Measured on the prototype

The real app through `app.run()`: `probes/matrix.txt` (Python 3.13, httpx 0.29.0) and `probes/matrix-310.txt` (3.10, 0.27.0), 330 runs each: 18 places where the library fails with a `MemoryError`, 14 settings that cannot be used, all modes. "Old" is the base, "control" the new code with the replacement switched off.
`probes/matrix-carrying.txt` is the first of them again with an exception that has the secrets in its arguments, its cause and its notes.

- New: no secret in any of the 3 x 138 runs. Return code 1, and status 1 from `run_tui`, wherever something failed. On 3.10 a missing certificate file is no error, and `socksio` was installed, so `socks5://` was none either.
- **A natural crash, without changing the program:** `HTTP_PROXY=http://student:…@127.0.0.1:99999`. Old: the token once and the password in base64 twice, both versions.
- `probes/socks.txt`: a SOCKS proxy that breaks off or answers nonsense, by hand with `socksio`: old, the password three times, the token not; new, nothing.
- `probes/tests-on-prototype.txt`: ten files of `tests/tui` on the prototype, 815 passed, 3 failed: one test, see "Existing tests that change". `test_bounds.py` and `test_tui_extra.py` and the rest of the suite were not run on it.
- A caller that is itself inside an `except` finds its own exception in `__context__`, as with every exception in Python (`probes/edge.txt`).

**What serves as a control.** Two kinds, and each row says which it has:

- **(n)**atural: the old code, and the new code without the replacement, print the secret in that very case.
- **(c)**arrying: they print it only when the exception itself has it. That proves that the test looks at the right place and that nothing of the exception gets through, not that the place leaked before.

| Case | Token | User name or password |
|---|---|---|
| building, sending | n | n with a password in `--url`; a proxy's: building n on the old code only, sending n |
| connecting, head | n through an `http` proxy; else c | n through a proxy; else c |
| body, JSON | c | JSON n on the old code with a password in `--url`; else c |
| `CONNECT` of a proxy | c | c |
| bad port, raw `/` in the password of a URL or proxy | n | n |
| `socks4://` | n | n: the user name (httpx masks the password in the message) |
| `socks5://` without `socksio` | n | user name and password: none, httpx does not name them; c |
| `NO_PROXY=fe80::/10`, `192.168.1.500` | n | nothing secret in it |
| certificates, `--url` port 99999 | none: no frame has it. Only the line and the status are tested | none |
| any with auth `none` | no token is sent | as above |

## Seams

- **S1** the exception that leaves `IntrospectionClient(...)`, `snapshot()`, `health()`, `workflow()`. Judged by a helper that renders it with Rich's traceback with all variables, **no limit on lengths**, so stricter than Textual, and that also walks `args`, `vars`, `__cause__`, `__context__`, `__notes__` and the variables of each frame.
- **S2** `CantusTUI` through `app.run()` in a process of its own, 200 columns.
- **S3** `run_tui` and `cantus.cli.main()`, in a process of their own where the exit status is meant.
- **S4** the installed command in a terminal (stage 8).

## Rows

"Modes" is `bearer` and `api-key`; "all modes" adds `none`. Controls as in the table above; a control is an assertion of its own.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|---|
| 1 | R | S1 | **Anything while the client is built** | AC-14; first Comment | `MemoryError` and a carrying exception, in each of the steps (a) to (d); all modes; secrets in URL and proxy. Same type; in its text only type and places |
| 2 | R | S1 | **Anything during a request** | AC-14; TR-56, V2-14 | both kinds of exception while: the HTTP client is made, connecting, the `CONNECT` of a proxy, sending, the head, the body, the JSON, closing the connection; direct, through an `http` proxy, `https` through a proxy; all modes |
| 3 | R | S1 | Nothing hangs on the new exception | the coordinating session's point 3 | `__cause__`, `__notes__`, `vars`, `request`, `object`; its frames are of `client.py` only. `__context__` is None, or the caller's own exception when the caller is inside an `except`, never the one that was replaced. Mutations: raised inside `except`; `from None` there; the old object raised again |
| 3b | R | S1 | The replacement itself fails | design 3 | each of its helpers raises: a fixed `RuntimeError`, nothing chained, no secret |
| 4 | G | S1 | The types stay | contract | `MemoryError`, `RecursionError`, `NotImplementedError`, `OSError` and a subclass with its number, `SSLError`, `InvalidURL`; `workflow()` still gives `invalid run id` for an id that is far too long. Mutation: always `RuntimeError` |
| 4b | R | S1 | Types that cannot be made again | design 3 | own arguments in `__new__`, `UnicodeEncodeError`, an `ExceptionGroup` (3.11), a `str` that raises: the nearest base type, with the name of the first in the text. Mutation: `RuntimeError` at once |
| 5 | R | S2 | **A crash prints no secret, and Textual's traceback is still there** | AC-14; TR-56, the user's addition | one place of each kind of row 1 and 2, the port 99999 of a proxy, all modes. In the output: a frame of `cantus/tui/client.py` with its variables, `Traceback`, return code 1. Also with eager tasks, on Python 3.12 and later |
| 6 | R | S1 | `repr` masks the URL | R2-6 | with and without scheme, without password, `@` and `/` in the password, IPv6, upper case, a line break: `***`; a URL without `@` as it is |
| 6b | R | S1 | The constructor's own `ValueError` for `timeout` | R2-6 | a password in `url`: not in the variables of its frame. Natural control |
| 6c | G | S2 | A crash in the app's own code, with a password in `--url` | R2-6, the coordinating session's point 1 | in `on_mount` after the client is made; in a key's action; in `_fetch` between the two answers. Mutation for each: that frame keeps the URL in a variable; for the last: row 11's fixed text goes |
| 7 | R | S1 | A token that cannot be sent is refused | AC-14; TR-82, V2-13 | `天` inside, a newline inside and at the end, a tab and another control character inside, DEL, a space at the end, a space alone; for `api-key` also a space at the start; modes. `ValueError`, exactly the reason with the variable of the mode, no request at a loopback server |
| 7b | G | S1 | What can be sent is not refused | K2-9 | a leading space with `bearer` arrives at the server as today; every character from U+0020 to U+007E inside a token. Mutations: the token itself has to be without a space at the start; one character left out |
| 7c | G | S1, S2 | Only the token of the mode in use counts | C2-11 | bad values in both variables with `none`; in the other variable; unset and empty; an injected client. Mutations: both variables checked; checked in the app |
| 7d | R | S1 | A token that becomes unusable later | AC-14; TR-82 | all three calls: `ValueError` with the reason, not the proxy's result |
| 8 | R | S1 | A URL that cannot be used | AC-14, R2-6; Comment on the mistyped address | `192.168.1.500`, port `abc`, `-1`, `65536`, `99999`; each with user name and password too; a password with a raw `/`; all modes. `httpx.InvalidURL`, the URL's reason. Ports 0 and 65535 and none are accepted (G, mutation: each bound moved by one) |
| 9 | R | S1 | Proxy settings that cannot be used | AC-14, C2-1, R2-2, the user's addition | `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, each in both cases, with port `abc`, `socks4://`, `socks5://` with `socksio` made unimportable, each with user name and password, with a user name alone, and with a raw `/` in the password; `NO_PROXY=fe80::/10`; all modes. The types of today, the proxy's reason |
| 9b | R | S1 | The steps are told apart | the coordinating session's point 2 | both the URL and a proxy bad: the URL's reason; only the proxy: the proxy's, also when both would raise `InvalidURL`. Mutation: step (c) with the environment |
| 9c | G | S1 | Settings that change under the TUI stay a failed request | T-0052 | the existing test, with a password: not in `error`. Mutation: the exception's text put into `error` |
| 10 | R | S1 | Certificates that cannot be loaded | Comment on `SSL_CERT_FILE` | a missing file, a file without a certificate. Where httpx itself raises: the same type and the reason; where it does not (0.27.0, missing file): a client. The test asks httpx first, so it holds in both |
| 11 | R | S1 | The wrong scheme names no part of the URL | R2-6 | `student:…@host`, `htp://`: the fixed text |
| 11b | G | S1 | The other results have no secret either | R2-6, Comment on redirects | a URL with user name and password, refused and timed out; a redirect to `//xn--a/`, modes: `HTTP 302`. Mutations: the URL put into each text; the redirect's `Location` kept |
| 12 | R | S3 | One line, before anything is drawn | AC-14; TR-83, 2.4, the user's choice | each of the five reasons: stderr is exactly `cantus tui: error: ` and the text of the ticket's Comment, one line; stdout empty; the app is never run; status 1 |
| 13 | R | S3 | A crash ends with status 1 | AC-14; TR-83 | in a refresh, in a trace, in the app's own code: `SystemExit(1)` from `run_tui`, status 1 of the process |
| 13b | R | S3 | Something unforeseen while the client is built, each time it is tried | AC-14, 2.4 | Textual's traceback, no secret, status 1. If only the first try fails, the TUI runs (G; mutation: `run_tui` lets the first one out) |
| 14 | G | S3 | Leaving with `q` | TR-83 | `run_tui` returns `None`, status 0, stderr empty. Mutations: `SystemExit(0)` raised; a return code of `None` taken for a failure |
| 15 | R | S3 | `main()` returns 1 for `tui` | K2-2 | after a reason and after a crash: returned, not raised; `q`: 0; the missing extra: 1 (G); `--help` and a wrong flag still raise `SystemExit` (G). Mutation: every `SystemExit` turned into a value |
| 16 | G | S2 | TR-55 | AC-14 | T-0049's tests hold it; run with their mutations |
| 17 | R | pages | Both pages quote the four lines and the status | C2-14 | taken from what row 12 prints |
| 18 | P | pages | What the pages say about a crash | Comments on the TUI page; T-0061 | **On the screen** no longer says that a crash prints the token for the new release, and says that 0.7.1 does; true for both modes, a proxy's password, and `--url`; what a server sends back can still be shown. In **To a proxy**, "make the TUI crash" for `fe80::/10` becomes the line, in both languages; the rest of the items on a proxy and another program stays. The sentence "does not write the token into any tab itself" is read again. No new executable block, nothing on the form of headers |
| 19 | P | docstrings | What `client.py`, `run_tui` and `main()` say they raise | contract | the module's `UnicodeEncodeError`, the class's "Raises", the status |
| 20 | G | `CantusTUI` | `Up` between two rows with the same id | brief of the coordinating session, 2026-12-25 | from the second of two rows with one id to the first: the first one's `source`, `(loading…)`, one request. Mutation: only downward moves are counted (passes every test today, says the brief; run before the test is written) |
| 21 | test repair | `CantusTUI` | the drag from the border on Textual 8.0.0 | the same brief | there a drag that begins on the border selects nothing, and the test fails with `KeyError` (run on 8.0.0). It will accept both, nothing selected or below the text, and ask in both that the app goes on. Run on 8.0.0 and 8.2.8, T-0055's mutation of the guard again on 8.2.8 |
| 22 | R | harness | New scenarios and verdicts | V2-14 | counting in the forms above; a run whose command did not start, or whose secret was empty, is `NOT VERIFIED`; tests in `test_harness.py` |
| 23 | stage 8 | S4 | see below | AC-19; TR-85 | |

**Each R row fails first on the code before its slice, by its own assertion.** One that is green there becomes G with a mutation, and the record says so.

**Slices, the mechanism first,** so that the rows on it are red by themselves: 1, 3, 3b, 4b; 2; 6, 6b; 5 is run at the start against the old code, where it is red, and again here; 7, 7d; 10, 8, 9, 9b; 11; 13, 15; 12, 13b; 17; then the G rows and mutations; 20, 21; 22.
After 1 and 2, the "no secret" half of rows 7 to 10 is green; their red assertion is type and text.

**Mutations beside those named:** each of the two places that replace, switched off; the message copied into the new text, with a raw `/` in the password; the old exception's `args` kept; a reason for an unforeseen exception; the check of the token at a request left out; `_cmd_tui` returns 0; `run_tui` prints and returns.

## Stage 8

Wheel of the last product commit, in tmux, Python 3.13; the scenarios with `*` on 3.10 with httpx 0.27.0 as well. Tokens and passwords are made for the run and reach the program through the environment only. `bearer` and `api-key`, for passwords `none` too. Expected: 0 times in the whole output, status 1. Scenarios 1 to 6 run on the wheel of `945850b` as control: there the secret has to appear, but for the two marked (–), where only the line and the status are judged, and the status is 0.

1. First, as the Comment asks: `--url http://192.168.1.500:8765` `*` and `http://localhost:abc` `*`. The URL's line, no `Traceback`.
2. `bad-token` (TR-85) `*`, both variables.
3. The proxy's line: `ALL_PROXY=socks5://…` and `socks4://…`, `NO_PROXY=localhost,fe80::/10`; `proxy-password`: `HTTP_PROXY=http://student:…@127.0.0.1:abc` `*`.
4. The certificates' line: a missing `SSL_CERT_FILE` (–), and one without a certificate (–). On 3.10 a missing file is no error.
5. `--url` with a user name and password and a bad port.
6. **A real crash,** without changing the program: `HTTP_PROXY=http://student:…@127.0.0.1:99999` `*` and an `http://` address. `Traceback`, a frame of `client.py`, status 1. On the base the token and the password in base64 are there. And with `socksio` installed, `ALL_PROXY=socks5://student:…` whose listener breaks off; on the base the password only.
7. The redirect to `//xn--a/`, both modes: `HTTP 302`, no crash (fixed by T-0053, a guard).
8. `control`, then all other scenarios but `label` as guards.

## Existing tests that change

- `test_a_token_that_becomes_unusable_is_not_taken_for_something_else` in `test_client_deadline.py` expects `UnicodeEncodeError`. TR-82 asks for a `ValueError` that names the variable; `UnicodeEncodeError` is a kind of `ValueError`, but its text is made from the value itself. The test will expect `ValueError` with the reason.
- `test_a_drag_from_the_border_below_the_text_does_not_end_the_app`: row 21.

By running ten files on the prototype, no other one. If more show up, this session lists them here and reports.

## Readings and departures

1. **The message of an unforeseen exception goes, and a type that cannot be made again becomes its nearest base type.** The spec says "same type, no cause or context". Put to the user above (1).
2. **A port out of range gets a line** although no document asks for it. Put to the user above (2).
3. Traceability 2.4 names a line for the token only. The lines for URL, proxy and certificates are the user's choice of 2026-12-25; "after a crash: Textual's traceback" holds for everything else.
4. TR-56's "cantus/tui/client.py frame with local variables" is a frame of the request's task or of the call. The library's frames are gone, as the spec says.
5. The ticket's stage-8 "real crash through `ALL_PROXY=socks5://…`" gets a line now; scenario 6 is the real crash.
6. "Unusable token" is the spec's definition with K2-9's exception. A tab or another control character inside is refused although the libraries would send some of them; the message says "cannot be sent" then as well.
7. Rows 20 and 21 are about T-0055's tests. They are here because the coordinating session put them into this ticket's brief.

## Contract list, for T-0057

- `IntrospectionClient(...)` and its calls: an exception has the type it had, or the nearest base type that can be made again, and a fixed text or its type and places; no message of the library, no `__cause__`, and no attributes such as `errno`, `filename`, `name` or `request`. `UnicodeEncodeError` for the token is `ValueError` now.
- Tokens refused at once. Most could not be sent before either: with a space at the end the TUI used to say `unreachable`. New is the refusal of a tab or another control character inside.
- `FetchResult.error` for a wrong scheme has a fixed text.
- `httpx.InvalidURL` for a port out of range.
- `repr` of the client masks user name and password.
- `run_tui` raises `SystemExit(1)` after a crash or a reason; `cantus tui` has status 1 and `main()` returns 1. Before, 0.
- `run_tui` makes the client itself and hands it to `CantusTUI`.
- A socks proxy that breaks off still ends the TUI with a traceback, now with status 1.

## Not covered

- **Textual's own header** (handover of T-0055, from reading only): six drags over the tall header, then `Ctrl+C`, did not end the app on Textual 8.2.8 (`probes/header.txt`). The title is one line high there, so a selection cannot begin below its text. Not reproduced, no row.
- **A log file for TLS keys that cannot be written** (`SSLKEYLOGFILE`) fails in the same step as the certificates, so the line names the wrong setting (`probes/matrix.txt`, "keylog"). It is a tool for developers; the text is the user's.
- **A URL typed without `--url`** is repeated by argparse, `unrecognized arguments: …`, status 2, as anything typed there is.
- The port of a proxy out of range: a traceback, not the line for proxy settings.
- Windows; terminals other than tmux; the proxy settings of a system.

## The challenger's objections

`harness-challenger` (`claude-opus-5-6`, fresh context) on the first draft: **conditional**. It found no counterexample to the mechanism. It ran nothing.

| Id | Objection | Accepted | Answer and reason |
|---|---|---|---|
| O1 | the token's rule is not the spec's | yes | **right.** The spec's definition is taken; design 6, reading 6 |
| O2 | "no departure" is false: the message goes, some types change | yes | the sentence is gone; put to the user (1) |
| O3 | the line for a port out of range is the user's to decide | yes | put to the user (2) |
| O4 | rows 21 and 22 have no source | in part | the source is this ticket's brief, now named (rows 20, 21; reading 7). They stay, as the brief says |
| O5 | a sentence of the page on `fe80::/10` gets wrong | yes | row 18 |
| O6 | no row for the docstrings | yes | row 19 |
| O7 | `SSLKEYLOGFILE` is blamed on the certificates | yes, not changed | **run, right.** "Not covered": the text is the user's, the case is rare |
| O8 | a proxy's port out of range has no design | yes, not changed | run: a traceback without secrets, status 1. A check would have to read the environment as httpx does. It is stage 8's real crash now |
| O9 | a failure of the replacement would leak | yes | **right for the first prototype.** A fixed `RuntimeError`; row 3b, `probes/edge.txt` |
| O10 | `__context__` is the caller's when it is inside an `except` | yes | run, right; row 3 has the expected value |
| O11 | `RuntimeError` breaks `except ValueError`; walk the base types | yes | done; row 4b |
| O12 | the user name was not counted | yes | random and counted; all runs repeated. The old code prints it for `socks4://` |
| O13 | a password split at `/` is not found | yes | both parts are searched for; raw `/` in rows 8 and 9. Run: new 0, old 19 to 27 |
| O14 | "each row has a control" contradicts the data | yes | the table of controls, with reasons |
| O15 | the carrying exception proves less | yes | said there |
| O16 | row 13b mixes R and G, its mutations do not bite | yes | split: 6b (R), 6c (G) with others |
| O17 | G rows without mutations | yes | named in 4, 8, 9c, 11b |
| O18 | the order makes the main rows green too early | yes | the mechanism comes first |
| O19 | stage 8's crash has no control for the token | yes | port 99999 of a proxy: **run on the old code, token and password are there** |
| O20 | no control on 3.10 | yes | run: `probes/matrix-310.txt` |
| O21 | three claims without output | yes | `socks.txt`, `tests-on-prototype.txt`. The time to make a client is left out: nothing rests on it |
| O22 | the user name can be in a variable of the app | yes | the fixed text; rows 6c, 11 |
| O23 | argparse repeats what was typed | yes, not changed | "Not covered" |
| O24 | too few clues are left | yes | its alternative B, but for the type of the cause: all places and `errno` |
| O25 | the contract list misses items | yes | added |
| O26 | the client is built twice | yes | row 13b has both cases |
| Alternative A | a crash screen without variables | no, as it advises | "Not chosen", with the reason |

None is set aside but alternative A; O7, O8 and O23 are accepted as findings and not changed.
