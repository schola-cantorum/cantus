# T-0076: coverage report (stage 5, provisional until stage 8)

macOS arm64, on `d265473`. "New" is Python 3.13.14 with FastAPI 0.170.1, httpx 0.29.0, `websockets` 17.4, gRPC 1.86.1, pubsub 2.44.1; "low" is Python 3.10.19 with FastAPI 0.115.0, httpx 0.27.0, `websockets` 13.0. Red output: `red/`. Mutations: `mutations.py`, `mutations.txt`: 39, each caught, and a control that passes; run again after the fixes of stages 6 and 7.

| Rows | Seam | Tests | Measured coverage | Criterion | Uncovered, and why |
|---|---|---|---|---|---|
| 1, 2, 3, 4 | the command and an application in processes of their own; `http_client()` | `tests/serve/test_no_secret_in_messages.py` | `_outbound.py` 94 % with branches in process; the line for the certificates and the filter's way past a record without arguments are the rest, the first is reached in a process of its own | A1 | the proxy settings of Windows and macOS themselves: read, not run |
| 5 to 8 | `GatewayClient` and its log | `tests/serve/channels/test_realtime_messages.py`; the tests of T-0066 and T-0067, unchanged | `_realtime.py` 93 % with branches; every new line | A2, A4 | the five cases with the real library are skipped where `websockets` is older than 15 |
| 9, 10, 11 | `send()` and the log of httpx, against loopback | `tests/serve/channels/test_outgoing_tokens.py` | `line.py` and `discord.py`: every changed line | A3, A4 | - |
| 12, 12b, 12c, 13 | `connect()` in a process of its own; the subscriber; the access token | `tests/serve/channels/test_googlechat_messages.py` | `googlechat.py` 93 %, `_googlechat_internals.py` 95 %; every new line and the emulator's branch since the fixes | A2, A3, A4 | `send()` of Google Chat stops earlier today, because `serve()` does not give this channel its client; so row 13 is tested at the token |
| 14 | a loopback proxy with a login | two tests at the end of `test_no_secret_in_messages.py` | G; two mutations | A4 | a proxy with `https://` |
| 15 | pages | `tests/docs/test_serve_error_lines.py` | red: 6 | A5 | - |
| 16 | pages, CHANGELOG, docstrings | none | judged at stage 6 | A5 | not applicable |

The run that gave these numbers had two failures in 396, on a computer with a load of 200 from other work; its output did not keep the names. The gateway's tests alone passed after it (179). The whole folder is run again on a quiet computer before the pull request, see the ticket.

## Departures from the plan's text

- Design 8 is a subclass of the library's transport, see the plan ("As built").
- The answer that is no TLS (row 6) has no test of its own: its lines are asyncio's, see stage 8.
- The secrets are looked for as they are and in the base64 of a proxy's header. They are letters and digits, so percent-encoding does not change them; that form of the rows' preamble has no case.
- Row 11, "two applications do not mask twice", was dropped: masking `***` again gives `***`, so it could not fail.
- Rows 2 and 3 and the certificate were first seen red against `main` after stage 6 asked for it (`red/slice-1-rows-1-to-3-on-main.txt`).
- Row 11's two platforms are led to loopback by a transport of the test, as planned. A tab and other control characters in a token are refused now, also DEL, which httpx used to send.
- With `tests/serve` before `tests/cli` in one process, `test_bearer_kebab_maps_to_bearer_enum` fails, on `main` (`a219c68`) as well. CI's order is the other way round.
