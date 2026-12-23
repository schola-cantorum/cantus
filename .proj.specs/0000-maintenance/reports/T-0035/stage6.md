# T-0035 — stage 6 findings and dispositions

Review of the working-tree change on `tickets/T-0035/serve-tests-loopback-base-url` against base
`f375590` (committed and staged layers empty; tracked working-tree diff SHA-1
`975cf02e3d471eb5a826eead62d340732cbf147e`, plus the untracked `tests/serve_helpers.py`,
`reports/T-0035/test-plan.md` and `reports/T-0035/stub_guard_plugin.py`). That snapshot was then
committed unchanged as `7300d26`. Two fresh `harness-reviewer` invocations, one per axis, read the
same packet; neither had a shell, so the measured numbers were checked statically and were produced
by the main session's runs. The snapshot did not drift during the review (diff hash, status and
untracked files compared before reporting). The user approved the dispositions on 2026-12-08.

Dispositions: **fixed** (in the commit that adds this file), **moved** (to the named ticket, raised at
its stage 5; not written into that ticket from this branch, per workflow.md stage 9 "One branch, one
ticket"), **dropped** (with reason). Severity as the reviewer graded it.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | Comments said providers' and TUI clients are absent from the grep because they set their own `base_url`; the pattern never matches them | med | fixed: the Comments give the real reason |
| S-2 | Files that build `serve()` apps without an HTTP client listed incompletely | low | fixed: `test_googlechat_lifecycle.py` and `test_config.py:362,384` added |
| S-3 | Plugin run command used bare `pytest`, not AGENTS.md's invocation | med | fixed: ticket and plugin docstring use `PATH="$PWD/.venv/bin:$PATH" … .venv/bin/python -m pytest` |
| S-4 | G mutation renamed the test instead of deleting it, without a note | low | fixed: redone as approved; noted in test-plan.md |
| S-5 | G row mixed collected and run counts and had no failing check | low | fixed: full-run summary compared by a shell check that exits 1 on a mismatch; 1963 vs 1964 reconciled in the coverage report |
| S-6 | Whether the ticket qualifies for an R row | low | dropped: the user approved the row kinds on 2026-12-08 |
| S-7 | A `.py` evidence file in `reports/` | low | dropped: precedent in `reports/T-0020-colab/` (named in `pyproject.toml`'s ruff ignores) |
| S-8 | `processing` status not visible | low | dropped: no commit was made between claiming and review; the first commit already carries `review` |
| S-9 | Reminder: stage6.md before the PR; mutations rerun after fixes | low | fixed: this file; R green, the plain suite and the G mutation rerun on the final tree |
| S-10 | ~20 new lines over 100 characters | low–med | fixed: only those statements reflowed in `ruff format --line-length 100` style; the files were not format-clean before, so whole-file formatting was avoided |
| S-11 | Leftover odd break in `test_introspection.py` (`.json()[` / `"components"`) | low | fixed: with S-10 |
| S-12 | `base_url=` repeated at every construction; a helper function would centralise it | low–med | dropped: an explicit argument at each call was the approved choice, and the grep in AC1 depends on it |
| S-13 | Literal URL in the subprocess script | low | dropped: the child process runs from `tmp_path` and cannot import `tests/`; the value is the spec's literal |
| S-14 | `serve_helpers.py` docstring omitted the `Host` header | low | fixed; the module name is kept, following `tests/agent_helpers.py` |
| S-15 | Plugin builds JSON by hand and leaves `serve` patched | low | dropped: evidence only; each run is a fresh process |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | Tests with only negative assertions pass against the stub's 403 body, so the R row overstates its proof | low | fixed: the coverage report's Uncovered column names the case (`test_secretstr_does_not_leak_in_repr_json_openapi_or_log`) and leaves it to the grep |
| P-2 | = S-1, S-2 | low | fixed |
| P-3 | = S-13 | low | dropped, as S-13 |
| P-4 | `tests/legacy/test_alias_routes.py:236,261` post `content=b"{not json"` without `Content-Type`; under T-0039 they get 415 without the deprecation headers that line 238 asserts | low | moved: T-0039 rewrites both tests' assertions |
| P-5 | `tests/serve/test_security.py:304-309` reads `/openapi.json` without credentials in bearer mode; after T-0040 it passes vacuously on the 401 body | low | moved: T-0040 adds a status assertion |
| P-6 | = S-4, S-5 | low | fixed |
| P-7 | The stub is not in CI, so nothing stops a new default-host test before T-0037 | low | dropped: T-0037's guard fails such a test when it lands |
| P-8 | `http://test` is not the default host, but was in scope | info | no action: the approved test plan lists it |

## Delta review of the fixes

The fixes change `tests/`, so one fresh `harness-reviewer` read the fix diff alone (from `7300d26` to
the working tree, `tests/` only) on the Standards axis, the axis S-10, S-11 and S-14 came from. It
found every reflowed statement semantically identical and no unrelated line changed.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| D-1 | Docstring says the host is sent as `Host`; it is the host and port, and only when the test sets no `Host` | low | fixed: "unless a test sets its own, send them as the `Host` header (`127.0.0.1:8765`)" |
| D-2 | The 100-column width is not recorded anywhere; the project sets no line length (ruff's default is 88) | low | fixed: recorded here. 100 matches the width these files already kept; adopting a project line length is outside this ticket |

The delta review is one round by rule; D-1's wording fix was not sent to a further round.
