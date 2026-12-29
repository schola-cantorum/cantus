# T-0076 test plan (settled)

Ticket: `.proj.tickets/0002-serve-hardening/T-0076-serve-messages-without-secrets.md`. Written against `7246102`, before any test and any product code. Model: T-0054.

**Who decides.** The user decided on 2026-12-29 that the ticket goes without a spec and without stage 3, reviews kept: question 「要核准合入 PR 134（`ae76df9`），並且九題都照建議嗎？」, row 6 of the table above it 「修 proxy 密碼外洩（T-0076）不寫 spec，審查照做」, answer 「核准合入，九題都照建議」.
The committee's mandate: question 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」, answer 「啟動，由委員會審定」 (2026-12-29, relayed by the coordinating session, quoted from T-0084's plan). The user has not read this plan.
Draft 1 was challenged; objections and answers: `challenger.md`.

**Settled on 2026-12-29 by two Claude models with a fresh context (Sonnet, Opus),** approved with changes that are worked in, relayed by the coordinating session. The user agreed that they settle it in place of the five, because it held details that were not published yet.

**The user's decisions,** 2026-12-29, relayed by the coordinating session. Question: 「要照建議接受一和二，並核准在上述條件下合入 PR 138、139 和 136 嗎？」. Part two, T-0076, listed: 1. 「proxy 設定錯誤時照舊不啟動，改印一行說明」; 2. 「這種失敗的結束代碼從 3 改成 1，和其他拒絕啟動的情況一致」; 3. 「Discord 的錯誤訊息只留類型和代碼，不印原文；代價是比較難查原因」; 4. 「LINE 和 Discord 的 token 含有不能傳送的字元時，`send()` 改丟 `ValueError`；啟動失敗改丟 `RuntimeError`」; and 「計畫含有還沒公開的細節，所以由 Sonnet 和 Opus 審定，不給外部模型看」. Answer: 「都照建議並核准合入」. So C1, C2 and C4 below stand as recommended; C3 is INFO.

## What was run

On `7246102`. A real `cantus serve`, secrets made at random for each run, a sandbox that lets only loopback connections out.
**One mistake:** the first run of `tokens.py` had neither the sandbox nor another address for Telegram, so it sent two requests with a made-up token to the real `api.telegram.org`. Corrected; the output here is from the corrected script. Python 3.13 with `websockets` 17.4, httpx 0.29.0, FastAPI 0.170.1; Python 3.10 with 13.0, 0.27.0, 0.115.0. Scripts and outputs: `probes/`.

| # | Case | What is printed today | Where |
|---|---|---|---|
| F1 | proxy address without `@host`, or a raw `/` in the password | start fails, status 3, 36 to 46 lines, the password twice | both |
| F2 | `socks4://` | the same, the user name once (httpx masks the password) | both |
| F3 | proxy port `abc`; `socks5://` without `socksio`; `NO_PROXY=fe80::/10`; missing `SSL_CERT_FILE` (httpx 0.29 only) | start fails, status 3, 23 to 47 lines, no secret | both |
| F4 | Discord, address without `http://`, with a query, with a user name only, or bad `WSS_PROXY` | user name and password in the WARNING, again at every retry | `websockets` 17.4. 13.0 uses no proxy by itself |
| F5 | Discord, proxy closed, answers 407, port 99999; `python-socks` missing | WARNING, no secret. With an answer that is no TLS, about 19 more lines, not looked into yet (row 6) | 17.4 |
| F6 | `send()` of LINE and Discord, a line break or space at the end of the token | `LocalProtocolError: Illegal header value b'Bot <token>\n'`; raised in a handler, the server prints it | both |
| F7 | the same with a character that is not ASCII | `UnicodeEncodeError`; its text has no token, its `object` has | both |
| F8 | httpx's log at INFO, which a student's `logging.basicConfig(level="INFO")` turns on | the bot token of Telegram and the interaction token of Discord, in the address, at every call | both |
| F9 | log at DEBUG | the start of Discord's bot token in the login frame that `websockets` logs | both |
| F10 | Google Chat `send()`, an address that httpx accepts and `requests` does not, such as `https://u:a\|\\b@127.0.0.1:9` | `TransportError: Failed to parse: 'u:a\|' …`, part of the password. By calling `requests` with 6000 made-up addresses, not through `send()` (`before-accepted-by-httpx.txt`) | 3.13 |
| **F11** | **Google Chat: the first set of `grpc_proxy`, `https_proxy`, `http_proxy` is an address gRPC cannot use** | gRPC writes `cannot parse value of 'http_proxy' env var … '110123:<password>@127.0.0.1:9'` to stderr when there is no `http://` and what stands before the first colon is no scheme: a digit first (a student number), `_`, `@`, a space in front, `//`. `student:<password>@host` gets a line too, today without the address (`Error: OK`). `http://user:<password>` and a raw `/`, `?` or `#` in the password put user name and a part of it into the error of the call. With `http://`, the characters `\| \ [ ] " %zz % @ : < ^ { \`` , a space and `é` print nothing. 27 values, `probes/grpc_values.py`, the same with pubsub 2.20.0 and 2.44.1 (gRPC 1.86.1) | 3.10, 3.13 |
| F12 | log at DEBUG with a SOCKS proxy | httpcore logs `auth=(b'student', b'<password>')` | 3.13 |

