# T-0090: stage 8

2026-12-29, macOS arm64. Surface: the real `cantus serve` from a wheel of `8bb6eea` in new environments outside every checkout, started from the command line with LINE and a channel object that adds `GET /{path:path}`; raw HTTP requests on loopback, secrets made up for the run. Script `run.py`, output `output.txt`. Control: 0.7.2 from PyPI.

| | FastAPI | foreign `Host`, foreign `Origin`, relayed: `HEAD /channels/line` | permitted `HEAD` | signed and wrong webhook |
|---|---|---|---|---|
| 0.7.2 | 0.170.1, Python 3.13 | **200, the host's handler ran**, all three, auth `none` and `bearer` | 200 | 200, 401 |
| this ticket | 0.170.1, Python 3.13 | 400, 403, 403 (`bearer`: 400, 403, 400), no handler | 200 | 200, 401 |
| this ticket | 0.169.1, Python 3.12 | the same | 405 | 200, 401 |
| this ticket | 0.115.0, Python 3.10 | the same | 405 | 200, 401 |

Every refusal has its record in the log. Not verified: a real chat platform, a browser, Windows, Linux.
