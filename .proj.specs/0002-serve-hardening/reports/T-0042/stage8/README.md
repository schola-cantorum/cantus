# T-0042 stage 8

2026-12-23, macOS 27.2.1 arm64. Every row was run on the build of `9a3f57e`. The one later commit that changes a shipped file, `898fb6d`,
changes three phrases of `CHANGELOG.md`. Ticket wheel: `git archive`, `uv build --wheel`, `cantus_agent-0.7.0-py3-none-any.whl`, sha256
`f9c718161d532b9f1430ec6f6c3f75321d3c4dac0b1ada0cc21687d916d678c2`, installed with `[serve]` in a fresh environment, Python 3.13.11,
FastAPI 0.168.4, Starlette 1.11.2, uvicorn 0.58.0. Baseline for S8-4: `e4d6957`, sha256
`2b6a1e92e836349cc2f9ccff934cfc42a22aa8bb61c8f7694defa7f93d61861c`, built the same way. **The hashes cannot be reproduced**: two builds of
one commit differ. They identify the files used here; both wheels are named 0.7.0, so the hash and `cantus.__file__` tell them apart.
Every run had its working directory outside every checkout, picked a free port, checked that its own process bound it, stopped it
by pid and found no stray process. Paths in the outputs are shortened (`<s8>`, `<tmp>`, `<home>`).

| Row | Surface | Result | Verdict |
|---|---|---|---|
| S8-1 | the built site (`vitepress preview`) in a real browser, Chromium 150 (`s8-1-site.txt`, `s8_site.sh`, `s8_page.js`) | English page and mirror: 61 in-page links, 12 targets, each clicked, each lands on its heading (H2 at 110 px, H3 at 134 px from the top). The three new table rows, the section "Testing your server" and its output block render; no skip marker shows. The CHANGELOG page has 19 links to the guide, all under `https://github.com/schola-cantorum/cantus/blob/main/docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md`; the TUI page and its mirror link the changelog page of their language | verified |
| S8-1, GitHub | the pushed branch on github.com, at `d903891` | the guide opens; the anchors of all 20 entries exist and none of its internal links is dead. Two addresses opened directly in Chromium 150 scroll to their heading, as does the 0.6 to 0.7 guide on `main` (control). No raw output kept; the headings have not changed since, and a test checks the guide's links | verified for the branch; the `blob/main` address answers 404 until the merge |
| S8-2 | page runner, ticket wheel (`s8-2.txt`) | `verify_page` passes: 10 blocks run, 2 skipped, the five output lines appear. The page's own subprocess imported cantus from the wheel's `site-packages`. Control: the page with one expected line changed fails | verified |
| S8-3 | the guide's `curl` step, real `cantus serve` (`s8-3-curl.txt`) | with the header 200 `{"result":"hi"}`; without it 415. Also run: `--host 0.0.0.0` without authentication exits 1 with the message S1 quotes | verified |
| S8-3 | the guide's before blocks on the released 0.7.0 (`s8-3-before-*.txt`) | 12 of 12 print the output the guide states, on Python 3.10, 3.11, 3.12 and 3.13. Installed from PyPI; PyPI lists the wheel's sha256 as `a458a9a1b58014b98d941f683291b563d7b55a58024c7c623c74116f6e5deccc` | verified |
| S8-4 | S-11, real `cantus serve` (`s8-4-ticket.txt`, baseline `s8-4-base.txt`) | (1) normal registry, bearer: starts, `/openapi.json` 401 without and 200 with the token. (2) drifted subclass, bearer: one stderr line `cantus serve: error: …`, exit 1, port never bound (outside poll and `socket.bind` audit), the subclass's stamp present. (3) the same on `e4d6957`: a 17-line traceback, exit 1. (4) a channel whose `mount()` raises: traceback kept, `RuntimeError: mine` | verified |

**The trigger of S8-4 (2) and (3) is a patch**: the registry module `reg/reg_drift.py` replaces
`cantus.serve.app.CantusFastAPI` at import. The run shows what the CLI does when the check fires, not that a
released FastAPI makes it fire.

A first run of all rows, on `b95ddbb`, gave the same results. This run replaces its outputs: the scripts here are the ones that were run
(before, they had been reformatted afterwards), S8-1 keeps its raw output, and the before blocks also ran on 3.11 and 3.12.
In the first S8-1 the scroll position was read 0.65 s after each click; VitePress starts to scroll up to about 0.75 s after it, so
some targets looked missed. `s8_page.js` waits 1.6 s.

Not verified: browsers other than Chromium; Windows and Linux for these rows; the wheel on another Python or another set of FastAPI and
Starlette; S1's `cantus serve --host 0.0.0.0 --auth-mode bearer` as a running server; the guide's steps for tunnels, nginx, containers
and hosted notebooks.

Files: `build.sh`, `run_all.sh`, `s8_site.sh`, `s8_page.js`, `s8_page.py`, `s8_guide.py`, `s8_guide_before.py`, `run_s11.py` with `reg/` are the scripts.
