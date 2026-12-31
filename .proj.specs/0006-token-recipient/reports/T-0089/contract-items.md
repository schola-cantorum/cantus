# T-0089: every change since 0.7.2, and where it is recorded

Taken on 2026-12-30 from the contract lists in the Comments of T-0085 to T-0088, section 4 of the matrix, `ticket-rules.md` (section 1, "Contract list") and the `[Unreleased]` section on `2326178`. T-0088's list is from its branch (`b437046`); it is read again when that is on `main`.

**Kind**: B breaks something that worked, C changed, S security. **Guide**: the ID of the entry in `MIGRATION_v0.7.2_to_v0.7.3.md`. "85/3" is number 3 of T-0085's list; "M7" is item 7 of the matrix, section 4.

## The token of `cantus tui`

| Guide | Item | Source | Kind | CHANGELOG |
|---|---|---|---|---|
| C1 | A token over `http://` to another computer is refused; the flag, with the exact command. What counts as another computer: also the own address in the network, the own name, `0.0.0.0`, `localhost.`, `x.localhost`, `127.1`, a zone, a host that begins with `xn--` | M1; 87/1, 87/2; 86/8; 88/10 | B | Breaking |
| C2 | With a token the address begins with `http://` or `https://`, with the flag too. `http:/127.0.0.1:8765`, one slash, is not refused and shows `down (server unreachable)` | M10; 87/3, 87/9; 86/7 | B | Breaking |
| C3 | A login in the address beside a bearer token is refused, on every host. Beside an API key both are sent, as before | M4; 87/4 | B | Breaking |
| C4 | `--a` is no longer short for `--auth-mode`; `--allow` is taken for the new flag | M11; 87/8 | B, small | Breaking |
| C5 | A server on this computer is asked directly. A proxy for it is passed over, one on purpose too: `ssh -L` for `ssh -D` | M6; 86/1, 86/2 | C, S | Security, Changed |
| C6 | `localhost` is `127.0.0.1`, then `[::1]` only while every attempt was refused; `http://[::1]:…`; start the TUI again when the server moves. On Windows how much slower, and that a `timeout` under 2 s never reaches `[::1]` | M7; 86/3 to 86/6 | C, S | Security, Changed |
| C7 | A token of 8 characters or more is `***` on the screen, in a refusal, in `FetchResult.error`, in a report; numbers too. What is not masked | M8; 88/1 to 88/3 | C, S | Security |
| C8 | A crash report has no variables, no colours, and limits; a message is written as on the screen; three lines for a mistake in CSS; notes once; circles end; the line in place of a report | M9; 85/4 to 85/7; 88/4 to 88/9 | C, S | Security, Changed |
| N1 | `allow_token_over_http=True` in `IntrospectionClient`, `CantusTUI`, `run_tui`; only a `bool`; who raises what; the order when there are two mistakes | M2; 87/1, 87/5 to 87/7 | B, new | Breaking |
| N2 | A client reads its token once, when it is made, "no token" too. Set the variable first; a new token needs a new client. A request raises nothing for a token that went bad | M3; 85/1, 85/2 | B | Breaking |
| N3 | An unknown `auth_mode` is a `ValueError`; before, no token was sent, without a word | M5; 87/5 | B | Breaking |
| N4 | New texts in `FetchResult.error` for "no host" and "did not refuse another request"; masked values; `FetchResult.data` as the server sent it | 86/6, 86/7; 88/1, 88/2 | C | in C6, C7 |
| A1 | `CantusTUI(url=…)` reads the token when it runs. After a crash the same object does not start again; after `q` it did not in 0.7.2 either (run on both builds, `twice.txt`) | 85/3, 85/10 | B for tests and notebooks | Breaking |
| A2 | For a subclass: `App.exit(self, message=…)`, `App.panic(self, …)`, `error_console`, `set_styles()`, an exception with `__rich__`, a stderr that takes nothing | 85/5, 85/6, 85/8, 85/9 | C | one bullet, Changed |
| A2 | The TUI's own line in Textual's log about a pane that failed holds the type of the error only; the message is in the report | 85/11 | C | the same bullet |

Known, not repaired: in the second line of a mistake in CSS, `[b]`, `[/b]`, `[i]`, `[/i]` and `[/]` of the student's own text are missing (`cantus/tui/_crash.py`, `_TAGS`, on T-0088's branch). The guide says it in half a sentence of C8. The token stays hidden: the mask works on the text with the tags and once more without them (read in `_css`). Dropped, with this reason, and named to the user with the merge.

## Everything else that is under `[Unreleased]`

These bullets exist. They stay as they are but for order, the correction below, and missing pull request numbers.

| Guide | Item | Source | Kind |
|---|---|---|---|
| S1 | `cantus serve` with settings that cannot be used: one line, status 1, was 3 | #145 | B |
| S2 | the same under one's own uvicorn: `RuntimeError` | #145 | B |
| S3 | `send()` of LINE and Discord: `ValueError` for a token that no header can hold | #145 | B |
| I1 | higher lowest versions: `websockets`, `uvicorn`, `h11`, `openai`, `groq`, `google-genai`, `pydantic`; a project that needs an older one can get an older cantus | #150, #137 | B for some |
| I2 | 0.7.3 is the last version for Python 3.10 and 3.11; 3.13 is recommended | ADR-0019, #137 | notice |
| S4 | Google Chat passes over a proxy address that gRPC cannot use. Some that worked are passed over now: something behind host and port, a percent escape in the host, zeros in front that make the port longer than five digits. Write the address plainly | #145 | B for some |
| M1 | Gemini: `stop_reason` is `tool_use` when the model calls a tool, was `end_turn`; `end_turn` without a reason, was `error`; results of tools go back with the role `user`. Anthropic: `max_tokens` is 16,000 when nobody sets it. A cut answer gives a `UserWarning`, which matters where warnings are errors | #146 | B for code that compares |
| I1 | `dev`, and `all` with it: `pytest-cov>=7.0`, `pyyaml>=6.0.2` | #150 | B for some |
| changelog only | the two MCP adapters and the dict for Anthropic's memory tool, which never worked as described (#144); what `AutoMemory` tells the model; Discord's log; leaving `cantus tui` with TLS work under way; `chat()` with `system` or `tools` for Gemini | #140, #145 to #147 | nothing to change in code that worked: texts, or calls that failed before. `atexit` functions that no longer run on leaving are named in the changelog |

**To correct:** the Google Chat bullet says that with a badly written host or port gRPC "always failed to connect". Measured by the coordinating session with grpcio 1.86.1: a host with a valid percent escape (`127%2E0.0.1`) and a port with zeros in front did work; the first, and a port that zeros make longer than five digits, are passed over now, with the warning.

## The known issues of 0.7.2 about the token

| 0.7.2 says | From this version on |
|---|---|
| a proxy can receive the token | not for a server on this computer. For another one over `http://` only with the flag; over `https://` only a proxy that opens the encryption and whose certificate this computer trusts |
| what it says of a login in `--url` | **not ended:** a login without a token still goes over `http://`, to a proxy and to a name that leads elsewhere, without the flag |
| another program can receive it | less often: what is left is in `risks.md`, 1 to 3 |
| the token to a name that leads elsewhere, or after a login that went wrong | over `http://` only with the flag |
| what a server sends back is shown | masked, with exceptions |
| two clients in one program share the token | ended for clients, not for two `CantusTUI(url=…)` |

What 0.7.2 lists beyond the token of `cantus tui` is not this epic's; the release ticket goes through that list.
