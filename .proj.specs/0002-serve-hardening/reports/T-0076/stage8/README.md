# T-0076: stage 8

2026-12-29, macOS arm64. Surface: the real `cantus serve` in a process of its own, installed from a wheel into a new environment outside every checkout; for Google Chat with the real gRPC library. Secrets are made up for each run, and a sandbox lets only loopback connections out (`info_bot.py` has no sandbox: it leads both platforms to loopback itself). Control: 0.7.2 from PyPI with the same scripts. A run counts only when the server started, or printed why not.

| File | Script | 0.7.2 | This ticket |
|---|---|---|---|
| `serve-output.txt` | `../probes/serve_output.py`, 18 cases | password or user name in 8 cases, up to 47 lines, status 3 | none in 18; a start that fails prints one line, status 1. Python 3.13 with the newest libraries |
| the same, third part | the same, Python 3.10 with the lowest versions | - | none in 18. `websockets` 13 uses no proxy, so the sandbox stops Discord there (`errno 1`); httpx 0.27 ignores a missing certificate file and starts |
| `gchat-connect.txt` | `../probes/gchat_connect.py`, 7 addresses | gRPC prints the password in 4 | none in 7 |
| `info-bot.txt` | `info_bot.py`, log at INFO | bot token and interaction token, once each | `***` in place of both; the platforms still get them. Python 3.13 and 3.10 |

- `serve-output.txt` is from `165fccb`, `no-tls.txt` from `39bb127`, the other two from `c2af444`. After `165fccb` `cantus/` changes in the filter for httpx's log, in the pattern for Google Chat's proxy and in docstrings (once more after `c2af444`, held by the tests and `../probes/grpc-uses-it.txt`); neither is in the way of a start or of Discord, so those two were not run again.
- "disc junk TLS", a proxy that answers and then sends no TLS: about 10 lines at each try are asyncio's report of an error inside `websockets` 17.4 (`no-tls.txt`). No secret in it; 0.7.2 has it too, not changed. How many tries fit into a run differs.
- With uvicorn 0.30.0 on Python 3.10, `Ctrl+C` ends in a `KeyboardInterrupt` report of about 30 lines. `main` does the same (43 lines in both, run by hand, not kept).

Not verified: real Discord, Telegram, LINE and Google; Windows and Linux by hand (CI runs the tests there); the proxy settings of the system itself.
