# T-0062 — a malformed header stalls `cantus serve` through h11 (2026-12-23)

Question: what can a sender without a credential do to `cantus serve` through its HTTP parser, who can send it, and what can a reader of 0.7.1 do about it?

## Upstream

- python-hyper/h11 pull request 233, opened 2026-12-20, open and not merged, no comment and no review (GitHub API, 2026-12-23). It says that two
  patterns of `h11/_abnf.py`, for a header line and for a chunk header, backtrack quadratically, and gives an input for each.
- h11 0.16.0 is the newest release on PyPI, and PyPI lists no advisory for it (2026-12-23). `pip-audit` therefore does not see this, and no
  acknowledgement in `supply-chain.yml` will turn red when a fix is released.

## Which versions a reader gets

`pyproject.toml` asks for `uvicorn>=0.30,<1` and does not name h11; `uv.lock` is not tracked. `uv sync` on 2026-12-23 with the extras `dev`, `serve`,
`providers`, `tui` and `huggingface` resolved uvicorn 0.58.0 and h11 0.16.0. That uvicorn picks `zttp`, then `httptools`, then h11, by what is installed
(`uvicorn/protocols/http/auto.py`). Neither of the first two came with those extras. The coordinating session measured uvicorn 0.56.0 with
h11 0.16.0 (*local*).

## Measured

macOS 27.2.1, Apple Silicon, Python 3.13.11, uvicorn 0.58.0, h11 0.16.0. A real `cantus serve --auth-mode bearer` on a free loopback port, stopped by
its pid. One raw request with one malformed header line of the kind the pull request describes, no credential. The script is not committed; the
form of the input is in the pull request.

| Characters in the header | Its own answer | Another client, right token, sent 0.1 s later |
|---|---|---|
| none (idle) | – | 0.05 s, 200 |
| 16,000 | 400 after 0.88 s | 200 after 0.80 s |
| 30,000 | 400 after 3.04 s | 200 after 2.94 s |
| 45,000 | 400 after 6.93 s | 200 after 6.83 s |
| 60,000 | 400 after 14.37 s | 200 after 14.27 s |
| 60,000 ordinary characters (control) | 401 after 0.003 s | – |

- Five requests of 30,000 characters at once: the other client waited 11.5 s; afterwards 0.001 s. So requests add up, and the server recovers.
- `cantus serve` wrote no `refused` record: the parser answers before the application sees a request. uvicorn logs `Invalid HTTP request received.`
- 0.7.0 (the source of the tag, same dependencies), 30,000 characters: 400 after 2.42 s, the other client 200 after 2.31 s.
- A web page: from a page on the server's own origin in Chromium 156, `fetch` with a header value of 30,000 spaces and a control character, in four
  forms. Spaces then NUL: the browser refused to send it (`TypeError`). Spaces then VT, `x` then spaces then VT, and VT then spaces then VT: 400 in 2 to 4 ms.
  Control: spaces then VT given to the parser as they are take it 2.34 s, so the browser must have removed the spaces at the start (inferred; the Fetch
  standard asks for that). No way was found for a page to do this; the four forms are not all there are.

## Not measured

A tunnel or a reverse proxy in front (whether it passes such a header on); another parser (`httptools`, `zttp`); the chunk header; more than
60,000 characters; other uvicorn versions; Linux and Windows; browsers other than Chromium.

## What a reader can do

Bound to loopback without a relay, the server is not reachable from other machines; other users of the same machine still reach it. No
setting of cantus or uvicorn was found that limits this, and none is recommended in the entry.
