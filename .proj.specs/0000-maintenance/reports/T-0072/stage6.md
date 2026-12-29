# T-0072 stage 6, first round (rows 1 to 8)

2026-12-29, on `e45fb45` against `7246102`: two fresh `harness-reviewer` contexts. Standards: 1 P1, 16 P2; Spec: 1 P1, 10 P2; no P0.
Fixes in `fc2c2ac`, unless a line says otherwise. The second round (rows 9 to 12) gets a review of its own.

| Finding | Axis | Disposition |
|---|---|---|
| P1: the old guards look for `pip-audit`, the step now runs `-m pip_audit`; they saw the install step only | both | fixed: both spellings. The third user of the text, "no audit in test.yml", is served by the same pattern |
| P1: the ticket does not hold the exact edit for the day `pillow` 13.1.0 is out | Spec | written into the ticket's Comments |
| Audit, smoke or memory job could be made harmless with `if`, a `continue-on-error` expression or `\|\| true` | both | fixed, each with a mutation |
| The `mlx` half of a test is left out without a word on a Mac that has `mlx-lm` | both | fixed: the step takes the expected package from the matrix, the test gives it a name that does not exist |
| `packaging` missing would skip the test on `h11` | Standards | fixed: imported, pytest needs it |
| The number 8 stands in four places; the memory step is looked up twice; a test re-reads `on:` | Standards | the number is in the workflow only and compared with the cases in the test file; one helper. `on:`: kept, one test needs the entries and not the names |
| The three-group test is covered by the new one | Standards | kept: it names ADR-0001's reason |
| The whole `continue-on-error` expression is compared; steps are found by their order | Standards | the audit step is found by its content; the expression stays compared, another spelling should be looked at |
| The module's docstring says that only facts of the configuration are tested; a helper's name says too much | Standards | fixed |
| Comments not true: "CI skips it" at the memory tests; "declares a version once it may not fail"; "the Python that readers are told to use"; the source of the limits is T-0053 | both | fixed |
| ADR-0019: parts that nobody decided stand under the user's sixth point; "most new installations"; "costs one test job"; 3.15 without its condition; the Colab pause in the wrong place; what blocks when 3.16 comes; the file's name | both | rewritten: each part names who decided it or says *proposed*; the ADR stays `proposed` |
| ADR-0013 and AGENTS.md do not send a release to ADR-0019 | both | ADR-0019 links ADR-0013. A line in ADR-0013 belongs to the release rules: reported to the coordinating session |
| `docs/agents/README.md` lists the ADRs, 0019 is missing | Spec | added |
| The ticket still says `tests/tui` and `tests/serve`; no criteria for h11, the weekly run and the ADR | Standards | fixed |
| The two scripts beside the plan do not say how to run them; their output is not marked | Standards | fixed; the output is marked *local* |
| `uv build` in `smoke_install.sh` names no interpreter | Spec | dropped: the wheel is pure Python, every later step uses `SMOKE_PYTHON`'s environment |
| How a pull request looks when only 3.15 fails | Spec | part of stage 8 |
| The plan's table has no Scope column | Standards | dropped: seam, intent and boundaries say it; the plan is settled |
| `OPEN-QUESTIONS.md:570` says that matrix and audit stop at 3.12 | Standards | not changed here: a dated note under OQ of the codemod; reported |
| The ticket went from `todo` to `review` without `processing` | Standards | true, not repaired afterwards |

**Review of the fixes** (`fc2c2ac`; one fresh context): no P0, 1 P1, 7 P2, all fixed in the commit after it: ADR-0019 still held rules without a source (the
Colab pause, "everything between"), now *proposed*, and said that the recommendation "stays" at a version the pages do not name yet; `-I` does
not reach the pip that pip-audit starts, so `PYTHONSAFEPATH` is set as well; three of the ticket's steps for pillow could not be followed
to the letter; the module's docstring counted wrongly; the case "acknowledged" passed without the acknowledgement being handed on.

**Second review of the fixes** (`0ddac8c`): no P0, no P1, 4 P2, all fixed: one more of the ticket's steps; no test for `PYTHONSAFEPATH`; `-I` for the step that
upgrades pip; the duties under Enforcement in ADR-0019 are *proposed*.

**Third review of the fixes** (`6ff1306`): no P0, no P1, 2 P2. ADR-0019's mark now names both duties (wording only, not reviewed again). Dropped: the test
sees calls of the form `"$AUDITED_PYTHON" -…` only; there is no other form today, and the reviewers of a workflow change read the step.