Read, nothing found: `cli.py`, `config.py` (a refused setting is quoted, but the fields for secrets take every text, so they are never quoted), `_guard.py`'s refusal records, `security.py`, `_signing.py`, `introspection.py`, `dashboard.py`. `_ResumableError` and close reasons hold text of the gateway, not a secret of ours.
cantus itself prints nothing about Google Chat's `connect()`; gRPC does (F11). Its client library signs its own token instead of asking for one over HTTP (`with_always_use_jwt_access(True)`, seen), so F10 is `send()` only.

## Design

1. **One function builds the HTTP client** (`cantus/serve/app.py`), used by the lifespan. When httpx raises, it raises a `RuntimeError` with a fixed text, after the `except` block, so nothing is chained:
   - `OSError` (also `ssl.SSLError`): `the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR`
   - `httpx.InvalidURL`, `ValueError`, `ImportError`: `the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system`
   - any other `Exception`: `the HTTP client cannot be built (<type>)`
   No base URL is given, so here the type does tell the setting. The two texts are the ones the user approved for `cantus tui` on 2026-12-25; a test holds them equal, because `serve` must not import the TUI.
2. **`cantus serve` calls it once, after the settings are read and before the application is built,** so that no warning comes before the line. It prints `cantus serve: error: <text>`, status 1. Cost: 5 ms at each start, 20 ms with three proxies (measured). An application that a student runs with uvicorn directly gets the fixed text at the end of uvicorn's traceback, status 3 as today.
3. **Discord's WARNING** keeps its beginning `Discord Gateway unexpected error: ` and then names the type and only numbers: `errno`, the HTTP status, the close codes (`received 1009`, `sent 1011`, `no close frame`). From asyncio's `Multiple exceptions: …` only the numbers are taken, `OSError (errno 61, 61)`; a certificate error keeps OpenSSL's `verify_message`. When the *connection* could not be started because of `InvalidProxy`, `ValueError` or `ImportError` that is no `OSError`: `Discord Gateway: the proxy settings cannot be used; check WSS_PROXY, SOCKS_PROXY and HTTPS_PROXY, also in lower case, and the proxy settings of the system. The bot tries again.` These are the names `websockets` reads; it does not read `ALL_PROXY`. The phase decides, not the type alone: a `ValueError` after the connection stands is a bad frame. It is noted anew for each connection, and `InvalidProxy` is looked up by name, because `websockets` before 15 has none.
4. **`send()` of LINE and Discord looks at its token first** and raises `ValueError("<setting> holds a character that cannot be sent in an HTTP header")`; rule as in T-0054: printable ASCII, no space at the end (at the start is fine, a word stands before it). Not at construction: a bot that only receives works today with such a token. Telegram's constructor already refuses these.
5. **httpx's INFO line** for a call of Telegram or a Discord interaction shows `***` in place of the token: a filter on the logger `httpx` that changes only `https://api.telegram.org/bot…` and `https://discord.com/api/v10/interactions/…`, host and path both. T-0078 lists the Telegram half as a low point; this ticket's text says "their own tokens included".
6. **The line is at INFO.** Nothing is promised for DEBUG (F9, F12): there the libraries log what they send, and each new version can log more. The serve page says so. T-0054 stopped at the default level; INFO is taken in here because `logging.basicConfig(level="INFO")` is common.
7. **Google Chat:** a `TransportError` while a token is fetched becomes a new one that names the type only; a `ValueError` as well, because `requests` ends in one for some logins (stage 7, C2). `RefreshError` stays: it is Google's answer and tells a teacher what is wrong with the account.
8. **gRPC (F11):** cantus looks at the first of `grpc_proxy`, `https_proxy`, `http_proxy` that is set, as gRPC does. When it is not `http://` (any case) with a host and, if there is one, a port that is a number up to 65535, and without a `?` or `#` (stage 7, C1: gRPC refuses some of these and prints the address, for example for a password `2024#…`), the subscriber gets a channel of its own with the option `grpc.enable_http_proxy` at 0, and cantus warns: `Google Chat: the proxy settings cannot be used, so the connection is made without a proxy; check grpc_proxy, https_proxy and http_proxy: the address begins with http://`. gRPC makes the connection without a proxy today as well when it cannot read the address. **Where only the host or the port is wrong, or a `/` in the password is not written as `%2F`, it tries and fails today, and is made without a proxy now:** a change that the user is told of at the merge. Run with pubsub 2.20.0 and 2.44.1: the address is gone, the environment is not touched (`probes/subscriber_option.py`). In every other case the subscriber is built as today. **As built:** a subclass of the library's transport adds the option to those the library gives, so none is repeated; a test compares both. The warning comes once for each channel object, not at every retry. With `PUBSUB_EMULATOR_HOST` the subscriber is left to the library.

