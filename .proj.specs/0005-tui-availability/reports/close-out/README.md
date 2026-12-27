# Close-out evidence: the chains that were run

Evidence for `review/chain-analysis.md`, where the J ids are defined and the K ids of epic 0002 are used again. Run on 2026-12-27, macOS 27.2.1 on an Apple M1, Python 3.13.11,
textual 8.2.8, httpx 0.29.0, httpcore 1.0.9, h11 0.16.0, rich 15.0.0, tmux.

- **`main`:** a wheel built from `2e2979f` and installed in an environment of its own; its `cantus/` is that of the commit (compared file by file). Its version still says 0.7.1.
- **0.7.1:** `cantus-agent==0.7.1` from PyPI, in another environment. Every other package has the same version in both, and `socksio` is in both.

| File | What it is |
|---|---|
| `chains.py`, `chains-main.txt`, `chains-0.7.1.txt` | the installed `cantus tui` in tmux, with a real `cantus serve` or a listener that notes what it was sent |
| `lag.py`, `lag-main.txt`, `lag-0.7.1.txt` | J13 and J14: how long the event loop is held, the real app and client in Textual's pilot, the server in another process |
| `exchange.py`, `exchange-main.txt` | J13: the client's own share of one key exchange, a client without DHE, and the TLS to an `https://` proxy (OpenSSL 3.5.4) |
| `selection.py`, `selection-main.txt`, `selection-0.7.1.txt` | J15 in Textual's pilot |
| `keys-main.txt` | `T-0056/measure/keys.py` on this wheel, for the 1 s of M4: no press over 1 s after a poll; after `r` **no result**, because the machine was not quiet for five minutes. The traceback of the script's own server, a connection reset, was left out |
| `conditions-main.txt` | `0000-maintenance/reports/T-0059/conditions.py`, run again on `2e2979f` for the conditions of OQ-026 |

Run again (no group takes much more than two minutes; groups may run at the same time, but `load`, `handshake`, `trace_load` and `lag.py` want a quiet machine). The environment needs `cantus-agent[serve,tui]` **and `socksio`**; without it `crash` and `echo_and_crash` stop with a message, because the TUI would not start and nothing would be shown:

    <env>/bin/python -I <this folder>/chains.py <label> proxy system_proxy late_listener name takeover other_server crash echo_and_crash echo caller steps hidden login load handshake trace_load
    <env>/bin/python -I <this folder>/lag.py <label>
    <env>/bin/python -I <this folder>/exchange.py <label>
    <env>/bin/python -I <this folder>/selection.py <label>
    .venv/bin/python .proj.specs/0000-maintenance/reports/T-0059/conditions.py

The committed outputs are joined from runs of single groups, with the label written out; nothing else was changed in them. The handshake group, and later `lag.py`, ran for both builds at the same time.

**Limits.**

- Loopback only, one user, one Mac. "Another program" is a thread of the script.
- The proxy settings of the system (J1) and what a name leads to (J3, and J6 in the group `login`) were not changed on the computer: the lookup is replaced inside the started program. On Windows the lookup is another function; not run.
- J16 was measured with a name of the character U+007F, which grows when it is shown; no cheaper body was looked for. The pause of all dashboards was not run here.
- All credentials are throwaway constants. Every program was stopped by its pid or by its own tmux socket.
- The key exchange of J13 uses a modulus that is no prime. Only its length matters for the time.

**Readings that were thrown away.**

- J9 was first run with several runs in one list. The cursor never reached them, on both builds, so the Inspector showed nothing of them. Now each case has a server of its own, with a control.
- J13 was first run with the 8192-bit group of RFC 7919. That one is cheap (0.02 s), because OpenSSL uses a short exponent for a group it knows; it says nothing about a group without a name.
- J7 was first run with a server that repeats the token in every field **but the run id**, and showed nothing on `main`. A reviewer found the missing field.
- J13 was first measured against a server that keeps its connections open, and divided by the presses of `r` and not by the refreshes. A reviewer found both: 0.7.1 looked better, and each refresh cheaper, than they are.
- J16 was not looked for at first: the first version said that a watching TUI cannot harm the server, from a count of connections alone (J12).
- J13 and J14 were first judged by 24 or 40 key presses alone, with that group. For J14 the event loop is the better measure, and its result is the one reported.