**After the first run in CI** (`2b33348`, uv's Python for the memory job; one fresh context, Spec and security): no P0, no P1, 3 P2, 2 LOW. "It is the build and not the
version" and "as in the install pages" said more than was shown: reworded. The mutation record was from before the change: run again. The two LOW:
`security-T-0072.md`, U1 and U2.
Their fixes (`4457be6`) were read once more: no P0, no P1, 2 P2, both wording ("both controls", a reason beside `enable-cache`); not reviewed again.

# Second round (rows 9 to 12)

2026-12-29, on `4b06236` against `879b4a5`: two fresh `harness-reviewer` contexts, one on Spec with the prose, one on Standards with the candidate pass of stage 7. No P0; 3 P1, 19 P2. Fixes in the commit after it.

| Finding | Disposition |
|---|---|
| P1: the mutation record of rows 10 and 11 is void, its control fails | had been seen; run again in a copy that is a Git repository, control passes |
| P1: ADR-0019 does not say whether the user was told of the rare crash | they were, in the same message; the sentence is quoted now |
| P1: the README sends readers first to the pages of the tag `v0.7.2`, which give the old advice until the next release | kept: the links name the released version on purpose (a test holds them); named to the user with the merge |
| ADR-0019: `accepted` claims too much; one reading is not marked; an outdated condition; nobody accepted has the duty to check; the only ADR with Chinese | fixed: sources named, the reading marked as this file's, English beside the user's words |
| The requirement line speaks of `uv` before it is introduced; "3.10 or newer works" beside "`runtime` does not install on 3.15"; no word on v0.8.0 | order changed; the CHANGELOG names the exception and v0.8.0. The pages do not name v0.8.0: it is a plan, and the CHANGELOG is where it is announced |
| `llms.txt` still says `uv venv` | fixed |
| `pyproject.toml` tells readers on 3.13 to "upgrade" to 3.12 for `openhands` | fixed |
| Test names, docstring and messages say more or less than the tests do | fixed |
| The classifiers are read in two test modules; the order of the commands is tested twice for seven pages | dropped: one line each, and the READMEs are not in the older test |
| `cantus/__main__.py` in the path filter is not run there | kept, reason in the ticket |
| A page could name 3.12 as a way out when 3.13 cannot be downloaded | dropped: a second command for a rare case makes the first step longer |
| No coverage report and no record of stage 8 for this round | written |

**Review of these fixes** (`c68cde7`; one fresh context): no P0, 1 P1, 4 P2, all fixed: the CHANGELOG could be read as if `runtime` worked nowhere, and left out `openhands`; the
maintainer's duty had no source; the ADR did not say that the user's words were relayed; "can stay as it is" had no limit in time; a colon in `llms.txt` stood in the wrong place.

**Second review of these fixes** (`add7a18`): no P0, no P1, 2 P2. ADR-0019's list of sources now names the maintainer's duty (not reviewed again: no shipped text on behaviour).
Dropped: the CHANGELOG could also say that `pip` on 3.14 gives `runtime` an `outlines` that cannot be imported; cantus never imports it, 3.14 is not declared, and the ADR says it.

# The coordinating session's check of the first round (`f580c48`)

2026-12-29, a reader and a refuter. No high finding. What held, all taken in:

| Point | Disposition |
|---|---|
| The CHANGELOG and `pyproject.toml` say that an old `h11` always stayed; with `pip` and no `httpcore` it became 0.16.0 | "may": it stayed with `uv`, and with `httpcore` already there |
| ADR-0019 leaves out the lower bound that the user's fifth point asks for | added, with its reason |
| The user's third point, the asyncio warning, is met in part only, and the pull request does not say so | said there: the mechanism is shown, the warning itself was not caught again, and that our test servers cause it is an inference |
| Six changes that the guards let through: a cap such as `fastapi<0.170` on the install line; `python3.12 -m pip`; `PYTEST_ADDOPTS`; `langchain,dspy` out of both `main` audits; one more `--ignore-vuln` in the shared list; the `leaving` job fixed to 3.12 | each has an assertion and a mutation now |
| T-0093 has no ticket file on `main`, and T-0082 names it | its file comes with this pull request |

**Review of these fixes** (`da18e9c`; one fresh context): no P0, no P1, 6 P2, all fixed: `outlines` has a bound today, too low a one; `--ignore-vuln=ID` and a quoted ID were not seen; the `leaving` test did
not look at the job's name, an `exclude` or a second line; any `env` was refused, without a hint; T-0093 mixed the runs that a release starts with those started by hand.

**Second review of these fixes** (`eb0e2b1`): no P0, no P1, 1 P2, moved to T-0093, which changes the same test file: the test of the `leaving` job does not look at `runs-on`, `if` and
`continue-on-error`, as that of the smoke does.
