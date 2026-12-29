# Traceability: who receives the token of `cantus tui`

> **2026-12-29:** frozen after review round 2. Where `ticket-rules.md`, section 2, differs from this file, `ticket-rules.md` holds. The user confirmed Q3 and Q4 on 2026-12-29 (its section 1).

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Decisions: `requirement.md` (D1 to D14).
Where this file and the spec disagree, fix this file first.

## 1. Terms

| Term | Meaning here |
|---|---|
| **Client** | `cantus.tui.client.IntrospectionClient`, also the one that `cantus tui`, `run_tui` and `CantusTUI` make |
| **Token** | the value of `CANTUS_SERVE_BEARER_TOKEN` (mode `bearer`) or `CANTUS_SERVE_API_KEY` (mode `api-key`) at the moment the client is made. An empty or unset variable, and mode `none`, is **no token** |
| **Host** | the host of `--url` or `url` as the HTTP library parses it, in lower case and without brackets: the one that a request would go to |
| **This machine** | the host is `localhost`, or an IP literal in `127.0.0.0/8`, `::1` or in `::ffff:127.0.0.0/104`, without a zone (`%lo0`). Nothing is looked up. Every other host is **another computer**. An empty host is neither |
| **Login** | a user name or a password that the HTTP library parsed from the URL, not both empty. In `http://stu:12345/ab@host` there is none |
| **Known token** | the token without spaces at its start, if it then has 8 characters or more. A client that is not an `IntrospectionClient` has none |
| **Masked** | the known token is replaced by `***`, from left to right, wherever it stands whole. Without a known token nothing is |
| **Written forms** | the known token as it is; with each `\` doubled; that and each `'` written `\'`; percent-encoded (`quote(token, safe="")`), and that with `.` written `%2E`. No other form is promised |
| **Refused** | the system answers an attempt to connect with "connection refused". A connection that was made and reset at once, a deadline and any other error are not |
| **Report** | what `cantus tui`, `run_tui` or a `CantusTUI` prints when it ends by an `Exception` |
| **0.7.2** | the behaviour of `2580608` |

## 2. Interface shapes

### 2.1 Signatures

| Where | Added |
|---|---|
| `cantus tui` | `--allow-token-over-http`, a switch without a value |
| `run_tui`, `CantusTUI`, `IntrospectionClient` | keyword `allow_token_over_http: bool = False` |

No environment variable sets it. `CantusTUI` passes it to the client that it makes itself; with `client=` it is not used, as `url` and `auth_mode` are not.
The help of the flag: `Not needed for a server on this computer. Sends the bearer token or API key over http:// to another computer, where whoever is on the way, a proxy included, can read it.`

### 2.2 Texts

Each text comes out of the four entry points in the way that 0.7.2 has for a setting that cannot be used:

| Entry point | What happens |
|---|---|
| `IntrospectionClient(…)` | `ValueError` with the text |
| `cantus tui` | one line on stderr, `cantus tui: error: ` and the text, before anything is drawn; status 1 |
| `run_tui(…)` | the same line; `SystemExit(1)` |
| `CantusTUI(…)` without `client=` | the app ends with status 1 and a report that holds the text |

A text that begins with `url` has `--` in front of it in a line on stderr, as in 0.7.2. No text repeats a value. MODE cannot be reached on the command, nor BOOL.

| Id | Text |
|---|---|
| PLAIN | `a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)` |
| LOGIN | `url holds a user name or password, which would be sent in place of the bearer token; take it out of the address, or use api-key at the server and here` |
| SCHEME | `url has to begin with http:// or https:// when a token is used` |
| BOOL | `allow_token_over_http has to be True or False` |
| LEFT-OUT | `cantus tui: error: the app crashed, and the report was left out because it could show the token` (on stderr in place of a report, status 1; not a `ValueError`) |
| MODE | `auth_mode has to be "none", "bearer" or "api-key"` |

The client makes its checks in this order, and the first that fails counts: MODE, BOOL, `timeout`, the token can be sent, the certificates, the URL, SCHEME, LOGIN, PLAIN, the proxy settings (only for another computer). `poll_interval` keeps its place of 0.7.2: before all of them in `CantusTUI` and on the command, after them in `run_tui`.

## 3. Rows

### 3.1 Where a request goes

For `http` and `https`. Another scheme without a token behaves as in 0.7.2 (TR-27).

