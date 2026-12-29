# Epic 0006 — who receives the token of `cantus tui`: converged requirement (stage 1)

> **2026-12-29:** frozen after review round 2. Where `ticket-rules.md`, section 2, differs from this file, `ticket-rules.md` holds. The user confirmed Q3 and Q4 on 2026-12-29 (its section 1).

**Status: checked by `harness-challenger` (verdict: conditional); Q1 to Q5 decided by a second committee; four answers of the user outstanding (below).** Stage 1 was not a grilling. The user set up a committee of five models on 2026-12-28;
its record is `.proj.specs/_reports/committee-2026-12-29-before-0003/` (Q3 of round 1, D5 to D9 of round 2; it reaches `main` with T-0079). K2 and K3 are the user's own choice (OQ-027, 2026-12-25).
The user sees and approves the changes of the public interface when the pull request with this spec is merged; nobody has approved them before.

## Goal

The token of `cantus tui` and of `IntrospectionClient` goes to the address that the user named, directly when that is this machine, and not in clear over a network unless the user allows it. When a server sends the complete token back, it is not on the screen or in a report.

This does not recognise a server: whoever takes over the address gets the token (K4, and what is left of K3, below).

"Token" means the value of `CANTUS_SERVE_BEARER_TOKEN` or `CANTUS_SERVE_API_KEY`, for the auth mode in use. "This machine" is defined in D3.

Origin: OQ-027; `../0002-serve-hardening/review/chain-analysis.md` (K2 to K5, K7); `../0005-tui-availability/review/chain-analysis.md` (J1 to J4, J6 to J8); T-0077.

## Evidence (2026-12-29, `2580608`, which has the code of 0.7.2)

`reports/probe/`: the installed command in a pseudo-terminal, on macOS and in a Linux container without a network, and a throwaway prototype on which every case passes.

| # | Today |
|---|---|
| E1 | A proxy of the environment gets the token for `http://127.0.0.1`, `127.8.9.10` and `localhost`; one of the system that is switched on while the TUI runs, too. A proxy setting that cannot be used stops the TUI also for a server on this machine |
| E2 | With `localhost`, whoever listens on `[::1]` gets the token, before the start or later, with `https` as well if its certificate is good; another user account of the computer can do it |
| E3 | A token goes to any address over `http://`. `http://stu:12345` (a login without `@host`) sends it to a machine named `stu` (`../0005-tui-availability/review/chain-analysis.md`, J6) |
| E4 | A server that repeats the token gets it drawn on all five tabs, in the reason of a `401` and in the report of a crash |
| E5 | Two clients in one process: the first server gets the second server's token once the variable has changed |
| E6 | `auth_mode="Bearer"` is taken and sends no token. A login in `--url` replaces the bearer token without a word; beside an API key both are sent |

## Decisions

