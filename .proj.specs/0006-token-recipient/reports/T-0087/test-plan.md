# T-0087 test plan (settled by the committee)

Ticket: `.proj.tickets/0006-token-recipient/T-0087-no-token-over-http.md`. Base: `main` with T-0086 (#152) in it; no code before that. The objections of the challenger to draft 1 and the answers: `challenger.md`. Rules: `../../ticket-rules.md`; readings are its section 2.

**Who settles it:** the committee. Question: 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 3 below it 「之後才開的票，測試計畫也由委員會審定，到 epic 0003 開始為止」; answer 「核准合入，九題都照建議」 (2026-12-29, relayed by the coordinating session; T-0079). What the brief to the author held: the order of the tickets, "first the test plan with a challenger's reading", and small points on T-0086 for this branch, one of them a test (row 21); no design and no other row. **The user has not read it.**

**Settled 2026-12-29 at `f3660fa`:** approved with changes 4 (Astra, Sol, Sonnet, Opus), approved 1 (Neon); `http:/host` as planned, on the page only, 5:0; record: `.proj.specs/_reports/committee-2026-12-29-t-0087/`. The seven changes, and Neon's `http://:@host`, are in the text below:

1. Row 4: a whole `https` request through a proxy, trusted by `SSL_CERT_DIR` alone.
2. Row 7: the command with `http:/127.0.0.1:8765`.
3. Row 15: a redirect from `https` to `http://` of another computer.
4. Row 17: no `SSL_CERT_FILE`, and an `SSL_CERT_DIR` that does not exist.
5. Texts: a proxy whose certificate is trusted can still read the token over `https://`.
6. Texts, reading 5: what to do, `--host 0.0.0.0`.
7. Row 16 and the texts: the mistake with one slash stands in the row on `down (server unreachable)`.

## What changes

1. **Two checks of arguments,** before all others: `auth_mode` equals one of the three, else MODE; `allow_token_over_http` is a `bool`, else BOOL, with or without a token. Both `ValueError`.
2. **Three checks of the URL,** when there is a token, between the check that the URL can be used and the proxy settings: SCHEME, then LOGIN (`bearer` only), then PLAIN (not with the flag). They are steps of the list that exists, so an exception leaves in the way of the others, without values.
   What they go by is noted once, where the URL is tried: from the URL of a request that was built and not sent. A request later builds its URL from the same text with the same parser, so both read the host alike (TR-18). Nothing is looked up.
3. **One name for the permission:** `--allow-token-over-http`, a switch; `allow_token_over_http=False` as a keyword of `IntrospectionClient`, `CantusTUI` and `run_tui`. `CantusTUI` hands it to the client that it makes; beside `client=` it is not looked at, like `url` and `auth_mode`.
4. **On stderr** every text that begins with `url` gets the `--` in front, not the one that exists only.
5. The texts are those of the matrix, section 2.2, with readings 5 (PLAIN) and 21 (LOGIN).

**Interface.** The new argument, option and errors are the ones of the spec, which the user approved with #136: items 1, 2, 4, 5, 10 and 11 of section 4 of the matrix. Nothing public beyond them, no dependency.

## Measured before this plan

`probes/`: `prototype.diff` (throwaway, on `9b94175`), `urls.*`, `harness.txt`, `failing.txt`.

- 42 addresses, each with both modes, with the flag and without a token: every one gets the text that TR-20 to TR-28 and TR-62 name, or a client. The same on Python 3.10 with httpx 0.27.0. `httpx` writes the scheme in lower case; an address without a scheme has none, or `localhost` in `localhost:8765`. `127。0。0。1` with Chinese full stops is `127.0.0.1` for the check and for the connection.
- `AuthMode` of `cantus.serve` is accepted; `"Bearer"`, `""`, `None`, `b"bearer"`, a list and `1` are not.
- `http://@host` and `http://:@host` have no login: the bearer token arrives. Beside an API key the login is sent.
- `http:/host` and `http:host`, with one slash or none, have no host for `httpx`. So TR-28 holds: no line at the start, `down (server unreachable)`, nothing sent. The page names this mistake; a line at the start would go beyond the spec ("What stays open").
- argparse: `--allow-token-over-http=yes` and `--a bearer` end with usage and status 2, `--allow` is taken for the flag.
- All `j3-*`, `j6-*`, `t77-*` and `control` pass with the prototype: Linux without a network, macOS with Python 3.13, and with 3.10 and the lowest packages; on macOS those that need no other computer.

## Rows

New file: `tests/tui/test_no_token_over_http.py` (N). It imports the replaced connect call and the listeners from `test_which_server.py`; that file and the workflow that names it stay as they are. N runs once by hand with Python 3.10 and the lowest packages. A test where nothing may be sent has a listener for everyone who must not get anything, sees every connect call, and has a resolver that notes who asks.

| # | Kind | Test intent | Where | AC, TR, finding | Boundary conditions, mutation |
|---|---|---|---|---|---|
| 1 | R | A token and `http://` to another computer: PLAIN when the client is made; no lookup, no connection, no proxy setting asked for | N | AC-03, TR-20, 25, 18; O16 | the hosts of TR-20 and TR-25, `HTTP://`, `[::1%lo0]`, `0x7f.0.0.1`, `x.localhost`, a space after `127.0.0.1`; `127.0.0.1\@evil.test` with `api-key`; both modes; `HTTP_PROXY` set to a listener, and a setting that cannot be used: PLAIN is told. Mutations: a host that begins with `127.` is this computer; the check comes after the proxy settings |
| 2 | R | With the flag it is sent, and only then | N | AC-04, TR-21 | a name that leads to a listener here (the lookup is replaced), an address, through a proxy; both modes; who gets the token. Red for the unknown argument, so its proof is the mutations: the flag allows an address and no name; it allows `bearer` only |
| 3 | G | No token, no refusal | N | AC-04, TR-22 | mode `none`; variable unset, empty; the variable of the other mode is set; with the flag and without. Mutation: the mode is looked at and not the token |
| 4 | G | This computer over `http://`, and `https://` anywhere, need no flag, and the flag changes nothing for them | N; all of `test_which_server.py` | AC-04, TR-23, 24; O5 | with the flag and without; `127.0.0.1`, `localhost`, `[::1]`, `127。0。0。1`; `HTTP_PROXY` leads to a listener that gets nothing; `https://server.invalid` through a proxy: a whole request, with the CA of the test trusted by `SSL_CERT_DIR` alone, with the flag and without; the end of the TLS gets the token, and the head of the `CONNECT` that the proxy sees has none. Mutations: only `127.0.0.1` counts as this computer; the flag brings the proxy back for this computer |
| 5 | R | A token and another scheme, or none: SCHEME, with the flag too | N | AC-03, TR-26; C-02 of `security-T-0086.md` | `ws`, `WSS`, `ftp`, `192.168.1.20:8765`, `localhost:8765`, `//host`, empty, a space in front, `http：//` with a full-width colon; **`ws://localhost` with a listener on `127.0.0.1` and on `[::1]`**; both modes; `HTTP_PROXY`, `HTTPS_PROXY` and `ALL_PROXY`, an HTTP and a SOCKS one, lead to listeners that get nothing. Mutation: `ws` and `wss` are let through |
| 6 | G | The same without a token: as 0.7.2 | exists: `test_no_secret.py`, `test_which_server.py`; N for `ws` | AC-04, TR-27 | a client is made, and the request ends as in 0.7.2. Mutation: SCHEME without a token |
| 7 | G | No host: no PLAIN, nothing sent | exists: `test_which_server.py`; N with the flag | AC-04, TR-28 | also `http:/host`; and the command, in a process, with a token and `http:/127.0.0.1:8765`, with the flag and without: `down (server unreachable)` is drawn, no lookup, no proxy setting read, no connection. Mutation: an empty host counts as another computer |
| 8 | R | A login beside a bearer token: LOGIN, on every host and with the flag; nothing is sent | N | AC-12, TR-62; O1 | `u:p@`, `u@`, `:p@`, `127.0.0.1\@evil.test`; this computer, another one, `https`. A variable that is empty: no LOGIN. Mutation: only a password counts |
| 9 | G | A login beside an API key is sent with it; without a token alone; `http://@host` and `http://:@host` have none | N, after row 8 | AC-12, TR-62 | the heads that a listener got. With `http://` to another computer and an API key: PLAIN. Mutation: LOGIN for `api-key` too |
| 10 | R | MODE and BOOL | N | AC-11, TR-61, AC-04, TR-60 | the values above; `"False"`, `1`, `0`, `None`; each with and without a token; the three members of `AuthMode` are accepted (this test needs the `serve` extra, in a file of its own beside row 19 of T-0086). Mutations: the truth of the value counts; the mode is compared without regard to case |
| 11 | R | With two faults the first in the order is told | N | AC-13, TR-65 | each neighbour in MODE, BOOL, `timeout`, token, certificates, URL, SCHEME, LOGIN, PLAIN, proxy; `poll_interval` before all in `CantusTUI`, after them in `run_tui`. Mutation: two neighbours changed, for each of the new ones |
| 12 | R | Each entry point ends as the table of section 2.2 says | `test_crash.py`, in a process | AC-17, TR-66 | PLAIN, SCHEME, LOGIN: the command and `run_tui`; MODE and BOOL: `run_tui`; all five: `CantusTUI` without `client=`, status 1 and a report with the text. One line, `--url` or none in front, nothing drawn, no value of the URL and no token. Mutation: a text is not known as a reason |
| 13 | R | `CantusTUI` and `run_tui` hand the permission on; beside `client=` nothing of it is looked at | N, headless; `test_cli_tui.py` for the command | AC-17, TR-67, 68 | the token arrives at a listener. `CantusTUI(client=…, url="ws://x", auth_mode="?", allow_token_over_http="?")` runs. Mutation: it is not handed on, in each of the three |
| 14 | R | The option | `test_cli_tui.py` | AC-04, TR-60, 69 | off by default; `=yes`: status 2; `--allow`; `--a`: status 2; the help has the text of section 2.1 and is readable at 80 columns. `CANTUS_SERVE_ALLOW_TOKEN_OVER_HTTP`, `CANTUS_TUI_ALLOW_TOKEN_OVER_HTTP` and `CANTUS_ALLOW_TOKEN_OVER_HTTP` do not switch it on. Mutation: the default is read from the second |
| 15 | G | One check is enough: nothing leads the token elsewhere later | exists: redirects (`test_client_answers.py`), an id of a run stays in the path (`test_client.py`); N: an `https` server that gets the token answers 302 to `http://` of another host: the result is the 302, and that host has no connection | spec, "one check is enough" | Mutations: redirects are followed; the id is put into the URL as it is |
| 16 | R | The pages quote PLAIN, LOGIN and SCHEME in the table of lines, have the command with the flag, and say the points that the readings ask for | `tests/docs/test_tui_page.py` | AC-10, TR-70; R2-1, **R2-7 (reading 5)**, O13 | compared with the program (`REASONS`), both languages; the command goes through the parser; "from version 0.7.3 on". Reading 5: a server that listens on the network address only, where `127.0.0.1` can be another program. In the row on `down (server unreachable)`: the address with one slash, and the right one |
| 17 | G | The options and variables of 0.7.2 are as they were | exists: `test_cli_tui.py`, `test_no_secret.py` | AC-13, TR-63; reading 17, C2-7, V2-18 | but for a `--url` that another row names. `SSL_CERT_FILE` unset and `SSL_CERT_DIR` a folder that does not exist: a client can be made. Mutations: `--poll-interval` has no lower bound; `SSL_CERT_FILE` is not read |
| 18 | P | the texts below | - | AC-10 | - |
| 19 | R | `reports/probe/probe.py` has the LOGIN of reading 21 | the harness | reading 21 | `t77-login-beside-bearer` passes on the ticket build and fails on `2580608`, as in `baseline.txt` |
| 20 | G | Nothing new shows a secret | `test_no_secret.py`, after row 8 | AC-06 | the new steps are among those that fail while a client is made; `repr` and `vars` of a client. Mutation: a text repeats the URL |
| 21 | G | `x.localhost` is another computer | `test_this_machine.py` | TR-18; the coordinating session's check of #152 | Mutation: a host that ends in `.localhost` counts as this computer |

### Tests that change on purpose

Found by running all of `tests/tui` with the prototype that is in `probes/`: 76 cases of 14 tests (`probes/failing.txt`).

| Tests | Now |
|---|---|
| `test_client.py`, three with `http://…` of a mocked server | `http://127.0.0.1` |
| `test_no_secret.py::test_nothing_that_fails_during_a_request_shows_a_secret`: 14 "direct" with `bearer`, 28 "through a proxy" | "direct": no login in the URL for `bearer`; it stays for `api-key` and `none`. Through a proxy: with the flag, so TR-21 is used there too; the login of the proxy stays |
| `…_while_the_client_is_built…[proxy-bearer]` (2) | no login in the URL for `bearer` **in this step only.** The steps before it (`token`, `certificates`, `http`) come before the check for a login, so there a login and a bearer token are still together: their six cases keep it, and `built()` does too |
| `test_without_the_replacement_the_frames_show_the_secrets[request-bearer]`, a control | without the login it can ask for the token only. `[request-api-key]` goes on asking for all three |
| `test_no_result_shows_a_secret`, `test_a_port_that_no_proxy_can_have…` | no login beside `bearer`; the flag where the server is another computer |
| `test_crash.py`: 22 cases of a crash with a token and `http://`, and `…_failing_status[proxy port]` (2) | the program gets the flag; **the five with `bearer` also no login in the URL** (`connecting`, `sending`, `the body`, `the JSON`, `-`) |
| `test_app.py::test_the_app_leaves_the_deadline_of_its_client_at_the_default` | the new argument is among those that the app hands on; nothing about tokens |

What the tests of secrets lose: a bearer token beside a login of the URL **at a request**. That state cannot be reached any more; while a client is made it still can, and stays tested. A login beside a token stays in every case with `api-key`.

**Tests that go on passing and would show nothing** (a refusal in place of the failure that they mean):

- **`test_crash.py::test_the_report_does_not_depend_on_any_secret`** compares two reports and passes when both are the refusal: 8 of its 16 places. It gets the flag, and asserts from now on that the error that it means (`MemoryError at`, `OverflowError at`) stands in both.
- Each other test that makes a client with a token is looked at before the product changes, and `stage6.md` lists what became of it. A test that is not named here and breaks is a finding.

## Texts (row 18)

- `docs/site/tui.md` and its mirror: the option in the table; the three lines with their causes, for PLAIN also a login whose `@` and host are missing; the command for a teacher, `cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http`, what the flag means: whoever is on the way reads the token; and who may use it: a teacher who runs the network and the server, never to make the line go away. First look whether `https://` was meant.
  LOGIN: who cannot change the server takes the login out of the address. With an API key, a login and the flag, the key and the password both travel in clear. Causes of SCHEME: `localhost:8765`, a space in front, a full-width colon; of PLAIN: a space after `127.0.0.1`.
  The warnings "To a proxy", "To another address of the same name", "To a computer that has your user name as its name" and the row on `302`: from 0.7.3 on only with the flag, **where they speak of `http://` to another computer; a proxy whose certificate one was told to trust can still read the token over `https://`, and that warning stays as it is**; the advice for 0.7.2 or older stays. The row on `--url … not an address`: without `http://` the TUI starts only when there is no token. The sentence on "the last line of the table with 0.7.3": four lines now. The row on `down (server unreachable)` has the address with one slash, `http:/127.0.0.1:8765`, and the right one. A login without a token still goes over `http://`, a sentence. The own address in the network counts as another computer: `127.0.0.1` is the way, **unless the server listens on the network address only: then another program can be at `127.0.0.1` and would get the token.** What to do: start the server with `--host 0.0.0.0`; it then listens on `127.0.0.1` and on the addresses in the network, those of other networks of that computer included, so keep authentication on. Not `--host 127.0.0.1`, when other computers have to reach it (reading 5).
  Python: `allow_token_over_http=True`; an unknown `auth_mode` raises.
- Docstrings of the three entry points: who raises what, in which way it ends.
- The contract list in the ticket's Comments: items 1, 2, 4, 5, 10, 11; who raises what; the hosts that count as another computer; `--a`.

## Stage 8

The ticket build, three environments, control `2580608`: `control`, `real-server`, `j3-*`, `j6-*`, `t77-*`, and the cases of T-0085 and T-0086. What needs another computer runs in the container only. `cantus tui` on Windows is not run.

## Risks and what stays open

- **For the user to know, not waited for:** `http:/127.0.0.1:8765`, with one slash, starts the TUI and shows `down (server unreachable)`. The line SCHEME would say what is wrong, but TR-28 promises "as 0.7.2" for an address without a host. The page names the mistake.

- Accepted by the user with #136: with the flag, whoever is on the way sees the token.
- **A teacher who upgrades and watches a class server over `http://` is refused** until the flag is added. The line names it. T-0089 puts it first in the CHANGELOG and the guide.
- A login without a token goes over `http://` as before (`requirement.md`).
- A program that catches `ValueError` from `IntrospectionClient` sees new ones; one that passes an unknown `auth_mode` worked without a token until now.
- Weighed and not taken: to look at the scheme and the host once more when a request is sent. The spec holds one check for enough, because the URL of a client does not change; row 15 guards that.
