# T-0042 stage 8

2026-12-23, macOS 27.2.1 arm64. Ticket build: commit `b95ddbb`, the last that changes a shipped file (`git archive`, `uv build
--wheel`, `cantus_agent-0.7.0-py3-none-any.whl`, sha256 `6dbf4b12c0e4ea3049595173c55d80fa541590a045d090179abcc0233e1a3b01`),
installed with `[serve]` in a fresh environment, Python 3.13.11. Baseline for S8-4: `e4d6957`, sha256
`2b6a1e92e836349cc2f9ccff934cfc42a22aa8bb61c8f7694defa7f93d61861c`, built the same way. Both wheels are named 0.7.0; the hash and
`cantus.__file__` tell them apart. Every run had its working directory outside every checkout, picked a free port, checked that its
own process bound it, stopped it by pid and found no stray process before or after. Paths in the outputs are shortened
(`<s8>`, `<tmp>`, `<home>`).

| Row | Surface | Result | Verdict |
|---|---|---|---|
| S8-1 | the built site (`vitepress preview`, from an archive of `b95ddbb`) in a real browser, Chrome 156 | English page and mirror: 60 in-page links, 12 targets, each clicked, each lands on its heading (H2 at 110 px, H3 at 134 px from the top). The three new table rows, the section "Testing your server" and its output block render; no skip marker shows. The CHANGELOG page has 19 links to the guide, all under `https://github.com/schola-cantorum/cantus/blob/main/docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md` | verified |
| S8-1, GitHub | the pushed branch on github.com | the guide opens; the anchors of all 20 entries exist and none of its 33 internal links is dead. Two addresses opened directly in Chromium 150 (`agent-browser`) scroll to their heading, as does the 0.6 to 0.7 guide on `main` (control) | verified for the branch; the `blob/main` address answers 404 until the merge |
| S8-2 | page runner, ticket wheel (`s8-2.txt`) | `verify_page` passes: 10 blocks run, 2 skipped, the five output lines appear. The page's own subprocess imported cantus from the wheel's `site-packages`. Control: the page with one expected line changed fails | verified |
| S8-3 | the guide's `curl` step, real `cantus serve` (`s8-3-curl.txt`) | with the header 200 `{"result":"hi"}`; without it 415. Also run: `--host 0.0.0.0` without authentication exits 1 with the message S1 quotes, nothing bound | verified |
| S8-3 | the guide's before blocks on the released 0.7.0 (`s8-3-before-*.txt`) | 12 of 12 print the output the guide states, on Python 3.10.19 and 3.13.11. Installed from PyPI; PyPI lists the wheel's sha256 as `a458a9a1b58014b98d941f683291b563d7b55a58024c7c623c74116f6e5deccc` | verified |
| S8-4 | S-11, real `cantus serve` (`s8-4-ticket.txt`, baseline `s8-4-base.txt`) | (1) normal registry, bearer: starts, `/openapi.json` 401 without and 200 with the token. (2) drifted subclass, bearer: one stderr line `cantus serve: error: …`, exit 1, port never bound (outside poll and `socket.bind` audit), the subclass's stamp present. (3) the same on `e4d6957`: a 17-line traceback, exit 1. (4) a channel whose `mount()` raises: traceback kept, `RuntimeError: mine` | verified |

**The trigger of S8-4 (2) and (3) is a patch**: the registry module `reg/reg_drift.py` replaces
`cantus.serve.app.CantusFastAPI` at import. The run shows what the CLI does when the check fires, not that a
released FastAPI makes it fire.

A first measurement of S8-1 was wrong and is not used: it read the scroll position 0.65 s after each click, and VitePress
starts to scroll up to about 0.75 s after it, so three to five targets looked missed. The figures above wait 1.6 s. In the
app's built-in browser GitHub does not scroll to an anchor when an address is opened directly, for the old guide on `main`
either; that is why Chromium was used for that part.

Not verified: browsers other than Chromium; Windows and Linux for these rows; S1's `cantus serve --host 0.0.0.0 --auth-mode
bearer` as a running server; the guide's steps for tunnels, nginx, containers and hosted notebooks.

Files: `build.sh`, `run_all.sh`, `s8_page.py`, `s8_guide.py`, `s8_guide_before.py`, `run_s11.py` with `reg/` are the scripts.