| # | Decision | From |
|---|---|---|
| D1 | **K2.** A server on this machine is asked directly. No proxy setting is read for it, so a broken one does not matter either. Any other address uses the proxy of the environment and the system as before | user |
| D2 | **K3.** `localhost` means `127.0.0.1` and, only when the system refuses a connection to that, `[::1]`. After a connection, bad TLS, a deadline, a reset or an HTTP error `[::1]` is not tried. Once an attempt at `127.0.0.1` ended otherwise than refused, this client never sends to `[::1]` again, requests under way at the same time included (Q4). The name is not looked up. Both attempts share the one deadline of a request. `Host`, and with `https` the name that the certificate is checked for, stay `localhost` | user; Q4: committee, waiting for the user |
| D3 | "This machine" is judged by what the URL says, without a lookup: `localhost` in any case, and loopback IP literals (`127.0.0.0/8`, `::1`, and the first written as IPv6). It is the rule of `cantus serve` (`is_loopback_host`). Every other name or address is another computer, also a name that leads to `127.0.0.1`. The check reads the same parsed URL that the connection uses, with no second parser | Q3: committee, waiting for the user |
| D4 | **J3.** A token does not go over `http://` to another computer unless the user allows it: `cantus tui` says so in one line before it draws anything and ends with status 1; `run_tui` does the same (`SystemExit(1)`); `IntrospectionClient` raises `ValueError`; a `CantusTUI` that makes its own client ends with status 1 and a report that has the text, as for every setting that cannot be used in 0.7.2. The text first points to `127.0.0.1` for a server on this computer, then to `https://`, then names the way to allow it and what that costs. Nothing is looked up or connected before. Without a token (mode `none`, or an empty variable) nothing changes, nor with `https://` | committee: 4 : 1 to refuse; 3 : 1 for 0.7.3, one more vote for 0.8.0 if it is done at all |
| D5 | The flag and the Python argument are off by default, exist on `cantus tui`, `run_tui`, `CantusTUI` and `IntrospectionClient`, and have no environment variable: one that stays set would allow it where nobody thinks of it. Where nothing has to be allowed the flag does nothing. With it, a proxy is used as before. In Python only `True` allows it, and anything but a `bool` is an error, so that `"False"` does not allow it. With a token only `http://` and `https://` are accepted: `ws://` would send it in clear past the check | committee |
| D6 | **K5.** `IntrospectionClient` reads its token when it is made and keeps it, "no token" included. A new token needs a new client. Proxy settings are read at every request as before | committee, 4 : 1 |
| D7 | The token that a client keeps shows in no `repr` and not in that of the client's attributes. Whatever its length, no report of a crash has it **from the client**: an exception leaves the client without values, as in 0.7.2, and a report prints no variables | the committee's condition on its own D8 (K5) |
| D8 | **K7.** The TUI replaces the complete token of its client by `***` in all text from a server and in its reports, when it has at least 8 characters, before anything is cut or escaped. A run id is masked where it is drawn; requests use the real one | committee, 5 : 0; one member would go back to documentation only if every pane had to change, which the prototype does in one line each |
| D9 | A crash report prints the type, the places in the code and the message, no variables; messages, notes and the members of exception groups are masked by the rule of D8, so a shorter token that a **server** sent can stand in the message of the app's or a student's own exception. An exception that brings its own drawing (`__rich__`) is reported like any other. The protection leans on private parts of Textual 8: when Textual makes its report in another way, that report is not printed and a fixed line stands in its place. What the TUI itself writes to Textual's log names the type of an error only | committee, Q5 and points 5, 6 |
| D10 | `FetchResult.error` is masked, because the client cuts and escapes it. `FetchResult.data` is what the server sent. The helpers of `cantus.tui.widgets` know no token and mask nothing when they are called directly | follows from D8 |
| D11 | **T-0077.** An `auth_mode` other than the three is a `ValueError` | committee, 5 : 0 |
| D12 | **T-0077.** A login in `--url` beside a bearer token is an error | Q2 |
| D13 | **K4.** Documentation only: a program that takes the port of a server that has stopped gets the token. The page keeps the ways to avoid it | committee, 5 : 0 after discussion |
| D14 | It ships in 0.7.3, the last release for Python 3.10 and 3.11, with CHANGELOG and migration guide | committee |

## What the user is asked to accept, item by item

The merge of the specs pull request approves the interface. Each risk below is accepted by its name, in an answer of its own (`docs/agents/review.md`, "Output").

1. **A teacher who watches a class server over `http://` in the local network has to add a flag** (D4). Until then the TUI does not start. Four members would weigh this again if classes depend on it; nobody has asked the user whether they do.
2. **Risks that stay.** The last ticket records them in `OPEN-QUESTIONS.md`, with what the user was told. A reader learns of each on the TUI page and in the guide for 0.7.3.

| Risk | Reopens when |
|---|---|
| **K4/J4:** whoever takes the port of a stopped server gets the token | there is a way to recognise a server, or a class uses computers on which several people are logged in at once |
| **What is left of K3/J2:** with `localhost`, a program on `[::1]` gets the token as long as nothing has listened on `127.0.0.1`, for each client anew: Python code that makes a client for every request has no protection from the first one. And the other way round: when the server listens elsewhere, on `[::1]` or on the address of the network only, whoever listens on `127.0.0.1` gets it | as K4, or a page recommends `localhost` for the TUI |
| **What is left of J3:** with the flag, whoever is on the way or whoever the name leads to, a proxy included, reads the token | a page recommends the flag outside a network that the teacher controls, or `cantus serve` gets `https` |
| **What is left of K7/J8:** a token below 8 characters, or one that a server splits, shortens or encodes, is drawn; `FetchResult.data` and helpers called directly mask nothing | what the TUI masks, or the shortest length, changes |
| **Textual's own log:** when somebody has switched it on (`TEXTUAL_LOG`), Textual writes the message of a failed request there unmasked, as in 0.7.2 | the TUI or a page switches that log on |
| **What is left of J6:** a login without `@host` with the flag goes to a machine with the user's name; the same mistake in a proxy's address, for another computer | a page shows a login in `--url`, or how a URL is read changes again |
| A login in `--url` without a token goes over `http://` as before | a page shows a login in `--url` |

