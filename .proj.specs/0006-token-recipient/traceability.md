# Traceability: who receives the token of `cantus tui`

The single source of truth of this epic. `spec.en.md` is derived from it; every row reaches an acceptance criterion (AC). Decisions: `requirement.md` (D1 to D14).
Where this file and the spec disagree, fix this file first.

## 1. Terms

| Term | Meaning here |
|---|---|
| **Client** | `cantus.tui.client.IntrospectionClient`, also the one that `cantus tui`, `run_tui` and `CantusTUI` make |
| **Token** | the value of `CANTUS_SERVE_BEARER_TOKEN` (mode `bearer`) or `CANTUS_SERVE_API_KEY` (mode `api-key`) at the moment the client is made. An empty or unset variable, and mode `none`, is **no token** |
| **Host** | the host of `--url` or `url` as the HTTP library parses it, in lower case and without brackets: the one that a request would go to |
| **This machine** | the host is `localhost`, or an IP literal in `127.0.0.0/8`, `::1`, or in `::ffff:127.0.0.0/104`. Nothing is looked up. Every other host is **another computer** |
| **Login** | a user name or a password in front of the `@` of the URL, not both empty |
| **Masked** | every occurrence of the token, without spaces at its start, is replaced by `***`, when it then has 8 characters or more |
| **Report** | what the TUI prints when it crashes |
| **0.7.2** | the behaviour of `2580608` |

## 2. Interface shapes

### 2.1 Signatures

| Where | Added |
|---|---|
| `cantus tui` | `--allow-token-over-http`, a switch without a value |
| `run_tui`, `CantusTUI`, `IntrospectionClient` | keyword `allow_token_over_http: bool = False` |

No environment variable sets it. `CantusTUI` passes it to the client that it makes itself; with `client=` it is not used, as `url` and `auth_mode` are not.
The help of the flag: `Send the token over http:// to another computer. Not needed for a server on this computer. Whoever is on the way, a proxy included, can read the bearer token or API key.`

### 2.2 Texts

`cantus tui` and `run_tui` print one line to stderr, `cantus tui: error: ` and the text, before anything is drawn. The status is 1 (`run_tui`: `SystemExit(1)`). The constructor of the client raises `ValueError` with the text alone. A `CantusTUI` that makes its own client ends with status 1 and a crash report that holds the text, as for every setting that cannot be used in 0.7.2. No text repeats a value.

| Id | Text |
|---|---|
| PLAIN | `a token is not sent over http:// to another computer, because others on the way can read it; for a server on this computer use http://127.0.0.1, else https://, or accept that with --allow-token-over-http (in Python: allow_token_over_http=True)` |
| LOGIN | `--url holds a user name or password, which would be sent in place of the bearer token; take it out of the address, or use api-key at the server and here` |
| SCHEME | `--url has to begin with http:// or https:// when a token is used` |
| BOOL | `allow_token_over_http has to be True or False` |
| LEFT-OUT | `cantus tui: error: the app crashed, and the report was left out because it could show the token` (in place of a report, D9; not a `ValueError`) |
| MODE | `auth_mode has to be "none", "bearer" or "api-key"` |

The client makes its checks in this order, and the first that fails counts: MODE, BOOL, `timeout`, the token can be sent, the certificates, the URL, SCHEME, LOGIN, PLAIN, the proxy settings (only for another computer).

## 3. Rows

### 3.1 Where a request goes

| Row | Host | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-01 | this machine | `HTTP_PROXY`, `HTTPS_PROXY` or `ALL_PROXY` names a proxy, in upper or lower case; `http` and `https`; each auth mode | the server gets the request and the token; the proxy gets no connection | AC-01 |
| TR-02 | this machine | the system names a proxy, before the start or while the TUI runs | the same; the system is not asked | AC-01 |
| TR-03 | this machine | a proxy setting that cannot be used (a port that is no number, `socks4://`, SOCKS without `socksio`, `fe80::/10` in `NO_PROXY`) | the client is made and works | AC-01 |
| TR-04 | another computer | any of TR-01 to TR-03 | as 0.7.2: the proxy is used; a setting that cannot be used gives its line | AC-01 |
| TR-05 | `localhost` | `127.0.0.1` accepts, with or without a listener on `[::1]`, also one that comes later | only `127.0.0.1` is connected to | AC-02 |
| TR-06 | `localhost` | `127.0.0.1` has not accepted a TCP connection of this client yet, and does not now; `[::1]` accepts | `[::1]` gets the request; the next request tries `127.0.0.1` first again | AC-02 |
| TR-15 | `localhost` | `127.0.0.1` accepted one before, and does not now | the request fails with `ConnectError: …`; `[::1]` is not connected to. When `127.0.0.1` accepts again, requests succeed again | AC-02 |
| TR-16 | `localhost` | while one request is connecting to `[::1]`, TLS included, another of the same client reaches `127.0.0.1` | the first sends no request to `[::1]` and fails with `ConnectError: …` | AC-02 |
| TR-17 | `localhost` | two clients | what one has reached does not matter to the other | AC-02 |
| TR-07 | `localhost` | neither accepts | one failed result, `ConnectError: …`, as 0.7.2 | AC-02 |
| TR-08 | `localhost` | `127.0.0.1` accepts and then fails: bad TLS, no HTTP, closed, silent | that is the result; `[::1]` is not asked | AC-02 |
| TR-09 | `localhost` | the deadline | covers both attempts; when it passes while connecting: `ConnectTimeout: …` | AC-02 |
| TR-10 | `localhost` | `https`, a certificate for `localhost` only | accepted on either address; one for another name is refused | AC-02 |
| TR-11 | `localhost` | header `Host` | `localhost:<port>`, without the port where 0.7.2 leaves it out | AC-02 |
| TR-12 | `localhost` | the resolver has another address for it, or fails | it is not asked | AC-02 |
| TR-13 | `localhost` | a path in the URL (`http://localhost:8765/base`) | is kept, as 0.7.2 | AC-02 |
| TR-18 | hosts written oddly: `LOCALHOST`; `127.0.0.1\@evil.test`, `localhost#@evil.test`, `u@localhost`, `[::ffff:127.0.0.1]`, `0x7f.0.0.1` | the check and the connection | read one parsed URL: `localhost`; `evil.test`; `localhost`; `localhost`; `::ffff:127.0.0.1`, all by the rules for that host; `0x7f.0.0.1` is another computer | AC-02 |
| TR-14 | an IP literal of this machine | `[::1]`, `127.8.9.10` | only that address | AC-02 |

