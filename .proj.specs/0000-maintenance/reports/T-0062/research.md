# T-0062 — a malformed header stalls `cantus serve` through h11 (2026-12-23)

Question: what can a sender without a credential do to `cantus serve` through its HTTP parser, who can send it, and what can a reader of 0.7.1 do about it?

## Upstream

- python-hyper/h11 pull request 233, opened 2026-12-20, open and not merged, no comment and no review (GitHub API, 2026-12-23). It says that two
  patterns of `h11/_abnf.py`, for a header line and for a chunk header, backtrack quadratically, gives an input for each, and changes both patterns so that they no longer do. The
  change was not tried here.
- h11 0.16.0 is the newest release on PyPI, and PyPI lists no advisory for it (2026-12-23). `pip-audit` therefore does not see this, and no
  acknowledgement in `supply-chain.yml` will turn red when a fix is released.

## Which versions a reader gets

`pyproject.toml` asks for `uvicorn>=0.30,<1` and does not name h11; `uv.lock` is not tracked. `uv sync` on 2026-12-23 with the extras `dev`, `serve`,
`providers`, `tui` and `huggingface` resolved uvicorn 0.58.0 and h11 0.16.0. That uvicorn picks `zttp`, then `httptools`, then h11, by what is installed
(`uvicorn/protocols/http/auto.py`). Neither of the first two came with those extras. The `serve` extra alone was not installed
separately; uvicorn asks for httptools only in its `standard` extra, which cantus does not use (read). The coordinating session measured the same stall with uvicorn 0.56.0;
its output is not in the repository.

Colab is likely not affected in the environments on record: they hold `httptools==0.9.0` and `uvicorn==0.54.0`
(`.proj.specs/0001-tool-rename-phase-one/reports/T-0010-colab/pip-freeze-ticket.txt:221`, `:690`), and by the order above uvicorn would pick httptools (inferred, not measured; the order of 0.54.0 itself was not read).

## Measured

macOS 27.2.1, Apple Silicon, Python 3.13.11, uvicorn 0.58.0, h11 0.16.0. A real `cantus serve --auth-mode bearer` on a free loopback port, stopped by
its pid. One raw request with one malformed header line of the kind the pull request describes, no credential. The script is not committed; the
form of the input is in the pull request.

| Characters in the header | Its own answer | Another client, right token, sent 0.1 s later |
|---|---|---|
| none (idle) | – | 0.04 s, 200 |
| 16,000 | 400 after 0.82 s | 200 after 0.72 s |
| 30,000 | 400 after 3.05 s | 200 after 2.94 s |
| 45,000 | 400 after 7.02 s | 200 after 6.91 s |
| 60,000 | 400 after 14.25 s | 200 after 14.16 s |
| 60,000 ordinary characters (control) | 401 after 0.003 s | – |

Raw output: `timings.txt`. A first run the same day, whose output was not kept, gave 0.88, 3.04, 6.93 and 14.37 s. 60,000 is where the measurement stopped, not a limit: h11's own
limit of 16 KiB applies to an event that has not arrived in full (`h11/_connection.py`), and a header that arrives in one read is not one (read).

- Five requests of 30,000 characters at once: the other client waited 20.8 s (11.5 s in the first run; why the two differ so much was not examined); afterwards 0.004 s. So requests add up, and the server recovers.
- `cantus serve` wrote no `refused` record: the parser answers before the application sees a request. uvicorn logs `Invalid HTTP request received.`, as for any other
  invalid request.
- 0.7.0 (the source of the tag, same dependencies), 30,000 characters: 400 after 3.71 s, the other client 200 after 3.61 s (2.42 s and 2.31 s in the first run).
- A web page: from a page on the server's own origin in Chromium 156, `fetch` with a header value of 30,000 spaces and a control character. **Only two of the
  forms tried say anything**, those with the spaces at the start: with NUL at the end the browser refused to send it, with VT it was answered 400 in 2 ms, while the
  same value given to the parser untrimmed takes it 3.59 s. So the browser must have removed the spaces (inferred; the Fetch standard asks for that). The other two
  forms, with a character before the spaces, are fast for the parser whoever sends them (0.00 s) and prove nothing about the browser. The fifth line of `timings.txt`, spaces then `x`, is a legal value, as a control. No way was found for a page to
  do this; few were tried.

To repeat it: start `cantus serve --auth-mode bearer` on a free port, send `GET /health` with a valid `Host` and one more header in the form the pull
request gives, over a plain socket in one write, and 0.1 s later `GET /health` with the token from a second socket. The script is left out on purpose, so that this
repository does not carry a ready tool against an unfixed release; the pull request already shows the input.

## Not measured

A tunnel or a reverse proxy in front (whether it passes such a header on); another parser (`httptools`, `zttp`); the chunk header; more than
60,000 characters; a sender on another machine, where a header can arrive in pieces; other uvicorn versions (apart from the 0.56.0 above, without output) and other h11 versions, older ones included; Linux and Windows; browsers
other than Chromium.

## What a reader can do

Bound to loopback without a relay, the server is not reachable from other machines; other users of the same machine still reach it. `Settings` and
the flags of `cantus serve` have nothing that limits this. uvicorn has three settings that come near, all read and none tried: `h11_max_incomplete_event_size` applies only to an event that
has not arrived in full; `limit_concurrency` is checked after the parsing; `http` chooses another parser, and `cantus serve` does not pass it on. None is recommended in the entry.