Conditions of older entries that this epic meets, to be read again there: OQ-026 K5 (the client gets its token once); OQ-028 J6 (how a URL is used), J7 (what a crash report shows), J9 (what a trace says: a masked value only).
J1, J2 while the server is up, J3 without the flag, and K5 in Python end with this epic. K5 for the command, your token to somebody else's server that you name, stays as accepted.

## The five choices, decided by a second committee (2026-12-29)

Record: `.proj.specs/_reports/committee-2026-12-29-epic-0006/`.

| # | Question | Decided | Votes | What was checked |
|---|---|---|---|---|
| Q1 | The public name | `--allow-token-over-http`, `allow_token_over_http`. The help begins with "not needed for this computer", and says that it covers API keys and that a proxy may read the token too | 4 : 1 (one wanted "remote" in the name) | the model in the code is `--allow-unauthenticated-remote` |
| Q2 | A login in `--url` beside an API key | refused only beside a **bearer** token. The text says that both use one header and names `api-key` as the way out | 5 : 0 | run: a login replaces the bearer token; a login and an API key both arrive, which a relay with a password needs |
| Q3 | This computer's own address in the network, `0.0.0.0`, its own name | another computer; the text first points to `127.0.0.1`. **Narrows the user's K2: waiting for the user** | 5 : 0 | the same address belongs to somebody else in the next network; `cantus serve` counts it as not local too |
| Q4 | `localhost` while the server restarts | once a TCP connection to `127.0.0.1` was made, this client does not try `[::1]` any more. **Narrows the user's K3: waiting for the user** | 5 : 0 | run: otherwise a program that sits on `[::1]` gets the token at the first refresh after the server stops, and nobody notices. A server that moves to `[::1]` only needs a new start of the TUI |
| Q5 | The crash report | no variables, and masked messages | 5 : 0 | run: masking variables needs three forms of the token, does not cover a short one and misses members of an exception group |

The six points that the committee asked for before the freeze: 1 is in D2, 2 in D3, 3 and 4 in D5, 5 and 6 in D7 to D9. Point 3 was run: `ws://` in `--url` sends the token in clear, with httpx 0.27.0 and 0.29.0; `wss://` and other schemes do not.

**Waiting for the user** (asked by the coordinating session; the review does not wait): Q3; Q4; does a class use `cantus tui` with a token over `http://` in the local network (bears on D4); are there computers on which several people are logged in at once (bears on K4 and on what is left of K3).

## Surfaces that were never measured (OQ-027)

| Surface | What this epic does |
|---|---|
| K3 with `https` | run, macOS and Linux: `reports/probe/`, certificate for `localhost` only |
| Linux; another user account | run in a container |
| Windows | the ticket of K2 and K3 runs a test of the client with real listeners on `windows-latest`. That is stage-5 evidence; the command as a whole stays "not verified" there and the CHANGELOG says so. A refused connection takes Windows about 2 s (from memory, not measured), so with `localhost` each request to a server on `[::1]` only is slower by that |
| Proxy settings of a system | no lookup happens for this machine: run with the lookup replaced. For another computer the behaviour does not change |
| A real proxy product or tunnel | not needed for this machine, which is asked directly. Otherwise unchanged; not run |

## Out of scope

T-0076; the rest of T-0077; `cantus serve`; a pause after a lost connection (K4, voted down); a warning on the screen instead of D4 (voted down); keeping or comparing addresses (J3 A and B); masking a login or a proxy's password in what a server sends.
