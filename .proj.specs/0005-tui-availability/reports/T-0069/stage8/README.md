# Stage 8 of T-0069

One wheel, built from `a65ba75`, the last commit with a change of `cantus/`; what came after changes tests, a workflow, texts, records and `probes/`, and the merge of `main` (T-0071, `docs/agents/` and records), none of which is in the package's code. macOS 27.2.1, Apple M1, tmux, 140x40; paths of the machine are replaced.

| File | What it is |
|---|---|
| `run.txt` | the harness, all default scenarios and the four of TLS, Python 3.13.11, httpx 0.29.0: 52 of 52 pass |
| `run-3.10.txt` | the same on Python 3.10.19 with httpx 0.27.0, the lowest: 51 of 52. `cert-missing` fails: this httpx ignores a wrong path in `SSL_CERT_FILE`, as the TUI page says; it fails on `2e2979f` with the same packages too |
| `control-2e2979f.txt` | the TLS scenarios before the change: `tls-usual` passes, the three with the costly exchange fail (keys took up to 0.79 s; now 0.06 s) |
| `tls-*.1.txt` | the judged screens on 3.13 |
| `lag.txt` | `probes/lag.py` with the installed wheel, 3.13 and 3.10: the event loop is never held, at most 0.034 s late; the costly chain of certificates included |
| `leaving.txt` | A3: `probes/leaving_wheel.py`, the installed wheel outside the checkout, `q` and a crash while OpenSSL is at work, 3.13 and 3.10: 20 of 20 clean |
| `plain.txt` | `probes/plain.py`: processor time with a plain `http` server on this computer, before and after |
| `keys.txt` | `keys.py` of T-0056 with `r`: every run, also those without a result |

**`keys.py`, a finding.** In the first run one press of 20 (`5`, 140x40) took just over 1 s, status 1; at 80x24 none. Runs of both builds in turn followed, all in `keys.txt`. At 140x40 on the new build five runs with 100 presses of `5`: that one over 1 s, the next slowest 0.99 s, medians 0.82 to 0.84 s;
on the old build four with 80: none, the slowest 0.94 s, medians 0.82 to 0.83 s. One run gave no result. In the last six runs, in turn, the figures are the same to 0.01 s. To take an answer of 1 MB costs 0.1 ms more of processor time. So the change does not explain it; the margin to 1 s with the slowest answer known was 0.07 s before, and is not larger now.

**Plain `http`:** idle 1.53 to 1.69 % of a core before, 1.55 to 1.66 % after; 60 presses 4.25 to 4.29 s before, 4.12 to 4.29 s after.

Not verified at stage 8: other terminals; a real `https` proxy or tunnel; Windows and Linux. For those two, A3 is shown by `tests/tui/test_leaving.py` in CI, a stage-5 test of the checkout and not of a wheel (ADR-0018).
