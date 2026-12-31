# T-0037 — stage 6 findings and dispositions

Review of the working-tree change on `tickets/T-0037/remote-requests-need-auth` against base
`origin/main` `03efa53` (HEAD `622794c` holding the relay-probe records and the approved test plan;
tracked working-tree diff SHA-256
`a8949de534a145808dd17ff799a9ef42130d7e50dbe6c32dcb7d1a5e8b3ca1d2`, plus the untracked
`cantus/serve/_guard.py` and five test files). That snapshot was committed unchanged as `32109fd`.
Two fresh `harness-reviewer` invocations, one per axis, read the same packet; stage 7 ran on the
same snapshot (`review/security-T-0037.md`). No reviewer had a shell: measured numbers come from the
main session's runs. The snapshot did not drift during the review. The user approved the
dispositions on 2026-12-10, including two additions to the D2 contract (P-2, P-9/C-6).

Dispositions: **fixed** (in the commit that adds this file), **moved** (to the named ticket),
**dropped** (with reason). Severity as the reviewer graded it.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | zh-tw page said the refusal message's first sentence asks for auth; English and the message differ | med | fixed: both say auth first, then the opt-out |
| S-2 | Docs said settings changed after build "can only make the server stricter"; turning `auth_mode` off loosens local requests | med | fixed: the page now says only that turning auth off or setting the opt-out later does not let remote requests in |
| S-3 | `serve.md:309`, `:103` and the `app.py` comment made false by this ticket | med | fixed |
| S-4 | The P row asks the page to state the remote-by-header `Host` rule (H2), which does not exist yet | med | moved: T-0038 (and T-0039 for `Origin`) document it; noted in test-plan.md |
| S-5 | Coverage report claimed "final tree" but some numbers were not | med | fixed: everything rerun on the final tree and the report rewritten |
| S-6 | `mutations.log` lacked test ids and diffs; M3 differed from the named mutations without a note | low–med | fixed: the log (now committed) holds diffs, selections and failing ids; test-plan.md notes M3. Remaining: some mutations fail by an exception rather than an assertion line (M9, M10, M12, M13, M15) |
| S-7 | `serve()` docstring lacked the new `ValueError` | med | fixed |
| S-8 | Implementation stricter than D3's wording; `remote_by_header` missing | low | fixed: function added; test-plan.md notes the stricter rule |
| S-9 | Contract list missed the guard's placement and the import error message | low | fixed |
| S-10 | The R row names `tui.md`, the quote scan did not | low | fixed: two `tui.md` quotes added |
| S-11 | TUI, WebSocket and "warns once" statements incomplete | low | fixed |
| S-12 | Channel pages' reason sentence invited "none is safe" | low | fixed: bearer auth protects the tools; the 403 is a safety net |
| S-13 | Colab sentence precedes its stage-8 row | low | fixed after stage 8: the user chose not to run the Colab row, so the sentence was removed (a later commit, with its own delta review below) |
| S-14 | Ticket's zh-TW section stale | low | fixed |
| S-15, S-16, S-17 | `_guard.py`, `_aliases.py`, `app.py` style against the neighbouring modules | low | fixed: docstrings, typed ASGI aliases defined once in `_guard.py`, top-level import, module logger, merged conditions |
| S-18 | Test conventions (local imports, a test name, `--help` spawned differently) | low | fixed in part: `importorskip` with `# noqa: E402` kept, as `tests/cli` and `tests/legacy` do |
| S-19 | Two tests asserted only 403; an unplanned case | low | fixed: bodies asserted; the extra cases noted in test-plan.md |
| S-20 | "Tool" vs "tool"; mixed 伺服器/server | low | dropped: the pages already use lower-case "tool" and both zh words |
| S-21 | The committed Colab notebook printed raw records (cookie with the proxy token); README said four relays | low | fixed: the last cell redacts; README corrected |
| S-22 | CLI filter tied to the warning's wording | low | fixed: the CLI imports the text; it now prints the warning itself |
| S-23, S-24 | Duplicated type alias and conditions; a pass-through test helper | low | fixed |
| S-25 | `_aliases.py` now also installs the guard | low | dropped: the approved placement (D3) |
| S-26 | IPv4-mapped branch not observable | low | dropped: D3 asks for the explicit handling; docstring no longer claims older releases differ |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | Built with auth and the opt-out, then auth turned off: remote requests ran Tools without a credential | med | fixed: with auth attached at build the gate depends only on auth still being on; test and mutation M16 |
| P-2 | Missing/duplicate header values not fixed in D2 | med | fixed: `<missing>`, `<duplicate:N>` + first value (`header_log_value`), approved by the user |
| P-3 | K2-F4/R2-F4 reading and docs not recorded | med | fixed in the ticket's readings; docs moved to T-0038 (S-4) |
| P-4 | Nothing left for T-0038's H2 rule | med | fixed in part: `remote_by_header`; the per-route "no credential" data is T-0038's design |
| P-5 | Unix socket classification depends on the ASGI server | low–med | fixed: the page says to turn auth on for a Unix socket |
| P-6 | `root_path` removed by string prefix | low | fixed to match Starlette; no observable effect on the exemption (a mutation removing it fails no test), stated in the coverage report |
| P-7 | D3 vs code on a cleared opt-out; no test | low | fixed: test added; noted |
| P-8, P-10, P-11, P-13 | Thin test boundaries (200/201, 21-letter method, 1008 record, relay WebSocket, Telegram/Discord bad signatures, CLI assertions) | low | fixed: cases added; P-11's assertion is stated as documenting, not detecting |
| P-9 | Cut could split an escape; U+2028 and bidi controls unescaped | low | fixed, approved by the user: Zl, Zp, Cf escaped; the cut keeps whole escapes |
| P-12 | = S-10 | low | fixed |
| P-14 | CLI opt-out warning depended on logging | low | fixed: the CLI prints it on stderr; mutation M18 |
| P-15–P-18 | = S-1, S-11, S-3, S-7 | low | fixed |
| P-19 | Help text and doubled `cantus.serve:` prefix | low | fixed |
| P-20–P-22, P-26 | Contract list, mutation evidence, report header, log-advice handover | low | fixed in the records |
| P-23 | = S-13 | low | fixed, as S-13 |
| P-24 | Old migration guide, quickstart flag lists, Settings table | low | moved: T-0042 (listed in the ticket's contract list); the historic guide is not edited |
| P-25 | Empty `server` treated as no address; `extensions: None` raised | low | fixed: malformed addresses are remote (`address="invalid"`) |

## Delta review of the fixes

The fixes change shipped files, so three fresh `harness-reviewer` invocations, one per axis the
findings came from, read the fix diff alone (`32109fd` to the working tree; `cantus/`, `tests/`,
`docs/`; SHA-256 `cec8329728cf9b0b82d4b12bac50abe2701d4fbe10c86ad557d54094187e35a2`). None found a
high or medium defect; each fix was judged to resolve its finding, and the gate's truth table was
checked cell by cell.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| DS-1 | The introspection `UserWarning` still says "anyone who can reach this server" | low | dropped: existing runtime text, asserted by existing tests; the page and comment carry the correction |
| DS-2 | "keeps working unchanged on loopback" ignores relays | low | fixed |
| DS-3, DP-4 | 403 through Cloudflare Tunnel stated without the opt-out exception | low | fixed |
| DS-4 | zh-tw "最後一道防線" vs the page's "second line of defense" | low | fixed: "多一層保險" |
| DS-5, DP-5, DC-1 | "With auth on, the opt-out has no effect" and "only stricter" too broad | low | fixed: "when `serve()` builds the app with auth on"; the general sentence removed. `require_auth` accepting an empty expected secret after settings are mutated is older behaviour, not changed here |
| DS-6, DP-16e | `OPT_OUT_WARNING` lost its underscore | low | dropped: not in `__all__`; `cli.py` reads it across modules |
| DS-7 | P-19, P-10, P-13 fixes lacked an approval record | low | recorded above; the user approved the proposed dispositions as a whole |
| DS-8 | Some mutations fail by an exception | low | dropped: each log entry names the failing tests |
| DS-9, DP-11 | `importorskip` pattern | low | dropped (S-18) |
| DS-10, DS-11 | Duplicated filter; a misnamed sentinel | low | fixed |
| DS-12, DP-12 | `_connection_address` docstring wider than the code | low | fixed |
| DS-13, DP-7 | The boundary test does not prove the P-6 fix | info | stated in the coverage report |
| DP-1, DC-3 | A header whose value is literally `<missing>` looks absent | low | moved: T-0038, the first ticket to log a header value, decides (the format is the user-approved D2 addition) |
| DP-2 | `header_log_value` needed a lower-case name | low | fixed |
| DP-3 | The "logging turned down" case did not turn it down | low | fixed: `logging.disable` |
| DP-6, DC-2 | Under the CLI the opt-out is not logged | low | fixed in the page |
| DP-8 | No test for U+2029 or an astral format character | low | fixed |
| DP-9, DC-4 | Unicode version differences; other invisible characters | low | dropped: outside the approved Zl/Zp/Cf set |
| DP-10 | The CLI repeats `serve()`'s warning condition | low | dropped: two lines; the opt-out tests cover both sides |
| DP-13 | M18's name | low | fixed |
| DP-14 | The `Origin` half of the P row | low | noted in test-plan.md |
| DP-15 | `serve.md:109` "Backward compatibility" | low | moved: T-0042 |
| DP-16a–d | Small additions beyond the listed dispositions (docstring, one-element address, `\U` form, `ssh -R`/`socat` named in the page) | low | kept: all fail-closed or advisory; recorded in test-plan.md |
| DC-5, DC-6 | `app_path` edge with a prefix-like `root_path`; no test that the log filter is removed | info | dropped |

The delta review is one round by rule. The fixes made after it (the rows above marked fixed) were
not sent to a further round; all checks and all 18 mutations were rerun after them.

## Delta review of the Colab sentence's removal (after stage 8)

The user chose on 2026-12-10 not to run the stage-8 Colab row, so the page's claim that Colab
port-proxy requests count as remote was removed (S-13, P-23; `docs/site/protocols/serve.md` and its
zh-tw mirror, two lines each). One fresh `harness-reviewer` read that diff alone (`bb6b402` to the
working tree, `docs/` only) on the Standards axis. No statement that Colab or Codespaces requests
are remote or get 403 remains; the two languages agree.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| E-1 | `serve.md:103` (written at stage 6) says requests "through a relay" are refused, which read with line 110 includes Colab and contradicts line 181 | low | fixed: "through a relay that marks what it forwards" |
| E-2 | "not verified against a running server" is wrong: the relay probe ran an echo server behind the Colab proxy | low | fixed: "against a cantus server" |
| E-3 | "Other relays … not verified" sat beside firm statements about nginx, `ssh -R`, `socat` | low | fixed: what is unverified is whether their requests are refused |

One round by rule; these three wording fixes were not sent to a further round. No file under
`cantus/` changed after `bb6b402`, so the stage-8 runs stand.

> **Note (2026-12-23, epic 0002 close-out):** `mutations.log` was not committed with this ticket (`.gitignore` excludes `*.log`). The same file
> is `mutations.txt` in this folder since #106.