| Row | Host | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-01 | this machine | `HTTP_PROXY`, `HTTPS_PROXY` or `ALL_PROXY` names a proxy, in upper or lower case; `http` and `https`; each auth mode | the server gets the request and the token; the proxy gets no connection | AC-01 |
| TR-02 | this machine | the system names a proxy, before the start or while the TUI runs | the same; the system is not asked | AC-01 |
| TR-03 | this machine | a proxy setting that cannot be used (a port that is no number, `socks4://`, SOCKS without `socksio`, `fe80::/10` in `NO_PROXY`) | the client is made and works | AC-01 |
| TR-04 | another computer | any of TR-01 to TR-03 | as 0.7.2: the proxy is used; a setting that cannot be used gives its line | AC-01 |
| TR-05 | `localhost` | `127.0.0.1` accepts, with or without a listener on `[::1]`, also one that comes later | only `127.0.0.1` is connected to | AC-02 |
| TR-06 | `localhost` | every attempt of this client at `127.0.0.1` so far was refused, this one too; `[::1]` accepts | `[::1]` gets the request; the next request tries `127.0.0.1` first again | AC-02 |
| TR-15 | `localhost` | an attempt of this client at `127.0.0.1` ended otherwise than refused before, and this one is refused | the request fails with `ConnectError: …`; `[::1]` is not connected to. When `127.0.0.1` accepts again, requests succeed again | AC-02 |
| TR-16 | `localhost` | while one request is connecting to `[::1]`, TLS included, another of the same client reaches `127.0.0.1` | the first sends no request to `[::1]` and fails with `ConnectError: …` | AC-02 |
| TR-17 | `localhost` | two clients | what one has reached does not matter to the other | AC-02 |
| TR-07 | `localhost` | neither accepts | one failed result, `ConnectError: …`, as 0.7.2 | AC-02 |
| TR-08 | `localhost` | `127.0.0.1` accepts and then fails: reset at once, closed, bad TLS, no HTTP, silent; or the attempt fails in another way than refused (no answer until the deadline, no socket left) | that is the result; `[::1]` is not connected to | AC-02 |
| TR-19 | `localhost` | an attempt at `127.0.0.1` is given up, by a cancelled request, `aclose()` or the deadline, before the client knows how it ended | it decides nothing for later requests. So a connection that was made in that moment can go unnoticed (accepted) | AC-02 |
| TR-09 | `localhost` | the deadline | covers both attempts; when it passes while connecting: `ConnectTimeout: …` | AC-02 |
| TR-10 | `localhost` | `https`, a certificate for `localhost` only | accepted on either address; one for another name is refused | AC-02 |
| TR-11 | `localhost` | header `Host` | `localhost:<port>`, without the port where 0.7.2 leaves it out | AC-02 |
| TR-12 | `localhost` | the resolver has another address for it, or fails | it is not asked | AC-02 |
| TR-13 | `localhost` | a path in the URL (`http://localhost:8765/base`) | is kept, as 0.7.2 | AC-02 |
| TR-18 | hosts written oddly: `LOCALHOST`; `127.0.0.1\@evil.test`, `localhost#@evil.test`, `u@localhost`, `[::ffff:127.0.0.1]`, `0x7f.0.0.1`; `[::1%lo0]` | the check and the connection | read one parsed URL: `localhost`; `evil.test`; `localhost`; `localhost`; `::ffff:127.0.0.1`, all by the rules for that host; `0x7f.0.0.1` and `[::1%lo0]` are another computer | AC-02 |
| TR-14 | an IP literal of this machine | `[::1]`, `127.8.9.10` | only that address | AC-02 |

### 3.2 A token over `http://`

| Row | Scheme and host | Token | Flag | Expected | AC |
|---|---|---|---|---|---|
| TR-20 | `http`, also written `HTTP`, another computer: a name, an IPv4 or IPv6 address, this computer's own network address, a name that leads to `127.0.0.1`, `localhost.`, `0.0.0.0`, `127.1` | yes, each mode | no | PLAIN; nothing looked up, no connection | AC-03 |
| TR-21 | the same | yes | yes | as 0.7.2, a proxy included | AC-04 |
| TR-22 | the same | no (mode `none`; empty or unset variable) | either | as 0.7.2 | AC-04 |
| TR-23 | `http`, this machine | yes | either | sent, by 3.1 | AC-04 |
| TR-24 | `https`, any host | yes | either | sent, by 3.1 | AC-04 |
| TR-25 | `http://stu:12345`, `http://stu:12345/ab@host` (a login that went wrong) | yes | no | PLAIN: the host is `stu` | AC-03 |
| TR-26 | a scheme other than `http` and `https`, in any case of letters, or none: `ws`, `wss`, `ftp`, `192.168.1.20:8765` | yes | either | SCHEME; no connection | AC-03 |
| TR-27 | the same | no | either | as 0.7.2 | AC-04 |
| TR-28 | `http://`, `http://:8765`, `https://`: no host | yes | either | nothing is sent and PLAIN does not come; `down (server unreachable)`, as 0.7.2 | AC-04 |

