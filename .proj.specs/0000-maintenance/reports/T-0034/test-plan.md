# T-0034 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0034-ci-lower-bound-job.md` (lightweight path; stage 7 runs, because a workflow and dependency bounds change).
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** Four members approved `f9b45ed` with changes, one as it stood; choice A: **A1**, 5 to 0. The
four changes are worked in and marked "settlement". Record: `.proj.specs/_reports/committee-2026-12-29-t-0093-t-0034/`, lands with T-0093.

**Who settles it.** The committee of five models, by the user's words of 2026-12-29: question 「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）
的測試計畫嗎？」, answer 「啟動，由委員會審定」; since T-0079 for all tickets until work on epic 0003 is taken up again (`docs/agents/workflow.md`, "The committee"). The brief to
the author named the ticket and three low points left from T-0072's check, taken in below. The user has not read this plan.

## Measured before the plan (2026-12-29, on `1f4b82a`, macOS arm64)

`uv pip install --resolution lowest-direct -e ".[dev,serve,providers,tui,huggingface]"`, the extras of the test job.

| Fact | |
|---|---|
| Python 3.10 installs, 80 packages, among them FastAPI 0.115.0, uvicorn 0.30.0, pydantic 2.7.0, httpx 0.27.0, websockets 13.0, textual 8.0.0, openai 1.50.0, pytest 7.0.0 | the whole suite: 5155 passed, 3 failed |
| Python 3.12 and 3.13 do not install: `pyyaml` 6.0 (extra `dev`) has wheels to 3.11 only and does not build | with `pyyaml>=6.0.2` 3.12 installs; 3.13 then stops at `pydantic-core` 2.18.1 (pydantic 2.7.0), which does not build there |
| **`websockets` 13.0 to 14.0: the Discord bot takes over 20 s to end after Ctrl-C;** from 14.1 on about a second | `test_channel_pages.py::test_ctrl_c_ends_the_bot[discord]`. `google-genai` allows `websockets<15`, so 14.1 fits it; with `all` and `serve` 14.2 is chosen today |
| **`uvicorn` 0.30.0 to 0.30.2: `cantus serve` ends with the status of the signal (-2) after Ctrl-C;** from 0.30.3 on with 0 | `test_signal_handling.py` |
| FastAPI 0.115.0 to 0.136.0: a relayed request without a credential to a route of an included router gets 401; from 0.137.0 on 400. Both refuse | `test_host_check.py::…where_the_route_lookup_is_blind[/included]`; `_guard.py` says "on current FastAPI" |
| Python 3.14, macOS arm64, pip 26.3.1: `pip install "cantus-agent[runtime]==0.7.2"` fails, `outlines_core` does not build. Only with wheels alone does pip fall back to the `outlines` of 2024 | run again for this plan; found by the coordinating session |

With the three bounds of Design 4 raised, on 3.10, `tests/cli` and `test_channel_pages.py` pass, and of `tests/serve` only the FastAPI case is left.

The lines on `websockets` and `uvicorn` are what a user meets who has old packages: `cantus-agent[serve]` accepts them, so an upgrade of cantus leaves them in place.

## Design

1. **A job `lowest` in `test.yml`:** Python 3.10 on Linux, `uv pip install --resolution lowest-direct`, then the whole suite. It runs on pull requests, on `main` and in the weekly run, and blocks.
   One Python is enough: a lower bound is about packages, and 3.10 is the oldest one that is declared. On 3.13 the lowest set cannot be installed at all, because old packages have no build for
   it; nobody gets that set by accident, since installers take the newest. When v0.8.0 raises the minimum, the job follows it (a test ties it to
   `requires-python`).
2. The step prints the versions that were installed; a test holds that the option `lowest-direct` is there. *Settlement:* a script, `scripts/lowest_versions.py`, compares what is installed with the bounds
   in `pyproject.toml`. A direct dependency that another package lifts above its bound has to stand in a list with its reason; any other difference fails the job. The same script imports
   the package of every requirement with the interpreter that runs pytest, before pytest: the suite skips a module whose import fails, and would be green.
3. *Settlement:* **the core alone.** `pydantic>=2.0` is the only dependency without an extra, and the job above has 2.7.0. A second small environment without extras gets the lowest version; the
   job fails unless `pydantic` is the bound, then imports cantus and runs a tool through an agent.
4. **Bounds that are too low are raised:** `websockets>=14.1` and `uvicorn>=0.30.3` in `serve`, `pyyaml>=6.0.2` in `dev`. FastAPI: choice A.
5. **What does not run:** `runtime`, `memory`, `mcp`, `langchain`, `dspy`, `openhands`, `mlx`. The suite uses stand-ins for them, so a job would only show that they install. Named in the
   ticket, not done.
6. **Three low points from T-0072:** ADR-0019 and `CHANGELOG.md` [Unreleased] and `llms.txt` say what really happens with `runtime` on 3.14 (a plain `pip install` fails; `uv` is not concerned) and
   on 3.15; the README says it at the `runtime` command; `llms.txt` gets a test for its advice on Python.

## The choice (settled: A1)

**A. FastAPI below 0.137.0 gives another status in one refusal.**

