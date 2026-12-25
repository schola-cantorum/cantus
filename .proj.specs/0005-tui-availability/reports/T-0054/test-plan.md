# T-0054 test plan (settled; the third draft)

Ticket: `.proj.tickets/0005-tui-availability/T-0054-no-token-in-a-crash.md`, with its Comments. Spec: AC-14, AC-19 (TR-85), TR-55, TR-56, TR-82, TR-83, traceability 2.4. Base: `945850b`.

**Settled on 2026-12-25 by the coordinating session,** at `0ac0362`, before any test and any product code, under the user's delegation below. **The user has not read this plan.**

**Who decides.** The user's delegation 「可以，之後也照表」, extended on 2026-12-24 by 「三項都照建議」, lets the coordinating session settle this plan with the challenger's report. Design choices that users see, departures from the spec, merges and releases stay with the user.

**The user's design choices, 2026-12-25,** reported by the coordinating session. Question: 「兩項都照建議嗎？也就是 T-0054 不改 proxy 與 `localhost`，只記下方向留給之後的 epic，並採用上面的訊息和遮蔽方式。」 Answer: 「兩項都照建議」. The texts are in the ticket's Comments. Nothing here changes who receives the credential.

The first draft, which the challenger read (`challenger.md`), is `test-plan-draft-1.md`. Three reviewers of the coordinating session ran the prototype of the second, `test-plan-draft-2.md`. The objections and the points of that review with their answers are at the end.

## The user's answers to three questions

Reported by the coordinating session. Question (2026-12-25): 「1. 沒料到的當掉，只顯示錯誤類型和程式位置，不顯示原文。2. 其他不能用的網址，也顯示 `--url` 那一行說明。3. 修改那一個和 spec 衝突的既有測試。都同意的話，回「都照建議」就可以」. Answer: 「都照建議」.

Shown with it: for 1, that causes are harder to find, with a proxy's port 99999 as the example (`OverflowError` stays, "port must be 0-65535" goes); for 2, a port out of range and the host `xn--a`; for 3, `test_a_token_that_becomes_unusable_is_not_taken_for_something_else`, its expected type and text only. It covers nothing else. What the plan says on each:

1. **What a crash still says.** The traceback stays, but its last line has no message of the library any more, only types, a number of the system if there is one, and places in the code. The real one of scenario 6 (`probes/natural-crash.txt`), shortened: `ExceptionGroup: ExceptionGroup at cantus.tui.client:360 > … > anyio._backends._asyncio:871 [OverflowError at anyio._core._tasks:327 > … > asyncio.selector_events:649]`. The library's "port must be 0-65535" is gone.
2. **Addresses that get the approved line of `--url`** although no document asks for it: a port out of range, a host such as `xn--a`, and a byte that is no text.
3. **An existing test changes its expected type,** see "Readings and departures" 2.

## Words

- **Secret**: the token of the mode in use; user name and password in `--url`; user name and password in the address of a proxy, from any variable.
- **Searched for as**: token, user name, and each part of the password on both sides of a `/`, all made at random; percent-encoded and decoded; the printable part of a value that has other characters; `user:password` and `user:` in base64, as a header has them. The whole output counts, with the lines of boxes and all white space taken out, because a box can break a value over two lines.
- **Reason**: one of the five fixed texts (token of each mode, URL, proxy settings, certificates).

## Design

Prototype: `probes/prototype.diff`. It is evidence that this can work, not the code to copy.

1. **One way out of `cantus/tui/client.py` for an exception.** `IntrospectionClient.__init__` and the task of each request catch every `Exception` and raise a *new* one in its place.
   The new one has the same type, no cause, no context, no notes, no attributes of the old one, and one of two texts: a reason; or the name of the type, `errno` when its type is exactly `int`, and `module:line` of every frame. Nothing is copied from the message.
2. **Inside `except` nothing is done but to keep the exception in a variable.** The new one is made and raised after the block has ended, so whatever goes wrong on the way is not chained to the old one, a `KeyboardInterrupt` neither. Before the new one is raised the variable is deleted, because Textual shows the variables of that frame.
   **The callers are safe whatever the making does:** each calls it guarded, deletes the old exception, and then raises the new one, or a fixed `RuntimeError` when there is none. The making has no guard or fallback of its own.