**Where the promise ends.** (Completed after stages 6 and 7.) With `PUBSUB_EMULATOR_HOST` the library makes the channel, so gRPC can print the address there. `GRPC_ADDRESS_HTTP_PROXY`, which takes an `ip:port`, is printed when it holds something else, with the option too. `http://student:12345`, a password of digits without a host, reads as a host and a port. An error of httpx from Telegram's or an interaction's `send()` has the address with the token in `.request`; its text does not. A path in place of the service account's file is quoted by Python, also when it is the account's JSON. A module of the student's that builds an HTTP client of its own fails before the command looks. `last_error` of a channel and `app.state.http_client` keep what they hold: cantus does not print them, a student who does can show the password (T-0054 has the same limit). What a proxy or platform sends back is not covered (OQ-027 has that question for the TUI only). An exception of a student's own tool or channel is theirs. The Google Chat page sends readers to `last_error`; row 16 adds the warning there. A `SSLKEYLOGFILE` that cannot be written gets the certificate line, as in T-0054.

## Choices with a recommendation

| # | Question | Recommendation | Other options |
|---|---|---|---|
| C1 | A proxy setting cannot be used and no channel needs the client: start anyway? | **No, stop with the line**, as today. `app.state.http_client` exists for every application, and a failure at the first message of a bot is found later | build it only with a channel: a student behind a SOCKS proxy could start without `socksio`; but `http_client` would be missing for own code |
| C2 | Status 1 instead of uvicorn's 3 when the CLI refuses | **1**, as every other refusal of `cantus serve`; CHANGELOG entry | keep 3 |
| C3 | How far the promise goes for a student who turns the logs up | **INFO** (design 6), and Telegram's part of T-0078 is done here | default level only: two designs less, Telegram stays in T-0078; DEBUG: three libraries to follow at each update |
| C4 | Less detail in Discord's WARNING: `gaierror (errno 8)` in place of `[Errno 8] nodename nor servname provided, or not known`; `OSError (errno 61, 61)` in place of the addresses that refused | **accept**, as the user did for the TUI ("cause harder to find") | keep the text for a list of safe types |

## Rows