### 3.3 The token of a client

| Row | Field | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-30 | the variable | changed, emptied or removed after the client was made | the client goes on sending the token it was made with | AC-05 |
| TR-31 | the variable | set only after the client was made | the client sends none; the guide says to set the variable first | AC-05, AC-14 |
| TR-32 | two clients | the variable differs when each is made, requests alternate | each server gets its own token only | AC-05 |
| TR-33 | the variable | cannot be sent, when the client is made | `ValueError` with the line of 0.7.2 | AC-05 |
| TR-34 | the variable | becomes one that cannot be sent, later | no effect; 0.7.2 raised at the request | AC-05 |
| TR-35 | proxy settings, another computer | changed later | read at every request, as 0.7.2 | AC-05 |
| TR-36 | the client | `repr` of it, of `vars()` of it and of every value there; `str`; `copy` and `pickle` are not promised to work | no token | AC-06 |
| TR-37 | a report | a crash while the client is made, connects, sends, reads, parses or closes, for every place that `tests/tui/test_no_secret.py` and `test_crash.py` break at `2580608`; each mode; built in, with an `IntrospectionClient` and with a client of one's own as `client=`; tokens of 1 and of 32 characters, the latter with `+ / = ' " \ . ~` in it | no variable; the type and the module and line (or frame) where it was raised. With an `IntrospectionClient`: byte for byte the same for two runs that differ in the token only, and in the login of the URL or of a proxy only | AC-06 |
| TR-38 | a report | Textual makes and prints one of its own, whatever the reason (the private method is gone, or not called) | LEFT-OUT in its place, status 1 | AC-06 |
| TR-53 | a report | making it fails | LEFT-OUT, and the app ends with status 1 | AC-06 |
| TR-54 | a report | an exception with `__rich__`; the failure of a worker, which Textual wraps | as for any other exception, with the place where it was raised first | AC-06 |
| TR-55 | a report | the app crashes before `on_mount` | no variables; masked if the client was given, else no token is known | AC-06 |
| TR-56 | a report | two errors, or `panic(…)` and an error | as Textual does: the first, and a note that there are more; none with variables | AC-06 |
| TR-57 | a `BaseException` that is no `Exception` (Ctrl+C at the shell) | any | as 0.7.2: Python prints it, without variables and not masked | AC-06 |
| TR-58 | a program that puts another console into `error_console` | a crash | gets the same report without variables; what Textual itself would add is not held back there. Not promised for later versions of Textual; the docstring says so | AC-06 |
| TR-39 | text that a subclass prints itself with `panic(…)` or `exit(message=…)` | any | printed as 0.7.2 | AC-06 |

### 3.4 Masking