3. **The same type** is made with `cls.__new__(cls)` and `args`; for an `SSLError` also `strerror`, or its `str` would be a tuple. When that fails, or `str` of it is neither the text nor its `repr`, as for `KeyError`, the nearest base type for which it works is taken, so `except ValueError` still catches what was a `UnicodeEncodeError`.
4. **An exception group is made again as a group.** Its members are treated in the same way, three levels deep, the first five of each group, and the text tells how many were left out, as in `[2 not shown]`. The group whose members are left out at the depth limit becomes an `Exception`, its nearest base type, because a group cannot be without members. Their types and places also stand in the group's own text, because Rich draws members only for Python's own groups: on Python 3.10 anyio raises those of the package `exceptiongroup`, the type is kept there too, and the text is the only place where a reader sees `OverflowError`. That package is not imported.
5. **Which message: by the step that failed.** The constructor goes through four steps, each with the types that mean "this setting cannot be used" and its reason:

   | Step | Does | Types | Reason |
   |---|---|---|---|
   | a | looks at the token of the mode | `ValueError` | token |
   | b | loads the certificates | `OSError` | certificates |
   | c | makes an HTTP client for the URL **without** the environment (`trust_env=False`), builds a request, reads its host and port; sends nothing | `InvalidURL`, `ValueError` | URL |
   | d | makes one **with** the environment | `InvalidURL`, `ValueError`, `ImportError` | proxy settings |

   Any other type in a step is unforeseen. So the type never says *which* setting it was. In httpx 0.27.0 step (b) ignores a path that is no file: then there is no error and no message.
6. **Addresses that cannot be used** (step c): what httpx refuses, a port below 0 or above 65535, a host such as `xn--a` that cannot be decoded, a surrogate anywhere. Today the last ones end the app, some at the first request. The port of a proxy is not looked at: such a setting ends the app with a traceback, without secrets, status 1.
7. **What a token may hold** is what the spec says (`traceability.md:26`, "Unusable token"): printable ASCII, no space at its ends; with K2-9's exception, a leading space with `bearer`, because there it is not the end of the header's value. The check runs at every request, so also when the environment has changed since.
8. **`run_tui` makes the client before the app.** For a reason it prints one line and raises `SystemExit(1)`. For anything unforeseen it lets the app make the client itself, so that Textual prints its traceback. After `app.run()` it raises `SystemExit` with the app's return code when that is not 0. **As built** (departure 3): an internal function does all of this and returns the status; `run_tui` raises `SystemExit` with it, and `_cmd_tui` returns it, so that `main()` does. Nothing is caught.
9. **The wrong scheme** gets a fixed text in `FetchResult.error`, because httpx names what stands before the first colon, which in `student:…@host` is the user name. The TUI does not draw it: it shows `down (server unreachable)`, as the spec says.
10. **`url` is no local variable of the constructor's frame** when it raises: the first line only stores it, the second deletes it, and everything that can fail comes after, and `repr` of the client masks everything from the scheme to the last `@`, also in a text that is no URL.
11. `_run`, `exit` and `on_unmount` of the app are not touched. Nor is `cantus/serve/`.

**Where the promise ends.** It holds for `IntrospectionClient` as cantus makes it, and for `cantus tui`.

- An exception from an injected client is that client's; the app passes it on as today.
- A subclass's own frames: what goes through the request's task or the constructor of the base class is cleaned; variables of the subclass's own methods outside it are not.
- **A `BaseException` that is no `Exception` passes unchanged:** `CancelledError`, `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`, a `BaseExceptionGroup`. Textual does not catch them either. The review raised some of them by hand while an answer was read: the TUI goes on until the user leaves, then Python prints the exception with its message, and the status is 0; while the client is built the status is 1.
  Python's own traceback has no variables, but it has the messages of chained exceptions; inside httpx, before the client's code sees the exception, `Ctrl+C` can still print one. No way was found in which this happens by itself.
- An exception class that is written to defeat this, for example one that keeps its arguments in the class or has a `__rich__`, is out of scope. The review found none among the classes that the libraries load.
- What a server or proxy sends back is K7 of OQ-027.
- An attribute read on purpose, such as `client._base_url`, still has the password.