| | Option | For | Against |
|---|---|---|---|
| A1 | the test takes 401 or 400, whichever the installed FastAPI leads to, and holds that the request is refused and the tool not run | nothing changes for users; the bound stays wide; as T-0084 did for `HEAD` | the status differs with the version, as it does today |
| A2 | `fastapi>=0.137` | one behaviour | FastAPI 0.137 is recent; it forces an upgrade on everybody for a status code; harder beside other packages |

Recommendation: **A1.**

## Rows

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | `test.yml`, job `lowest` | It installs with `--resolution lowest-direct` the same extras as the test job, on the lowest Python of `requires-python`, and runs `pytest` without a selection | the job runs on pull requests and `main` | *settlement:* the comparison with the bounds, the imports and the core alone are steps before pytest, none conditional; word for word, as for the test job; no `if`, no `continue-on-error`; the environment that is filled is the one that runs; mutations: the option taken out; an extra taken out; Python 3.13; `\|\| true`; another interpreter for pytest; each of the three new steps taken out |
| 1b | R | `scripts/lowest_versions.py` | *Settlement:* it fails when a direct dependency is not at its bound and not in the list, when one in the list is at its bound after all, when a package is missing and when an import fails | the bounds are really tested | on made-up metadata; the list names each lifted package with what lifts it; without a bound a requirement is reported too |
| 2 | R | the job, for real | It fails when a declared bound does not work | "fails when a declared lower bound does not work" | shown once in CI: the job on a commit **before** the bounds are raised is red with the failures above, and green after |
| 3 | R | `pyproject.toml` | `serve` asks for `websockets` 14.1 and `uvicorn` 0.30.3, `dev` for `pyyaml` 6.0.2 | the bounds | the version below is refused, the bound itself taken, today's newest taken; the entry for `google` still resolves with `serve` (`uv pip compile`, in stage 8) |
| 4 | R | `cantus serve` | *Settlement:* only `/included` is widened: 401 below FastAPI 0.137.0, from it on 400 with the guard's own answer; `/extra-param` stays 400 with that answer. Without or with a wrong credential neither route's function runs; with the right one both serve | the suite passes on the lowest FastAPI | the installed version decides, never "400 or 401"; mutation: the guard lets it through; the route's credential check taken out |
| 5 | R | `llms.txt` | It recommends 3.13, says that 3.10 or newer works, and says on which versions `runtime` does not install | T-0072's points | the same words as the README's advice; mutations: 3.12 recommended; the sentence on `runtime` taken out |
| 6 | P | prose | ADR-0019, `CHANGELOG.md`, README (both languages), `llms.txt`: true and the same about `runtime` on 3.14 and 3.15; the CHANGELOG says what the raised bounds repair | T-0072's points | judged at stage 6 |

## Found by the red run, after the settlement

Run 52475245113 on `db66328` failed in six tests, three more than the plan foresaw, and then broke off. The committee has not seen this section; the coordinating session asked for the causes and their repair.

| What failed | Cause, shown by | Repair |
|---|---|---|
| Discord's Ctrl-C; `cantus serve` after Ctrl-C (status -2); `/included` | as measured before the plan | rows 3 and 4 |
| `test_bounds.py::test_the_worst_graphs_and_traces_take_less_than_a_second` | `pytest-cov` before 7.0 also measures the interpreters that a test starts. Same environment: under a second with `--no-cov`, over it with 4.0.0, 5.0.0 and 6.3.0, under it with 7.0.0. The limit stays | `pytest-cov>=7.0` in `dev`; one more case in row 3 |
| the end of the run: "Can't combine statement coverage data with branch data", status 3. The job would have been red without a failing test | the same: such an interpreter in another folder does not find cantus's coverage settings | the same |
| two tests of `test_nvidia_adapter.py` | the order. `tests/test_factory.py` took the real `providers.openai` out of `sys.modules`, and its class was made a second time. pytest 7.0.0 runs that file before `tests/providers`, today's after it; in that order they fail with today's packages too | row 7 |

| # | Kind | Seam | Test intent | Criterion | Boundary conditions |
|---|---|---|---|---|---|
| 7 | R | `tests/test_factory.py` | after a fake provider module the real one is back | the suite does not depend on its order | red first: `test_factory.py` before `test_nvidia_adapter.py`, both packages sets; mutation: not put back |

The run with the bounds (52482394317 on `8c0ad6c`) had one failure in 5525 tests: `test_no_secret.py::test_no_result_shows_a_secret[asyncio-bearer]`, `ConnectTimeout` in place of `timed out`; its twin with `api-key` passed, and both had passed on `db66328`. The test waits 0.3 s for
"sent, and no answer". Measured, 40 requests each, from the call to the request at the server: 5 ms in the median and at most 19 to 55 ms, with the lowest packages (3.10) and with today's (3.13, 3.15). So it is not the packages; the runner stood still for 0.3 s (inferred). The wait is now 1 s; what the test asserts is the same.