| Row | Field | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-40 | every value from a server that one of the seven panes of `CantusTUI` draws: Sessions, Tools (names of arguments too), Queue, Permissions, Dataflow, Inspector (header and steps), Health | is the known token, holds it, or holds it several times | drawn as 0.7.2 draws the masked value | AC-07 |
| TR-41 | the same | the token stands where the value is cut (8 characters of a run id, 24, 80, 500), or beside a character that is escaped | the same: masked first, then cut and escaped. `***` can be cut as well | AC-07 |
| TR-59 | the same | a value of 900,000 characters, repeated by 999 edges, that almost holds the token again and again | masking looks at no more of a value than its limit needs; `q` ends the program within 1 s, as in 0.7.2 | AC-07 |
| TR-42 | the same | the value is a number whose digits are the token | masked | AC-07 |
| TR-43 | a refusal's `detail`, and the message of a library, in `FetchResult.error` | as TR-40 and TR-41 (120 and 500 characters); in a library's message each written form, because it can hold the `repr` of a line | masked, for Python callers too. The fixed values (`timed out`, …) are never changed, also when the token is that text | AC-07 |
| TR-44 | the token | 8 characters; 7; a space and 7 (`bearer`) | masked; as 0.7.2; as 0.7.2 | AC-07 |
| TR-45 | the token | split, shortened, in other case or encoded by the server | not promised; the page says so | AC-10 |
| TR-46 | a report: the message and the notes of an exception, of those it is chained to, and of the members of a group; for a `SyntaxError` its message and the line of text that it shows | the known token stands in it, in a written form | masked before anything is shortened | AC-08 |
| TR-51 | the same | a token of 7 characters or fewer that a server sent; any token with a client of one's own | can stand there, and the page says so | AC-10 |
| TR-52 | what the TUI itself writes to Textual's log about an error | any | the type of the error, no message. Textual writes the message of a failed worker there by itself, when somebody has switched its log on (`TEXTUAL_LOG`); the page says so | AC-08, AC-10 |
| TR-47 | a report | lines of source files, file names, the TUI's own words; the same words in a pane | unchanged, also when the token is such a word. A token that is written in the source can show, and the page says so | AC-08, AC-10 |
| TR-48 | what the TUI does with a value: the id in a request, selection, highlight, the mark `active`, edges and nodes of Dataflow, the counts in Health, whether a run has ended, comparing `FetchResult.error` | the value is or holds the token | by the value that the server sent | AC-09 |
| TR-49 | `FetchResult.data` | holds the token | as the server sent it | AC-09 |
| TR-50 | the public helpers and panes of `cantus.tui.widgets` outside the seven panes, and widgets that a subclass adds; an app with a client that is not an `IntrospectionClient`, one that wraps it included | the token in a value | drawn as 0.7.2: no token is known. The page and the guide say so | AC-09, AC-10 |

### 3.5 Options and variables of `cantus tui`

| Row | Option or variable | Missing | Malformed or at a limit | AC |
|---|---|---|---|---|
| TR-60 | `--allow-token-over-http`; `allow_token_over_http` | off | with a value (`=yes`): usage and status 2. A shortened name (`--allow`) works as for every flag; `--a`, which was `--auth-mode` in 0.7.2, fits two flags now: usage and status 2. In Python anything but a `bool` (`"False"`, `1`, `None`): BOOL, with or without a token | AC-04 |
| TR-61 | `--auth-mode`; `auth_mode` in Python | `none` | on the command as 0.7.2 (usage, status 2). In Python anything that does not equal one of the three, such as `"Bearer"`, `""` or `None`: MODE. `AuthMode` of `cantus.serve` is equal to its string and accepted | AC-11 |
| TR-62 | `--url` with a login | as 0.7.2 | beside a bearer token, on any host and with either flag: LOGIN. Beside an API key both are sent, and without a token the login, as 0.7.2; TR-20 holds for the API key. `http://@host` has no login | AC-12 |
| TR-63 | `--url`, `--poll-interval`, `SSL_CERT_FILE`, `SSL_CERT_DIR` | as 0.7.2 | as 0.7.2 | AC-13 |
| TR-64 | `CANTUS_SERVE_BEARER_TOKEN`, `CANTUS_SERVE_API_KEY` | no token | TR-33; the one of the other mode is not read | AC-05 |
| TR-65 | two faults at once | | the first in the order of section 2.2 | AC-13 |
| TR-66 | each entry point of section 2.2 | PLAIN, SCHEME, LOGIN, MODE, BOOL | as the table there | AC-17 |
| TR-67 | `CantusTUI(client=…)` | any `url`, `auth_mode`, `allow_token_over_http` beside it | not looked at, as 0.7.2 | AC-17 |
| TR-68 | `CantusTUI(allow_token_over_http=True)` and `run_tui(…)` | another computer over `http://` | passed on: the token is sent | AC-17 |
| TR-69 | the help of `cantus tui` | | the text of section 2.1 | AC-04 |

### 3.6 Texts for people, and the real program