### 3.2 A token over `http://`

| Row | Scheme and host | Token | Flag | Expected | AC |
|---|---|---|---|---|---|
| TR-20 | `http`, another computer: a name, an IPv4 or IPv6 address, this computer's own network address, a name that leads to `127.0.0.1`, `localhost.`, `0.0.0.0`, `127.1` | yes, each mode | no | PLAIN; nothing looked up, no connection | AC-03 |
| TR-21 | the same | yes | yes | as 0.7.2, a proxy included | AC-04 |
| TR-22 | the same | no (mode `none`; empty or unset variable) | either | as 0.7.2 | AC-04 |
| TR-23 | `http`, this machine | yes | either | sent, by 3.1 | AC-04 |
| TR-24 | `https`, any host | yes | either | sent, by 3.1 | AC-04 |
| TR-25 | `http://stu:12345`, `http://stu:12345/ab@host` (a login that went wrong) | yes | no | PLAIN: the host is `stu` | AC-03 |
| TR-26 | a scheme other than `http` and `https`, in any case of letters, or none: `ws`, `wss`, `ftp`, `192.168.1.20:8765` | yes | either | SCHEME; no connection | AC-03 |
| TR-27 | the same | no | either | as 0.7.2 | AC-04 |
| TR-28 | `http://` or `https://` without a host | yes | either | nothing is sent; `down (server unreachable)`, as 0.7.2 | AC-04 |

### 3.3 The token of a client

| Row | Field | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-30 | the variable | changed, emptied or removed after the client was made | the client goes on sending the token it was made with | AC-05 |
| TR-31 | the variable | set only after the client was made | the client sends none | AC-05 |
| TR-32 | two clients | the variable differs when each is made, requests alternate | each server gets its own token only | AC-05 |
| TR-33 | the variable | cannot be sent, when the client is made | `ValueError` with the line of 0.7.2 | AC-05 |
| TR-34 | the variable | becomes one that cannot be sent, later | no effect; 0.7.2 raised at the request | AC-05 |
| TR-35 | proxy settings, another computer | changed later | read at every request, as 0.7.2 | AC-05 |
| TR-36 | the client | `repr` of it, of `vars()` of it and of every value there; `str`; `copy` and `pickle` are not promised to work | no token | AC-06 |
| TR-37 | a report | a crash while the client is made, connects, sends, reads, parses or closes, for every place that `tests/tui/test_no_secret.py` and `test_crash.py` break today; each mode; built in and with an `IntrospectionClient` as `client=`; tokens of 1 and of 32 characters, the latter with `+ / = ' " \ . ~` in it | no token, no login of the URL or of a proxy, and no variables at all | AC-06 |
| TR-38 | a report | Textual without the private method, or one that does not call it; an exception with `__rich__` | LEFT-OUT for the first two; a report as for any other exception for the last. In no case Textual's own report | AC-06 |
| TR-39 | text that a subclass prints itself with `panic(…)` or `exit(message=…)` | any | printed as 0.7.2 | AC-06 |

### 3.4 Masking