Not chosen: removing the frames of httpx from the traceback (the ticket's Comment on workers: the `repr` of the exception is printed too); replacing the secret in the text of an exception (each encoding would have to be known); one type for all (callers catch the types that are documented today); a crash screen of our own without variables, which would cover injected clients and the app's frames too, because it needs a private method of Textual and AC-14 asks for the frame with its variables.

## Measured on the prototype

The real app through `app.run()`: `probes/matrix.txt` (Python 3.13, httpx 0.29.0) and `probes/matrix-310.txt` (3.10, 0.27.0), 354 runs each: 18 places where the library fails with a `MemoryError`, 16 settings that cannot be used, all modes. "Old" is the base, "control" the new code with the replacement switched off.
`probes/matrix-carrying.txt` is the first of them again with an exception that has the secrets in its arguments, its cause and its notes. The "old" lines but those of the two new settings are from the runs for the second draft; the code is the same. After the last corrections only "new" was run again: 3.13 as it is, and 3.10 with the carrying exception, 150 runs each, no secret; the last is not kept as a file.

- New: no secret in any of the 3 x 150 runs. Return code 1, and status 1 from `run_tui`, wherever something failed. On 3.10 a missing certificate file and a directory are no errors, and `socksio` was installed, so `socks5://` was none either.
- `probes/edge.txt` and `edge-310.txt`: ten odd exceptions, each step of the replacement broken, the whole of it, two at once, and `Ctrl+C` in each, at the constructor and at a request; every variable of `client.py`'s frames without a limit on length, and every chained exception and member: nothing. The same with the replacement switched off finds the secret. Also the types that another step claims, the certificates, and the addresses.
- **Natural crashes, without changing the program:** `HTTP_PROXY=http://student:…@127.0.0.1:99999`: old, the token once and the password in base64 twice, both versions; new, nothing, and `OverflowError` in the output on both versions. `--url http://student:…@xn--a:1`: old, user name and password, and the token with `api-key`; new, the line.
- `probes/badtoken.txt`: `CantusTUI` itself with an unusable token, at the start and after the first refresh, both modes: new, the reason in the traceback, the token 0 times. Old, `天` prints it; a space or a line break at the end ends nothing there.
- `probes/socks.txt`, from the second draft's prototype: a SOCKS proxy that breaks off or answers nonsense, by hand with `socksio`: old, the password three times, the token not; new, nothing.
- `main()` in a process of its own: 0 after `q`, 1 after the URL's line and after the natural crash.
- `probes/tests-on-prototype.txt`: all files of `tests/tui`, `tests/cli` and `tests/docs/test_tui_page.py` on the prototype: one test fails, in its three cases, see "Readings and departures" 2. The rest of the suite was not run on this prototype; the review ran much of it on the one before.
- A caller that is itself inside an `except` finds its own exception in `__context__`, as with every exception in Python.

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
| `socks5://` without `socksio` | n | n: the user name, three times; the password c |
| `NO_PROXY=fe80::/10`, `192.168.1.500` | n | nothing secret in it |
| host `xn--a` | n with `api-key`; `bearer` c, because httpx masks that header | n |
| a token with `天`, in `CantusTUI` | n | - |
| a token with a space or line break at an end | none: the old code does not crash. The reason and the count are tested | - |
| certificates, `--url` port 99999 | none: no frame has it. Only the line and the status are tested | none |
| any with auth `none` | no token is sent | as above |

## Seams

- **S1** the exception that leaves `IntrospectionClient(...)`, `snapshot()`, `health()`, `workflow()`. Judged by a helper that renders it with Rich's traceback with all variables, **no limit on lengths**, so stricter than Textual, and that also walks `args`, `vars`, `__cause__`, `__context__`, `__notes__`, the members of a group and the variables of each frame. It begins at the first frame of `client.py`: the test's own frames hold the secret.
- **S2** `CantusTUI` through `app.run()` in a process of its own, 200 columns.
- **S3** `run_tui` and `cantus.cli.main()`, in a process of their own where the exit status is meant.
- **S4** the installed command in a terminal (stage 8).

## Rows

"Modes" is `bearer` and `api-key`; "all modes" adds `none`. Controls as in the table above; a control is an assertion of its own.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions and expected result |
|---|---|---|---|---|---|
| 1 | R | S1 | **Anything while the client is built** | AC-14; first Comment | `MemoryError` and a carrying exception, in each of the steps (a) to (d); all modes; secrets in URL and proxy. Same type; in its text only type and places. **In every step also a type that only another step claims** (G): `OSError`, `ImportError`, `InvalidURL` in (a); `ValueError`, `ImportError`, `InvalidURL` in (b); `OSError`, `ImportError` in (c); `OSError` in (d): type and places, never a reason. Mutation: one `try` around all steps, the reason chosen by type |
| 2 | R | S1 | **Anything during a request** | AC-14; TR-56, V2-14 | both kinds of exception while: the HTTP client is made, connecting, the `CONNECT` of a proxy, sending, the head, the body, the JSON, closing the connection; direct, through an `http` proxy, `https` through a proxy; all modes |
| 3 | R | S1 | Nothing hangs on the new exception | the coordinating session's point 3 | `__cause__`, `__notes__`, `vars`, `request`, `object`; its frames are of `client.py` only. `__context__` is None, or the caller's own exception when the caller is inside an `except`, never the one that was replaced. Mutations: raised inside `except`; `from None` there; the old object raised again |
| 3b | R | S1 | A step of the replacement fails | design 2 | at the constructor and at a request: **each step that exists broken by itself,** `errno`, walking the traceback, the members of a group, making the new exception with a reason and without one; **the replacement as a whole;** and making the new one together with the fixed `RuntimeError`. No secret, nothing chained; the fixed `RuntimeError`, but for the last, where what the second one raises leaves. Mutations: a caller without its guard; the old exception not deleted |
| 3c | R | S1 | `Ctrl+C` in a step of the replacement | design 2 | `KeyboardInterrupt` in each step, at the constructor and at a request: the replaced exception is not in its chain. Only the chain is judged: Python's traceback shows no variables, and at that moment they still hold the old one. Mutation: the replacement made inside `except` and raised after it, which only this row notices |
| 3d | G | S1 | Odd exceptions leave clean | design 3 | one whose `args` raises: `LookupError`, its base type; one whose text cannot be hashed: `ValueError`, with the URL's reason in step (c); a subclass of `int` as `errno`. Mutation: the reason looked for in the old exception's `args` |
| 4 | G | S1 | The types stay | contract | `MemoryError`, `RecursionError`, `NotImplementedError`, `KeyError`, `OSError` and a subclass with its number, `SSLError`, `InvalidURL`; a subclass of `int` as `errno` is left out; `workflow()` still gives `invalid run id` for an id that is far too long. Mutation: always `RuntimeError`; `isinstance` for the number |
| 4b | R | S1 | Types that cannot be made again | design 3 | own arguments in `__new__`, `UnicodeEncodeError`, a `str` that raises: the nearest base type, with the name of the first in the text. Mutation: `RuntimeError` at once |
| 4c | R | S1 | An exception group stays one | design 4 | the group of a proxy's port 99999: `OverflowError` and its places in the group's text, and as its member; members that carry a secret; a group in a group; more than five members: the text has the number left out; four groups in one another: the text ends in `[2 not shown]` for the innermost one's two members, and that one is an `Exception`; an empty list of members cannot come. On 3.10 the type of the package `exceptiongroup`. Mutations: the members left out; the old members handed on |
| 5 | R | S2 | **A crash prints no secret, and Textual's traceback is still there** | AC-14; TR-56, TR-82, the user's addition | one place of each kind of row 1 and 2, the port 99999 of a proxy with `OverflowError` in the output, all modes. **An unusable token given to `CantusTUI` itself,** `天` inside, a line break and a space at the end, both modes, from the start and after the first refresh: the reason in the traceback. In the output: a frame of `cantus/tui/client.py` with its variables, `Traceback`, return code 1. Also with eager tasks, on Python 3.12 and later |
| 6 | R | S1 | `repr` masks the URL | R2-6 | with and without scheme, without password, `@` and `/` in the password, IPv6, upper case, a line break: `***`; a URL without `@` as it is. **An `@` in the path or query is taken for the end of a password,** so `http://h/~a@b/c` reads `http://***@b/c` and names another host: that is on purpose, because a password with a raw `/` cannot be told from it |
| 6b | R | S1 | The constructor's own `ValueError` for `timeout` | R2-6 | a password in `url`: not in the variables of its frame; the same for a `url` of `bytes`, which ends in a `TypeError`. Natural control |
| 6c | G | S2 | A crash in the app's own code, with a password in `--url` | R2-6, the coordinating session's point 1 | in `on_mount` after the client is made; in a key's action; in `_fetch` between the two answers. Mutation for each: that frame keeps the URL in a variable; for the last: row 11's fixed text goes, and the first answer is a plain variable again (stage 7, S1) |
| 7 | R | S1 | A token that cannot be sent is refused | AC-14; TR-82, V2-13 | `天` inside, a newline inside and at the end, a tab and another control character inside, DEL, a space at the end, a space alone; for `api-key` also a space at the start; modes. `ValueError`, exactly the reason with the variable of the mode, no request at a loopback server |
| 7b | G | S1 | What can be sent is not refused | K2-9 | a leading space with `bearer` arrives at the server as today; every character from U+0020 to U+007E inside a token. Mutations: the token itself has to be without a space at the start; one character left out |
| 7c | G | S1, S2 | Only the token of the mode in use counts | C2-11 | bad values in both variables with `none`; in the other variable; unset and empty; an injected client. Mutations: both variables checked; checked in the app |
| 7d | R | S1 | A token that becomes unusable later | AC-14; TR-82 | all three calls: `ValueError` with the reason, not the proxy's result |
| 8 | R | S1 | A URL that cannot be used | AC-14, R2-6; Comment on the mistyped address | `192.168.1.500`, port `abc`, `-1`, `65536`, `99999`; the host `xn--a`; a surrogate in the host, the password, the path and the query; each with user name and password too; a password with a raw `/`; all modes. The URL's reason, and `httpx.InvalidURL`, also for a surrogate in the host; for the host `xn--a` and a surrogate in password, path or query a kind of `ValueError`, as today. No connection to a loopback server. Ports 0 and 65535, none, and a good `xn--` name are accepted (G, mutation: each bound moved by one) |
| 9 | R | S1 | Proxy settings that cannot be used | AC-14, C2-1, R2-2, the user's addition | `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, each in both cases, with port `abc`, `socks4://`, `socks5://` with `socksio` made unimportable, each with user name and password, with a user name alone, and with a raw `/` in the password; `NO_PROXY` with `fe80::/10`, and with `[::1]`; all modes. The types of today, the proxy's reason |
| 9b | R | S1 | The steps are told apart | the coordinating session's point 2 | both the URL and a proxy bad: the URL's reason; only the proxy: the proxy's, also when both would raise `InvalidURL`. Mutation: step (c) with the environment |
| 9c | G | S1 | Settings that change under the TUI stay a failed request | T-0052 | the existing test, with a password: not in `error`. Mutation: the exception's text put into `error` |
| 10 | R | S1 | Certificates that cannot be loaded | Comment on `SSL_CERT_FILE` | a missing file, a file without a certificate, **a directory, and a file that may not be read** (left out where the user may read all, and on Windows). Where httpx itself raises: the same type and **`str(exc)` is exactly the reason**; where it does not (0.27.0: missing file, directory): a client. The test asks httpx first, so it holds in both. Mutations: only `FileNotFoundError` and `SSLError` caught; `strerror` not set |
| 11 | R | S1 | The wrong scheme names no part of the URL | R2-6 | `student:…@host`, `htp://`: the fixed text |
| 11b | G | S1 | The other results have no secret either | R2-6, Comment on redirects | a URL with user name and password, refused and timed out; a redirect to `//xn--a/`, modes: `HTTP 302`. Mutations: the URL put into each text; the redirect's `Location` kept |
| 12 | R | S3 | One line, before anything is drawn | AC-14; TR-83, 2.4, the user's choice | each of the five reasons: stderr is exactly `cantus tui: error: ` and the text of the ticket's Comment, one line; stdout empty; the app is never run; status 1 |
| 13 | R | S3 | A crash ends with status 1, and still shows the traceback | AC-14; TR-83, 2.4 | in a refresh, in a trace, in the app's own code: `SystemExit(1)` from `run_tui`, status 1 of the process. In the whole output `Traceback`, for the two requests a frame of `client.py`, and every secret 0 times. Mutation: the app's output dropped when it was given a client |
| 13b | R | S3 | Something unforeseen while the client is built, each time it is tried | AC-14, 2.4 | Textual's traceback, no secret, status 1. If only the first try fails, the TUI runs (G; mutation: `run_tui` lets the first one out) |
| 14 | G | S3 | Leaving with `q` | TR-83 | `run_tui` returns `None`, status 0, stderr empty. Mutations: `SystemExit(0)` raised; `SystemExit(1)` whenever the app has ended |
| 15 | R | S3 | `main()` returns 1 for `tui` | K2-2 | after a reason and after a crash: returned, not raised; `q`: 0; the missing extra: 1 (G); `--help` and a wrong flag still raise `SystemExit` (G). Mutation: every `SystemExit` turned into a value |
| 16 | G | S2 | TR-55 | AC-14 | T-0049's tests hold it; run with their mutations |
| 17 | R | pages | Both pages quote the four lines and the status | C2-14 | taken from what row 12 prints |
| 18 | P | pages | What the pages say about a crash | Comments on the TUI page; T-0061 | In both languages. **On the screen** no longer says that a crash prints the token for the new release, and says that 0.7.1 does; true for both modes, a proxy's password, and `--url`; what a server sends back can still be shown. **The advice in that item not to switch to a proxy that works, for an `http://` server, stays, and stands beside the quoted line for the proxy settings:** unset the variable; `NO_PROXY` alone does not take the line away, because httpx reads every setting (run in the review with `socks5://`). **Each quoted line has its common causes:** proxy: a SOCKS proxy without the package `socksio`, and how to install it, `socks4://`, a port that is no number, `fe80::/10` or `[::1]` in `NO_PROXY`; token: an invisible line break or space at its end, an invisible character at its start, such as a BOM; URL: host, port; certificates: a path that is wrong. In **To a proxy**, "make the TUI crash" becomes the line; the rest of the items on a proxy and another program stays. The sentence "does not write the token into any tab itself" is read again. No new executable block, nothing on the form of headers |
| 19 | P | docstrings | What `client.py`, `run_tui` and `main()` say they raise | contract | the module's `UnicodeEncodeError`, the class's "Raises", the status |
| 20 | G | `CantusTUI` | `Up` between two rows with the same id | brief of the coordinating session, 2026-12-25 | from the second of two rows with one id to the first: the first one's `source`, `(loading…)`, one request. Mutation: only downward moves are counted (passes every test today, says the brief; run before the test is written) |
| 21 | test repair | `CantusTUI` | the drag from the border on Textual 8.0.0 | the same brief | there a drag that begins on the border selects nothing, and the test fails with `KeyError` (run on 8.0.0). It will accept both, nothing selected or below the text, and ask in both that the app goes on. Run on 8.0.0 and 8.2.8, T-0055's mutation of the guard again on 8.2.8 |
| 22 | R | harness | New scenarios and verdicts | V2-14 | counting in the forms above; a run whose command did not start, or whose secret was empty, is `NOT VERIFIED`; tests in `test_harness.py` |
| 23 | stage 8 | S4 | see below | AC-19; TR-85 | |

**Each R row fails first on the code before its slice, by its own assertion.** One that is green there becomes G with a mutation, and the record says so.

**Slices, the mechanism first,** so that the rows on it are red by themselves:

1. The constructor's half of 1, 3, 3b, 3c and 4c, and 4b. Of row 1 the points that the base has: the token's header, the certificates, the HTTP client. Row 5 is run once before it, against the old code, where it is red.
2. 2, with the request's half of 3, 3b, 3c and 4c, and the proxy's port 99999.
3. 6, 6b. Then 5 without its token cases.
4. 7, 7d. Then the token cases of 5, and the case of 3b with a reason.
5. 10. Then 8 with step (c) of row 1; 9, 9b with step (d) of row 1. Then 11.
6. 13, 15; 12, 13b.
7. 17, with the pages of 18; 19.
8. The G rows and the mutations; 20, 21; 22.

**A case whose code comes in a later slice is not written before that slice; that holds for every row.** After 1 and 2, the "no secret" half of rows 7 to 10 is green; their red assertion is type and text.

**Mutations beside those named:** each of the two places that replace, switched off; the message copied into the new text, with a raw `/` in the password; the old exception's `args` kept; a reason for an unforeseen exception; the check of the token at a request left out; `_cmd_tui` returns 0; `run_tui` prints and returns.

## Stage 8

Wheel of the last product commit, in tmux, Python 3.13; the scenarios with `*` on 3.10 with httpx 0.27.0 as well. Tokens and passwords are made for the run and reach the program through the environment only. `bearer` and `api-key`, for passwords `none` too. Expected: 0 times in the whole output, status 1. Scenarios 1 to 6 run on the wheel of `945850b` as control: there the secret has to appear, but for the two marked (–), where only the line and the status are judged, and the status is 0.

1. First, as the Comment asks: `--url http://192.168.1.500:8765` `*` and `http://localhost:abc` `*`. The URL's line, no `Traceback`.
2. `bad-token` (TR-85) `*`, both variables.
3. The proxy's line: `ALL_PROXY=socks5://…` and `socks4://…`, `NO_PROXY=localhost,fe80::/10`; `proxy-password`: `HTTP_PROXY=http://student:…@127.0.0.1:abc` `*`.
4. The certificates' line: a missing `SSL_CERT_FILE` (–), and one without a certificate (–). On 3.10 a missing file is no error.
5. `--url` with a user name and password and a bad port, and with the host `xn--a`: the URL's line.
6. **A real crash,** without changing the program: `HTTP_PROXY=http://student:…@127.0.0.1:99999` `*` and an `http://` address. `Traceback`, a frame of `client.py`, **`OverflowError`**, status 1. On the base the token and the password in base64 are there. And with `socksio` installed, `ALL_PROXY=socks5://student:…` whose listener breaks off; on the base the password only.
7. The redirect to `//xn--a/`, both modes: `HTTP 302`, no crash (fixed by T-0053, a guard).
8. `control`, then all other scenarios but `label` as guards.

## Existing tests that change

- `test_a_token_that_becomes_unusable_is_not_taken_for_something_else` in `test_client_deadline.py`: `ValueError` with the reason in place of `UnicodeEncodeError`. A departure, see 2 below.
- `test_a_drag_from_the_border_below_the_text_does_not_end_the_app` in `test_inspector.py`: row 21.
- `test_cantus_tui_runs_with_only_the_tui_extra` in `tests/test_install_hints.py`: it replaces `_run_to_the_end` in place of `run_tui`; its assertions stay. Departure 3.

Before the implementation no other one was found: by this session in `tests/tui`, `tests/cli` and `tests/docs/test_tui_page.py`, by the review in `tests/legacy` and others. If more show up, this session lists them here and reports.

## Readings and departures

1. **Departure: the message of an unforeseen exception goes, and a type that cannot be made again becomes its nearest base type.** The spec says "same type, no cause or context" (`spec.en.md:204`). Approved, see above.
2. **Departure: an existing assertion changes that the spec did not foresee.** `spec.en.md:255`: "no other existing assertion should need to". The test, from T-0052, expects `UnicodeEncodeError`; TR-82 asks for a `ValueError` that names the variable, and a `UnicodeEncodeError` cannot carry that text, because it makes its own from the value. Approved, see above.
   Row 21 changes an assertion too, of a test that T-0055 wrote after the spec, for Textual 8.0.0; the brief of the coordinating session asks for it.
3. **An existing test changes that was not on the list.** The settled design had `_cmd_tui` catch the `SystemExit` of `run_tui`. ADR-0002 forbids that, which the full suite showed. The way without a handler makes the CLI call another function than `run_tui`, and `test_cantus_tui_runs_with_only_the_tui_extra` replaces the function that the CLI calls. Approved by the user, reported by the coordinating session.
   Question (2026-12-25): 「要照 A，核准改 `tests/test_install_hints.py` 的 `test_cantus_tui_runs_with_only_the_tui_extra` 嗎？」 Answer (2026-12-26): 「核准改測試」. Shown with it: an internal function returns the status, no signal is caught; in the test only the replaced function changes, and its stand-in returns a status; the two assertions stay: the command succeeds, and the URL arrives. It covers nothing else.
4. **Addresses that get a line** although no document asks for it (design 6). Approved, see above.
5. Traceability 2.4 names a line for the token only. The lines for URL, proxy and certificates are the user's choice of 2026-12-25; "after a crash: Textual's traceback" holds for everything else.
6. TR-56's "cantus/tui/client.py frame with local variables" is a frame of the request's task or of the call. The library's frames are gone, as the spec says.
7. The ticket's stage-8 "real crash through `ALL_PROXY=socks5://…`" gets a line now; scenario 6 is the real crash.
8. "Unusable token" is the spec's definition with K2-9's exception. A tab or another control character inside is refused although the libraries would send some of them; the message says "cannot be sent" then as well.
9. **"Whatever makes it fail"** in the ticket is read as any `Exception`. For the other kinds of `BaseException` see "Where the promise ends": message and status are then Python's.
10. Rows 20 and 21 are about T-0055's tests. They are here because the coordinating session put them into this ticket's brief.

## Changes since the plan was settled

- Departure 3: the exit status comes from an internal function.
- Stage 7, S1: while the TUI waits for the second answer, the first one is held in an object that does not show it. A server could nest its answer so deeply that Rich fails to draw it; then a crash did not end the app, on Python 3.12 and later. The same on the base. It is one more small class in `app.py`; `_run`, `exit` and `on_unmount` are as they were.
- One mutation showed that reading the host again after building the request does nothing (design 5, step c), so that line is not there.

## Contract list, for T-0057

- `IntrospectionClient(...)` and its calls: an exception has the type it had, or the nearest base type that can be made again, and a fixed text or its type and places; no message of the library, no `__cause__`, and no attributes such as `errno`, `filename`, `name` or `request`. A group stays a group, with members treated the same. `UnicodeEncodeError` for the token is `ValueError` now.
- Tokens refused at once. Most could not be sent before either: with a space at the end the TUI used to say `unreachable`. New is the refusal of a tab or another control character inside.
- `FetchResult.error` for a wrong scheme has a fixed text. It is for callers of the client; the TUI does not show it.
- Refused by the constructor, where the first request failed or ended the app: a port out of range (`httpx.InvalidURL`), a host such as `xn--a` (a `ValueError`).
- `repr` of the client masks user name and password. An `@` in a path or query is masked as well, and the host it then shows can be wrong.
- **`cantus tui` and `run_tui` print one line on stderr and do not start** when the token, the URL, the proxy settings or the certificates cannot be used. The four texts are in the ticket's Comments. For the certificates that is `SSL_CERT_FILE` only: a mistake in `SSL_CERT_DIR` gets no line, although the text names it.
- `run_tui` raises `SystemExit(1)` after such a line and after a crash; `cantus tui` has status 1 and `main()` returns 1. Before, 0. It still returns `None` when the user leaves.
- `run_tui` makes the client itself and hands it to `CantusTUI`. The CLI no longer calls `cantus.tui.run_tui`, but an internal function that does the same.
- A SOCKS proxy that breaks off still ends the TUI with a traceback, now with status 1. The CHANGELOG's known issue says that installing `socksio` avoids the crash; that is true of the start only.
- When not even the type of a failure can be told, a `RuntimeError` with a fixed text leaves the client.
- The report of a crash no longer has the message of the library, nor the first answer of a refresh while the second one is awaited.

## Not covered

- **Textual's own header** (handover of T-0055, from reading only): six drags over the tall header, then `Ctrl+C`, did not end the app on Textual 8.2.8 (`probes/header.txt`). The title is one line high there, so a selection cannot begin below its text. Not reproduced, no row.
- **`SSL_CERT_DIR`** that is missing, empty or a file is no error when the client is made; the TUI starts, and an `https` server can fail with a certificate error, `down (server unreachable)` on the screen. httpx 0.27.0 ignores a path that is no folder (read) and uses its own certificates. Run with 0.29.0 and 0.27.0 against a server on loopback, after the coordinating session had found it.
- **A log file for TLS keys that cannot be written** (`SSLKEYLOGFILE`) fails in the same step as the certificates, so the line names the wrong setting (`probes/matrix.txt`, "keylog"). It is a tool for developers; the text is the user's.
- **A program that turns on logging at INFO** gets httpx's line for each request with the whole URL, a password in it too. The same before this ticket; `cantus tui` never turns logging on.
- **A URL typed without `--url`** is repeated by argparse, `unrecognized arguments: …`, status 2, as anything typed there is, a token after `--auth-mode` as well.
- The port of a proxy out of range: a traceback that names `OverflowError`, not the line for proxy settings.
- An address without `http://`: `down (server unreachable)`, as the spec decides.
- **A password that httpx takes for a port.** `http://student:secret`, without `@host`, gets the URL's line. When the password is a number up to 65535, the address is a good one, the TUI starts, and the client's `repr` shows it, for example in a later crash. A password with a raw `/`, `?` or `#`, behind something that can be a port or is empty, makes the user name the host; the same in the address of a proxy. Neither can be told from an address that is meant so (stage 6, F11; stage 7, S3).
- An `OSError` while the certificates are loaded that has another cause, such as too many open files, gets the certificates' line (stage 6, F14).
- Windows; terminals other than tmux; the proxy settings of a system.

## The challenger's objections

`harness-challenger` (`claude-opus-5-6`, fresh context) on the first draft: **conditional**. It found no counterexample to the mechanism. It ran nothing.

| Id | Objection | Accepted | Answer and reason |
|---|---|---|---|
| O1 | the token's rule is not the spec's | yes | **right.** The spec's definition is taken; design 7, reading 8 |
| O2 | "no departure" is false: the message goes, some types change | yes | approved by the user, departure 1 |
| O3 | the line for a port out of range is the user's to decide | yes | approved by the user, reading 4 |
| O4 | rows 21 and 22 have no source | in part | the source is this ticket's brief, now named (rows 20, 21; reading 10). They stay, as the brief says |
| O5 | a sentence of the page on `fe80::/10` gets wrong | yes | row 18 |
| O6 | no row for the docstrings | yes | row 19 |
| O7 | `SSLKEYLOGFILE` is blamed on the certificates | yes, not changed | **run, right.** "Not covered": the text is the user's, the case is rare |
| O8 | a proxy's port out of range has no design | yes, not changed | run: a traceback without secrets, status 1. A check would have to read the environment as httpx does. It is stage 8's real crash now |
| O9 | a failure of the replacement would leak | yes | **right, and the second draft's answer was wrong:** its prototype guarded only a part, and a failure in the step before still printed token and password. Now nothing is done inside `except`, and the callers are safe whatever the making does; rows 3b and 3c |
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
| O24 | too few clues are left | yes | its alternative B: all places and `errno`, and since the third draft the members of a group. The type of a cause is still not told |
| O25 | the contract list misses items | yes | added |
| O26 | the client is built twice | yes | row 13b has both cases |
| Alternative A | a crash screen without variables | no, as it advises | "Not chosen", with the reason |

None is set aside but alternative A; O7, O8 and O23 are accepted as findings and not changed.

## The review of the second draft

Three reviewers of the coordinating session ran the prototype, each finding checked by another; the mechanism stays. Its points, in its numbers:

| Point | Taken | Where, and what was run |
|---|---|---|
| 1, the replacement can still leak | yes | **right.** Design 2; the reason is not read from a foreign exception any more, it comes from the step. Row 3b; `probes/edge.txt`, both versions |
| 2, the natural crash loses `OverflowError` | yes | design 4, row 4c, scenario 6; `probes/natural-crash.txt`. On 3.10 the text of the group has it, Rich does not draw the members |
| 3, `xn--a` and a surrogate in `--url` | yes | step (c), row 8, scenario 5; approved by the user. A surrogate in the host was refused by httpx already |
| 4, `str()` of an `SSLError` | yes | design 3, row 10 |
| 5, `errno` only when exactly `int` | yes | design 1, row 4; the sentence on such classes in "Where the promise ends" |
| 6, other `BaseException`s | yes | "Where the promise ends"; what happens then is from the review, not run again here |
| 7, logging at INFO | yes | "Not covered" |
| 8, the greedy mask | yes | stays; row 6, contract list |
| 9, TR-82 in `CantusTUI` | yes | row 5; `probes/badtoken.txt`, old and new |
| 10, a type that another step claims | yes | row 1 with the mutation; run |
| 11, a directory, an unreadable file | yes | row 10; run. httpx 0.27.0 takes a directory without an error |
| 12, row 13 looks at the output | yes | row 13 |
| 13, the order of row 1 | yes | "Slices" |
| 14, `socks5://` prints the user name | yes | table of controls; `probes/matrix.txt` has it three times |
| 15, a mutation that does not bite | yes | row 14 |
| 16, the advice on a proxy that works | yes | row 18, with the review's own finding that `NO_PROXY` does not take the line away |
| 17, causes beside each line | yes | row 18 |
| the test whose expected type changes | yes | departure 2; approved by the user |

None is set aside.

## The check of the third draft

The coordinating session had this draft attacked and checked again: no P0, no P1. Its ten corrections, in its numbers:

| Point | Where | Run |
|---|---|---|
| 1, the callers safe whatever the replacement does | design 2, row 3b | yes, both versions: clean; the prototype before it printed the secrets in the same cases |
| 2, `KeyboardInterrupt` in a step | row 3c, with the mutation | yes: only `KeyboardInterrupt` in the chain. The mutation was run by the check, not here |
| 3, a group cut at the depth limit | design 4, row 4c | yes: `[2 not shown]`, an `Exception` |
| 4, `url` in the constructor's frame | design 10, row 6b: the line cannot fail any more | yes, with `bytes` |
| 5, the slices | "Slices" | - |
| 6, a surrogate in the host | row 8 | yes: `edge.txt` |
| 7, the `repr` of the text | design 3 | yes: `KeyError` stays |
| 8, "whatever makes it fail" | reading 9 | - |
| 9, `[::1]` and a BOM | rows 9 and 18 | yes: both give their line |
| 10, only steps that exist are broken | row 3b; the others in row 3d | yes |

For the test helper of S1: Rich prints lines of the source around each frame, so a test whose own lines hold the secret finds it there. The secrets are made at random, not written in the test.