| Row | Subject | Expected | AC |
|---|---|---|---|
| TR-70 | `docs/site/tui.md` and its mirror, what they say about `cantus tui` and `IntrospectionClient` | the flag with the command of section 4; PLAIN, LOGIN, SCHEME and LEFT-OUT in the table of lines, with causes (for PLAIN also: the `@` and the host of a login are missing); what is masked and what is not (TR-45, 47, 50, 51, 52), with the advice to use a random token; each risk of `requirement.md` by its own sentence: K4; `[::1]` with `localhost`, for each client anew; another program on `127.0.0.1` when the server listens elsewhere; the flag; a mistyped login; a login without a token | AC-10 |
| TR-71 | the same pages, the desktop quickstart, the serve page and their mirrors | no `NO_PROXY` for `cantus tui` and a server on this machine. **What they say about `curl` stays:** `curl` uses the proxy also for this machine and may try `[::1]` first, so its commands with a token keep `NO_PROXY` and `127.0.0.1` | AC-10 |
| TR-76 | docstrings of `cantus.tui`, `client`, `app` | say when the token is read, that the client keeps it, who raises what, and what a report has. None says "never stored on the client" | AC-10 |
| TR-72 | CHANGELOG and the guide from 0.7.2 to 0.7.3 | the items of section 4, the risks of TR-70, and what was not verified (spec, after AC-16) | AC-14 |
| TR-73 | `OPEN-QUESTIONS.md`; ADR-0020 | OQ-027 resolved; the risks of `requirement.md` with their terms and the user's words; OQ-026 K5 and OQ-028 J6, J7, J9 say what this epic changed. The ADR names the tests that check it | AC-14 |
| TR-74 | the installed command on macOS and Linux | section 5 | AC-15 |
| TR-75 | Windows | TR-01, TR-05 to TR-08 and TR-15 with the client class; the time of TR-06 is recorded. On Windows TR-07 may end in `ConnectTimeout` | AC-16 |
| TR-77 | the rule for this machine and that of `cantus serve` | the client works without the `serve` extra; a test finds the two rules equal for a list of hosts, zones excepted | AC-01 |

## 4. What changes for whoever upgrades

| # | Change | Kind |
|---|---|---|
| 1 | A token over `http://` to another computer is refused. A teacher who watches a class server in the local network now writes `cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http` | breaking |
| 2 | In Python the same with `allow_token_over_http=True` | breaking, and new |
| 3 | A client keeps the token it was made with, and one that is made before the variable is set sends none. Set the variable first; for a new token make a new client. A token that goes bad later no longer raises | breaking for code that changes the variable |
| 4 | A login in the URL beside a bearer token is refused | breaking |
| 5 | An unknown `auth_mode` raises `ValueError` | breaking for code with such a mistake |
| 6 | A server on this machine is asked directly, never through a proxy | changed |
| 7 | `localhost` is `127.0.0.1`, then `[::1]`; a server on `[::1]` beside another program on `127.0.0.1` needs `http://[::1]:…` | changed |
| 8 | A token of 8 characters or more is drawn as `***`, also in `FetchResult.error` | changed |
| 9 | The report of a crash prints no variables any more, also with a client of one's own; an exception with `__rich__` gets the same report | changed |
| 10 | With a token, an address without `http://` or `https://` is refused at the start | breaking |
| 11 | `--a` is no longer short for `--auth-mode` | breaking, small |

## 5. What stage 8 runs, and what it does not

`reports/probe/probe.py` runs the installed command. It prints a line `PASS`, `FAIL` or `SKIP` for each case; a case is skipped only for the system or because `--remote` is missing. On Linux nothing is skipped.

| Rows | Cases |
|---|---|
| TR-01, 02, 03 | `k2-*` |
| TR-05, 06, 08 (reset at once), 10, 11, 15 | `k3-*` |
| TR-20 (address, name), 21, 22, 25, 26 (`ws`) | `j3-*`, `j6-*` |
| TR-30, 32, 36, 60 (Python), 61, 62 | `k5-*`, `t77-*`, `j3-flag-is-a-bool` |
| TR-40, 41, 43, 44, 48, 59 | `k7-*` without `crash` |
| TR-37, 38, 46, 54 | `k7-crash-*` |
| both modes against a real `cantus serve` of the same build | `real-server` |

Every other row is shown by tests in `tests/tui` and `tests/docs` only (stage 5), and the record of the epic says so.

| Environment | Python | httpx, httpcore, anyio, textual, rich |
|---|---|---|
| macOS, oldest | 3.10 | the lowest that the `tui` extra allows and that install together; 0.27.0, 1.0.9, 4.16.0, 8.0.0, 14.2.0 on 2026-12-29 |
| macOS, newest | the newest in `.github/workflows/test.yml` on that day, at least 3.13 | the newest that the extra allows; versions recorded |
| Linux, `run-linux.sh` | 3.12 or later | the same |