| Row | Field | Boundary | Expected | AC |
|---|---|---|---|---|
| TR-40 | every value from a server that a pane draws: Sessions, Tools (names of arguments too), Queue, Permissions, Dataflow, Inspector (header and steps), Health | is the token, holds it, or holds it several times | `***` in its place | AC-07 |
| TR-41 | the same | the token stands where the value is cut (8 characters of a run id, 24, 80, 500), or beside a character that is escaped | masked first, then cut and escaped: no 8 characters in a row of the token are drawn | AC-07 |
| TR-42 | the same | the value is a number whose digits are the token | masked | AC-07 |
| TR-43 | a refusal's `detail`, and the message of a library, in `FetchResult.error` | as TR-40 and TR-41 (120 and 500 characters) | masked, for Python callers too | AC-07 |
| TR-44 | the token | 8 characters; 7 characters | masked; drawn as 0.7.2 | AC-07 |
| TR-45 | the token | split, shortened, in other case or encoded by the server | not promised; the page says so | AC-10 |
| TR-46 | a report: the message and the notes of an exception, of those it is chained to, and of the members of a group | the token of 8 characters or more stands in it; as it is, as `repr` writes it, percent-encoded | masked: no 8 characters in a row of it | AC-08 |
| TR-51 | the same | a token of 7 characters or fewer that a server sent | can stand there, and the page says so | AC-10 |
| TR-52 | what the TUI writes to Textual's log about an error | any | the type of the error, no message | AC-08 |
| TR-47 | a report | lines of source, file names, the TUI's own words | unchanged, also when the token is such a word | AC-08 |
| TR-48 | the run id in a request | the id is or holds the token | the real id is asked for; selection, highlight and the mark `active` go by the real values | AC-09 |
| TR-49 | `FetchResult.data` | holds the token | as the server sent it | AC-09 |
| TR-50 | the public helpers and panes of `cantus.tui.widgets` without the app; an app with a client that is not an `IntrospectionClient` | the token in a value | drawn as 0.7.2: no token is known | AC-09 |

### 3.5 Options and variables of `cantus tui`

| Row | Option or variable | Missing | Malformed or at a limit | AC |
|---|---|---|---|---|
| TR-60 | `--allow-token-over-http`; `allow_token_over_http` | off | with a value (`=yes`): usage and status 2. In Python anything but a `bool` (`"False"`, `1`, `None`): BOOL, with or without a token | AC-04 |
| TR-61 | `--auth-mode`; `auth_mode` in Python | `none` | on the command as 0.7.2 (usage, status 2). In Python anything that does not equal one of the three, such as `"Bearer"`, `""` or `None`: MODE. `AuthMode` of `cantus.serve` is equal to its string and accepted | AC-11 |
| TR-62 | `--url` with a login | as 0.7.2 | beside a bearer token, on any host and with either flag: LOGIN. Beside an API key both are sent, and without a token the login, as 0.7.2; TR-20 holds for the API key. `http://@host` has no login | AC-12 |
| TR-63 | `--url`, `--poll-interval`, `SSL_CERT_FILE`, `SSL_CERT_DIR` | as 0.7.2 | as 0.7.2 | AC-13 |
| TR-64 | `CANTUS_SERVE_BEARER_TOKEN`, `CANTUS_SERVE_API_KEY` | no token | TR-33; the one of the other mode is not read | AC-05 |
| TR-65 | two faults at once | | the first of section 2.2 | AC-13 |

### 3.6 Texts for people, and the real program

| Row | Subject | Expected | AC |
|---|---|---|---|
| TR-70 | `docs/site/tui.md` and its mirror | the flag with the command of section 4; the texts PLAIN, LOGIN and SCHEME; what is masked and what is not; K4; no sentence that is true for 0.7.2 only without saying so; no advice to set `NO_PROXY` for a server on this machine | AC-10 |
| TR-71 | the desktop quickstart, the serve page and their mirrors | their sentences about a proxy, `localhost` and the TUI agree with 3.1 | AC-10 |
| TR-72 | CHANGELOG and the guide from 0.7.2 to 0.7.3 | the items of section 4 | AC-14 |
| TR-73 | `OPEN-QUESTIONS.md` | OQ-027 resolved; the risks of `requirement.md` with their terms; the rows of OQ-026 (K5) and OQ-028 (J6, J7) say what this epic changed | AC-14 |
| TR-74 | the installed command on macOS and Linux | every case of the harness | AC-15 |
| TR-75 | Windows | TR-01, TR-05 to TR-07 with the client class; the time of TR-06 is recorded | AC-16 |

## 4. What changes for whoever upgrades

| # | Change | Kind |
|---|---|---|
| 1 | A token over `http://` to another computer is refused. A teacher who watches a class server in the local network now writes `cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http` | breaking |
| 2 | In Python the same with `allow_token_over_http=True` | breaking, and new |
| 3 | A client keeps the token it was made with; for a new token make a new client | breaking for code that changes the variable |
| 4 | A login in the URL beside a bearer token is refused | breaking |
| 5 | An unknown `auth_mode` raises `ValueError` | breaking for code with such a mistake |
| 6 | A server on this machine is asked directly, never through a proxy | changed |
| 7 | `localhost` is `127.0.0.1`, then `[::1]`; a server on `[::1]` beside another program on `127.0.0.1` needs `http://[::1]:…` | changed |
| 8 | A token of 8 characters or more is drawn as `***`, also in `FetchResult.error` | changed |
| 9 | The report of a crash prints no variables any more | changed |
| 10 | With a token, an address without `http://` or `https://` is refused at the start | breaking |