With #146 merged in, six cases of `test_real_sdks.py::test_a_finish_reason_that_the_sdk_does_not_know_is_an_error` failed on the lowest versions: with pydantic 2.7 (0.7.0 of google-genai, Python 3.10) an unknown reason raises the enum's `ValueError`,
from pydantic 2.8 on a `ValidationError`, which is a `ValueError`. `chat()` raises in both. The test takes `ValueError` with the name of the reason in it.

**`pydantic>=2.0` was too low for the providers** (coordinating session, on `d7c681d`, which was green). `import google.genai` fails on pydantic 2.0 to 2.0.2 and works from 2.0.3 on; openai, anthropic and groq import on all of them.
The job did not show it: `serve` lifts pydantic to 2.7.0 (only pydantic-settings asks for that; the reason in LIFTED was wrong), and `--core` had no extra. Now the small environment gets `[providers]` after the core run, and `--core providers` imports them
with nothing let off. That was red with the old bound (`google-genai 0.7.0 cannot be imported: PydanticSchemaGenerationError`, status 1), and is green with `pydantic>=2.0.3`. Locally, with the job's own commands; not shown in CI.

**`openai>=1.50` and `groq>=0.11` were too low** (the reviewer of the pydantic fix, by reading; then run). Both hand `proxies` to httpx, which 0.28 took out: with httpx 0.29.0 `OpenAI(...)` and `Groq(...)` end in a `TypeError`, up to openai 1.55.2 and groq 0.12.0; from 1.55.3
and 0.13.0 on they work. anthropic 0.40.0 and google-genai 0.7.0 do. The big environment did not show it, because its httpx is 0.27.0. In the small one httpx is the newest, so the script now also makes each provider's client (it sends nothing): red with the old bounds, both named; green with `openai>=1.55.3` and `groq>=0.13`.

`google-genai>=0.3` is a bound that nobody gets: upstream has withdrawn (yanked) everything before 0.7.0 (PyPI, 2026-12-29). The first version of the job let it pass through the list of lifted packages; now the
bound is `>=0.7` (stage 6), with a case in row 3. Row 1b also stops at two different bounds for one package, at a marker that it cannot judge, and at an extra that does not exist.

## Stage 8

- CI: the job red on the commit before the bounds, green after; its log names the versions.
- From the built wheel, on macOS: an environment that holds `websockets` 13.0 and `uvicorn` 0.30.0 gets the new ones with `cantus-agent[serve]`, with `uv` and with `pip`. The Discord page's bot against the fake platform
  and `cantus serve` end within a few seconds after Ctrl-C, with status 0 for `cantus serve`; before, the first takes over 20 s and the second ends with -2.
- *Settlement:* the core tests in an environment with `dev` only and `pydantic` 2.0, once.
- `cantus-agent[all,serve]` and `[google,serve]` resolve for Linux, Windows and macOS on 3.10 and 3.13.
- `runtime` on 3.14 with `uv` and with `pip`, before the sentences about it are written.

## Costs and risks to name when the merge is asked for

- One more job of about 11 to 15 minutes in each run, beside the others.
- `pydantic>=2.0.3` concerns everybody who installs cantus: a project that holds 2.0 to 2.0.2 cannot take the new version, whatever the extra. `openai`, `groq` and `google-genai` rise as well for those who have old ones.
- `cantus-agent[all]` includes `dev`, so whoever installs it with an old `pytest-cov` or `pyyaml` gets newer ones.
- An upgrade of `cantus-agent[serve]` brings newer `websockets` and `uvicorn` to old environments; a project that holds `websockets` below 14.1 for another package cannot install the new version beside it.
- The job is red when an old version vanishes from PyPI or stops building; then a bound is raised.
- It tests the lowest versions together, the lowest providers beside the newest httpx, and the newest together. Not tested: versions between, and an old package of `serve`, `tui`, `huggingface` or `dev` beside the newest of a package that it does not cap (known, read and not run: respx 0.21 of `dev` with httpx 0.28 or newer, which concerns the tests of developers only).

## Coverage report

| Rows | Tests | Measured coverage | Uncovered, and why |
|---|---|---|---|
| 1, 1b | `test_guardrail_config.py::test_the_suite_also_runs_on_the_lowest_declared_versions`, `test_lowest_versions.py` | 15 and 13 mutations, all caught (`mutations.txt`) | that GitHub runs the job as written: the runs in CI |
| 2 | the job itself | red on `db66328`, run 52475245113; with the bounds one failure that is not the packages', run 52482394317; green: the run on the pull request's last commit, named there | a bound that is too low for something no test uses |
| 3 | `test_distribution_config.py::test_a_bound_starts_where_the_package_works` | 8 mutations, all caught | that the newest is taken: stage 8, items 1 and 3 |
| 4 | `test_host_check.py`, on FastAPI 0.115.0 and 0.170.1 | 4 mutations, all caught | versions between; the change at 0.137.0 was measured before the plan |
| 5 | `test_quickstart_environment.py::test_llms_txt_gives_the_same_advice` | 2 mutations, all caught | |
| 6 | - | stage 6 | |
| 7 | `test_factory.py::test_the_real_module_is_back_after_a_fake_one` | 1 mutation on both package sets, caught | other files that change `sys.modules` |