"Secret": user name and password of the proxy, the token; random per run; also percent-encoded and in base64. Output is stdout and stderr together.

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | `cantus serve` in its own process | A setting that cannot be used gives one line, no secret, status 1 | A1 | F1, F2, `socks5://` with `socksio` blocked, `NO_PROXY=fe80::/10`: the whole output is the proxy line. Upper and lower case names. Missing certificate file: the certificate line where httpx refuses it, else it starts. Control: today's code prints the secret for F1 and F2 |
| 2 | R | the application under uvicorn, without the CLI | The same failures: fixed text, no secret, nothing of httpx in the traceback | A1 | F1, F2; `__cause__` and `__context__` are None |
| 3 | R | client function | Something unforeseen names its type only | A1 | `MemoryError` with a secret in its arguments; `KeyboardInterrupt` passes unchanged (G, mutation: `except BaseException`) |
| 4 | G | both texts | The same as in the TUI | A1 | mutation: one word changed |
| 5 | R | `GatewayClient` and the log | A proxy that cannot be used: the fixed line at every retry, no secret | A2 | an `InvalidProxy`-like exception, `ValueError`, `ImportError` raised by a stand-in for `connect`, so it runs with every `websockets`; F4's addresses with the real library where it is 15 or later (skipped below, with the reason); a proxy that breaks after a first good connection |
| 6 | R | the same | Any other error: type and numbers, never its text | A2 | secret in the text of an `OSError` with and without `errno`, of an exception with a response, of a `RuntimeError`; `gaierror`; two addresses; a certificate error; close codes received, sent, none; the whole output of the answer that is no TLS |
| 7 | G | the same | A `ValueError` or `ImportError` after the connection stands is not called a proxy error | A2 | a frame that is no JSON. Mutation: the phase ignored |
| 8 | G | the same | Retry, stop codes, too large events, order of waits stay | A4 | existing tests of T-0066 and T-0067, unchanged |
| 9 | R | `send()` | A token that cannot be sent: `ValueError` that names the setting, nothing sent, no token in the traceback or in `vars` of the chain | A3 | LINE, Discord; end: line break, space, tab; inside: `天`, line break, DEL |
| 10 | G | `send()` | Tokens that can be sent arrive unchanged; an interaction needs no bot token | A4 | leading space, all of U+0021 to U+007E. Mutations: one character refused; the check also on the interaction path |
| 11 | R | httpx's log at INFO | Telegram's and an interaction's token are `***`; method, host and status stay | A3 | the two hosts led to a loopback server by a transport of the test; a like path on another host and another path on the same host stay (G, mutations: every address, only the path looked at); two applications do not mask twice |
| 12 | R | Google Chat `connect()` in its own process | F11: neither user name nor password, the fixed warning once, `os.environ` unchanged | A2 | each of the three names, their order; `110123:…`, `us_er:…`, `student:…`, a space in front, `//…`, `http://user:…` without host, a port that is no number |
| 12b | G | the same | An address that gRPC can use is left alone | A4 | `http://` in any case, with the characters of F11 in the password, without a port, IPv6; no variable set; `no_proxy`. Mutations: the option always set; the second variable looked at first |
| 12c | G | the channel of design 8 | It has the library's options and signs its own token | A4 | compared with what the installed library passes. Mutation: one option left out |
| 13 | R | Google Chat `send()` | F10: `TransportError`, no part of the password, nothing chained; the credentials are dropped as today | A3 | `RefreshError` passes with its text (G, mutation: both replaced) |
| 14 | G | real loopback proxy with a login | A right address works as before: the login arrives for httpx, and for `websockets` 15 or later | A4 | mutations: `trust_env=False`; `proxy=None` for `websockets` |
| 15 | R | serve page, Discord page, both languages | The lines are quoted as printed; the warning about 0.7.2 is limited to that version | A5 | taken from row 1 and 5's output |
| 16 | P | pages, CHANGELOG `[Unreleased]`, docstrings | Common causes for each line (`socksio`, `python-socks`, `@`, percent-encoding, `NO_PROXY` also for the bot); status 1; nothing promised at DEBUG; `last_error` can hold the password; who printed a password before should change it | A5 | the known issue of 0.7.2 stays in that version's section and is not carried on |
| 17 | stage 8 | installed `cantus serve` from a wheel | `probes/serve_output.py` again, before and after; `gchat_connect.py`, a bot with INFO | A1 to A4 | Python 3.10 with the lowest versions, the newest supported Python with the newest `websockets`; 0.7.2 as the control |

Criteria (go into the ticket): **A1** a failed start prints one line and no secret. **A2** no secret in the log of a channel. **A3** no token of a channel in what cantus raises or logs. **A4** what works today works the same. **A5** pages and CHANGELOG say what is true.

Order: 1 to 4; 5 to 8; 9, 10; 11; 12; 13; 14; 15, 16. Each R row is seen red before its code. Rows 11, 12 and 13 can each be struck without a change elsewhere.

**Contract items for the CHANGELOG,** and for the migration guide of 0.7.3, which the release ticket writes from this list as for 0.7.2: status 1 instead of 3 for these failures of `cantus serve`; the lifespan raises `RuntimeError` where httpx's own types came through; `send()` raises `ValueError` where it was `httpx.LocalProtocolError` or `UnicodeEncodeError` (a kind of `ValueError`); Discord's WARNING has other words; the `TransportError` of Google Chat has another text and no cause; a proxy for Google Chat with a wrong host or port is passed over; the logger `httpx` gets a filter. **Text for the guide:** code that catches `httpx.HTTPError` around `send()` no longer catches a token that cannot be sent; catch `ValueError` as well.

**Not verified, and known:** Windows; a real Discord, LINE, Telegram, Google; system proxies of macOS and Windows (same code path, read). The lock file has `websockets` 14.2, because of the `providers` extra that CI installs too; if CI resolves the same, row 5's real-library cases and half of row 14 are skipped there and run locally. The first CI run tells. That a Discord bot with a line break in its token works today is not run.

**For the coordinating session:** T-0078's Telegram row should point here once this lands; that is a change of another ticket.
