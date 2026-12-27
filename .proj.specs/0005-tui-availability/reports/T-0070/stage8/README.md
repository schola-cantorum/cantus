# Stage 8 of T-0070

One wheel, built from `5060d65`, the last commit with a change of `cantus/`; what came after changes texts, records and the harness, not the package's code. macOS 27.2.1, Apple M1, 8 GB, tmux 3.6b; Python 3.13.11 with httpx 0.29.0, and 3.10.19 with httpx 0.27.0; Textual 8.2.8. Paths of the machine are replaced.
The control is a wheel of `6a686bc` with the same packages as on 3.13: `../probes/watched.txt` and `../probes/slow_tool.txt`, the parts headed `main`.

| File | What it is |
|---|---|
| `watched.txt` | A6: `probes/watched.py`, a real `cantus serve` with `bearer`, three dashboards, another client that asks for `/health` without a pause |
| `slow_tool.txt` | A4 and the price: `probes/slow_tool.py` |
| `run.txt`, `run-3.10.txt` | the harness, all default scenarios, on a machine that had become quiet: **52 of 52** on 3.13, **51 of 52** on 3.10. `cert-missing` fails there as before this ticket: that httpx ignores a wrong path in `SSL_CERT_FILE`, as the TUI page says |
| `run-select.txt` | `select` after its change, with two scenarios that the first runs could not judge |
| `run-void.txt`, `run-3.10-busy.txt` | the first runs, thrown away, see below |

**A6.** Share of the time that the other client waits, in windows of 10 s:

| Name | 3.13 | 3.10 | `main`, 3.13 |
|---|---|---|---|
| 50 MB | 18, 0 % | 21, 0 % | 92, 94 % |
| 200 MB | 86, 18, 0, 0, 0 % | 89, 60, 1, 0, 0 % | 96, 99, 100, 100, 100 % |
| 200 MB, dashboards open before the call | 94, 53, 0, 0, 0 % | not run | 94, 100, 100, 100, 100 % |
| `a`; 50 MB in the second row | 0 % | 0 % | 0 % |

After the first requests the slowest answer took 0.02 s on 3.13 and 0.09 s on 3.10. All dashboards say `up`, the Inspectors have the new texts, and the server ends within a second of `SIGTERM` on 3.13; on `main` it took 4.9 to 9.8 s with 200 MB.

**A2, A3.** In the Inspector of a real terminal `Enter` brings `(loading…)` within 1 s, and the text again after the answer: 50 MB and 200 MB, both Pythons.

**A4.** A Tool of 20 s: the steps of a finished run stay on the screen; on `main` `timed out` takes their place after 16 s. **The price:** a Tool of 12 s and a move to another finished run: `timed out; not asked again …` until `Enter`, which brings the steps.

**What was thrown away, and one scenario that changed.**

- The first run on 3.13 is void: a key of `control` took 0.33 s, because other programs on the machine were busy. The first one on 3.10 had five failures: `cert-missing`; two keys just over 1 s (`wide-permissions`, `many-cells`) and `tls-dhe-proxy`, on the same busy machine (a load of 9 to 14 was read right after it); and `select`.
  By ticket-rules, section 3, a press over 1 s in a run whose `control` passed is a failure and is not repeated until it passes. It is reported here as one. The later run was made once for each Python, after the load had fallen below 4; there the slowest key is 0.62 s.
- `select` expected `timed out` after `Enter` on a finished run whose steps are on the screen. Since this ticket they stay (A4). The scenario now opens a run that is still going, where `timed out` is right as before; `slow_tool.py` shows the finished one.

Not verified: Linux and Windows; other terminals; a proxy on the way; more than ten dashboards at once.
