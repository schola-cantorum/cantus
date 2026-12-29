# T-0072 test plan

Ticket: `.proj.tickets/0000-maintenance/T-0072-python-versions-and-package-drift-in-ci.md` (lightweight path; stage 7 runs).
Status: **settled on 2026-12-29 by the committee that the user named; the user has not read it.** Second version (`602d968`): two members
approved it as it stood, three with changes; the five changes are worked in and marked "settlement". Record:
`.proj.specs/_reports/committee-2026-12-29-test-plans/`, lands with T-0084. The first version and its eight changes:
`.proj.specs/_reports/committee-2026-12-29-t-0072/`. `HEAD` went to T-0084, which lands first; only 3.13 is declared.

**Who settles it.** The user gave the approval of the test plans to the committee of five models. Question, 2026-12-29:
「要啟動這四個 session，並讓委員會審定 epic 0003 之前各票（包括 T-0084 和 T-0072）的測試計畫嗎？」 Answer: 「啟動，由委員會審定」.
Relayed by the coordinating session; it holds for the tickets before epic 0003. The user has not read this plan. The same committee
asked for changes to the first version, which are worked in here; the user named it after that.
What stays with the user (workflow.md, stage 5): the merge, and whether the install pages change now or after the term.

## Measured before the plan (2026-12-29, `2580608`, macOS arm64)

| Fact | Evidence |
|---|---|
| The suite of `main` fails on Python 3.12 to 3.15 since FastAPI 0.170.0: **T-0084**, on which this ticket is blocked | that ticket |
| The CI set resolves to the same 86 packages on 3.13, 3.14 and 3.15 | `uv pip freeze`, three environments |
| 3.15.3: everything passes but T-0084's two tests. 3.13.11: the same. 3.14.3: only the alias and signal tests were run | whole suite in parts, without coverage. `test_signal_handling.py` failed while several suites ran at once (in one of these cases they shared its fixed port); alone it passes on 3.13, 3.14 and 3.15 |
| Audit: group `main` resolves to the same 158 packages on 3.12 and 3.13, with no advisory beyond the acknowledged ones. `openhands` is empty on 3.13 (its marker) | `uv pip compile` for Linux, `pip-audit` on that list. |
| `mlx` resolves on 3.13 for macOS 14 and 15 (40 packages, the same as on 3.12), no advisory | `uv pip compile` with `MACOSX_DEPLOYMENT_TARGET`, `pip-audit`. For macOS 13 it does not resolve on any Python |
| An environment that holds `h11` 0.14.0 keeps it when `cantus-agent[serve]==0.7.2` is added | `uv pip list` afterwards |
| `uv venv --python 3.13` downloads 3.13 when uv knows none | with an empty uv Python folder |
| `runtime` on 3.15, wheels only: resolves to `outlines` 0.0.41 of 2024 | `uv pip compile`; the ticket has the failing build |
| `pillow` 13.0.0 is still the newest; upstream's milestone 13.1.0 is due 2027-01-02 with one issue open | PyPI, GitHub |
| `main` has no branch protection and no ruleset | GitHub API: "does not block" can only be the workflow's own result |

**The asyncio warning on 3.13** (point 3 of the user's decision of 2026-12-26).

- *Mechanism, shown.* Since 3.13 `asyncio.Server` keeps its connections in a `WeakSet`. When two connections that nobody closed are
  collected together after the server closed, the `__del__` of each finds the set empty and wakes the waiters; the second time there
  are none: `TypeError: 'NoneType' object is not iterable`, printed and not raised. `asyncio-server-warning.py` (beside this file) shows it every
  time on 3.13.11, 3.14.3 and 3.15.3 with two connections. The controls show none: one connection, and 3.12.12, which counts instead.
- *Stack.* `_SelectorTransport.__del__`, `Server._detach` (`base_events.py:303`), `Server._wakeup` (`:308`, `for waiter in waiters`), as the
  committee's `facts.md`, T7, read it from the log of 2026-12-26. That log was not kept.
- *Relation to our tests.* `unclosed_transports.py` (a pytest plugin, beside this file) names each connection that is collected unclosed. In
  `tests/tui/test_no_secret.py` they all come from tests that make a request fail on purpose inside the library and end the event loop
  without closing the client. In some of them the test's own TLS server is left with two such connections after it closed: the
  condition above. **The warning itself did not come back** in 19 runs (their output is *local*, on `2580608`) of that file (7 on 3.13.11, 12 on 3.13.14), so its stack was not caught
  again, and the last step, that these two are the ones, is an inference.
- *Shipped code.* The warning needs an `asyncio.Server`. `cantus tui` starts none; `cantus serve` leaves its server to uvicorn, where the message
  would be noise at the end and no failure (inferred). It is no reason against recommending 3.13.
- Upstream knows the race (python/cpython 109564, closed); a report of this form was not found.

## Design

1. **`test.yml`**: matrix 3.10 to 3.15; `continue-on-error` for 3.15 only, on the job. **The weekly run is a `schedule` (and
   `workflow_dispatch`) on this same workflow, not a second one.** It installs without a lock, so every run already takes the
   newest versions. That runs the whole suite and not only `tests/tui` and `tests/serve`, as the ticket says: the change
   in FastAPI broke a test in `tests/legacy`, which the narrower run would have missed. (One member of the committee wanted the narrower run; four accepted this.)
2. **A macOS job in `test.yml`** for the memory tests, on 3.10 (their docstring asks for it) and 3.13. `pytest -k` ends with
   status 5 when it selects nothing. *Changed on 2026-12-29, agreed by the coordinating session as an application of row 5:* uv installs the Python of this job,
   not setup-python. The first run (52440877424, job "memory tests of the TUI on macOS, Python 3.10", commit `c983671`) was red because both controls failed: they kept 45
   and 25 MB, not over 100. setup-python has 3.10.11 there, in python.org's build. uv's builds of 3.10.11, 3.10.19 and 3.10.20 keep 657 to 698 MB on macOS
   27.2.1, arm64, on another Mac. So it is not the version; that it is the build is likely, since 3.13 of setup-python showed the effect on the same runner image. Why was
   not looked into. uv's builds are what `uv venv` downloads for a reader who has no fitting Python.
3. **`cross-platform-install.yml`**: the smoke on 3.12 and 3.13, on three systems; the job's name gets the version, or two jobs have one name.
4. **`supply-chain.yml`**: `main` and `mlx` on 3.12 and 3.13; `openhands` on 3.12 only. The acknowledgements are written once
   and reused with a YAML anchor; if Actions refuses it, they are written twice. The job's name gets the version.
5. **`persist-credentials: false`** at every checkout, `release.yml` included (it pushes nothing with Git).
6. **`h11>=0.16`** in `serve`.
7. **ADR-0019**, the flexible principle, `enforcement: manual`: the maintainer checks it when a minor release is prepared and when the
   recommended version is to change. Row 2 only keeps the files consistent and is not named as its control. `harness-challenger`
   reads the draft first: an ADR is one of its gates. It says:
   - a version that upstream has ended leaves in the next minor release at the latest; v0.8.0's minimum of 3.12 and `outlines`
     leaving `runtime` are decided, not done;
   - a version is declared after the suite on Linux, the smoke on three systems and the audit have passed on it, and `runtime` installs with `pip` and with
     `uv` and can be imported (added after the challenger's reading: the first three alone would pass 3.14, whose `outlines` cannot be imported with `pip`);
   - it stays `proposed` until the user has answered the question about the term;
   - the recommendation follows Colab after CI and a real run, and does not **change** during a term. The pages recommend
     "3.11 or newer" today, so naming 3.13 changes a recommendation (*settlement:* the second version called it the first time a version is named). It takes
     nothing away: 3.10 to 3.12 keep working. Four of five members read point 4 of the same decision as allowing this one during a term, one does not;
     three of the four gave as their reason that a version is named for the first time, which is not so. The user is told the question, not that count.
     **Either way the user is asked, when the merge of the pages is asked for: now, or after the term.** The question says that
     this changes a recommendation, that 0.7.2 can rarely crash on leaving `cantus tui` on Linux with 3.13, and whether T-0080's repair is released;
   - while Colab support is paused, the recommendation stays at 3.13, the version Colab ran on 2026-12-26, and does not follow Colab. The real
     run is then a quickstart typed on a computer; when Colab comes back, one notebook has to run there first.
8. **`pillow`**: looked up again before each push. If 13.1.0 is out, its entries go in this PR. If not, they stay, because an
   entry for a version that is not installed fails the job, and the exact edit is written into the ticket.
9. **`CHANGELOG.md`, [Unreleased]**, through `/tw-emoji-release-note`: `serve` asks for `h11>=0.16` (CVE-2025-43859; an old environment
   gets it with the next upgrade) in the first round, 3.13 as declared and recommended in the second.

**Order.** The brief puts the PR last, and the install pages after CI has passed on 3.13 on the PR. Both hold only in two
rounds: rows 1 to 8, stages 6 to 8, PR as a draft. *Settlement:* the second round starts when the suite is green on 3.10 to 3.14, the smoke on three systems and the audit have passed on 3.13, and the record that a failure on 3.15 is seen and does not block is written; then rows 9 to 12 with their own review and stage 8, and the PR is ready.

## Rows

Rows 1 to 7 are in `tests/test_guardrail_config.py`.

| # | Kind | Seam | Test intent | Acceptance criterion | Boundary conditions |
|---|---|---|---|---|---|
| 1 | R | `test.yml` | The pytest job runs on 3.10, 3.11, 3.12, 3.13, 3.14 and 3.15 and `setup-python` takes the version from the matrix; exactly 3.15 may fail, on the job, and no step hides a failure; one failure does not cancel the others | each version runs; 3.15 does not block | versions are strings (3.10 is not 3.1); the version is in the job's name; mutations: the step fixed to 3.12; `continue-on-error` on the pytest step; on another version |
| 2 | G | `test.yml`, `pyproject.toml` | The lowest tested version is that of `requires-python`; every version named in the classifiers is tested and may not fail | as 1 | mutations: raise the minimum; add a classifier for 3.15; drop 3.10 |
| 3 | R | install smoke, audit | 3.12 and 3.13 are both in the smoke on all three systems and in the audit of `main` and `mlx`; the version reaches `setup-python`, and `SMOKE_PYTHON` is what that step installed. *Settlement:* the audit installs into and audits the interpreter that `setup-python` installed, and prints its version; both `mlx` jobs fail before `pip-audit` when `mlx-lm` is not installed (since stage 7 every group names one such package) | 3.13 in both | `mlx` on macOS only; `openhands` on 3.12 only, or it would audit nothing; job names tell the versions apart; one failure does not cancel the others; mutations: the smoke's step fixed to 3.12; the audit's step fixed to 3.12; the extras of `mlx` emptied; `mlx` moved to Linux; 3.12 dropped; `SMOKE_PYTHON` fixed |
| 4 | R | `test.yml` | A schedule once a week runs the whole suite: no path, no `if` that leaves it out | the weekly run | also by hand (`workflow_dispatch`) |
| 5 | R | `test.yml` | A job on macOS runs the memory tests on 3.10 and 3.13, takes the version from the matrix, shows and checks that it is uv's build of it, and can fail the workflow. It fails unless exactly the 8 cases passed: 6 of the limits and 2 controls | memory tests on macOS | a skipped or missing case fails the job; the 8 are counted from the test file; mutations: a case renamed away; a case skipped; Linux instead of macOS |
| 6 | R | all workflows | Every checkout has `persist-credentials: false` | the guard fails when credentials are kept | `.yml` and `.yaml`; each workflow by name; at least one checkout is found |
| 7 | G | the check of row 6 | It rejects a checkout that keeps credentials | as 6 | the synthetic cases exist; mutations: remove the line from each workflow in turn; set it to `true` |
| 8 | R | `pyproject.toml` | `serve` asks for `h11` 0.16 or later | the bound | `tests/test_distribution_config.py`; 0.15 is refused, 0.16.0 taken |
| 9 | R | `pyproject.toml` | The classifiers name 3.13, and neither 3.14 nor 3.15 | declared after the checks passed | second round; `tests/test_distribution_config.py` |
| 10 | R | install pages | The environment is made with `uv venv --python 3.13` | pages say which Python and how | seven quickstart files and both READMEs; `tests/docs/test_quickstart_environment.py` |
| 11 | R | install pages | The requirement line names 3.13; the old advice "3.11 or newer" is gone. *Settlement:* it still says that 3.10 or newer works, and why 3.10 is not advised | as 10 | the same nine files, both languages |
| 12 | P | prose | True, tried where it says that something works, and the same in both languages: which Python and why; uv fetches it; an environment with 3.10 to 3.12 need not be made again (*settlement*); `runtime` does not install on 3.15 (at the README's `runtime` command); ADR-0019; the comments in the workflows; the committee's README | pages; ADR | judged at stage 6 |

Row 9 of the first version (`HEAD`) is in T-0084.

## Stage 8

- CI on the PR, named by run and job, is the surface of rows 1 to 7 (ADR-0018).
- The logs of the macOS job: 8 passed, none skipped, on both versions. The audit's logs: the interpreter's version, `mlx-lm` in both `mlx` jobs, five acknowledgements for `main` on both versions.
- **A failure on 3.15 is seen and does not block:** one commit on the branch makes a test fail on 3.15 only; the run is recorded
  (pytest step failed, job red, workflow green); the next commit takes it out. No force push; the squash leaves nothing of it.
- `serve` added to an environment with `h11` 0.14.0, from the built wheel: 0.16.0 or later afterwards; `cantus serve` answers on loopback.
- The three quickstarts typed from an empty folder on macOS as the page says, with 3.13; the one for model APIs, which the README
  names first, as far as it goes without a real key. Windows and Linux by hand: not possible here, and named as such.
- `runtime` installed with `pip` and with `uv` on 3.13, and `outlines` imported (ADR-0019), before 3.13 is declared.
- The README's `runtime` command as printed, on 3.15, before the sentence about it is written.
- The weekly run itself cannot be seen before the merge: a schedule runs from `main` only.

## Costs and risks to name when the merge is asked for

- Each PR: three more test jobs, two macOS jobs and two audits; three more smokes where that workflow runs, each with several GB of downloads. They
  run side by side. Measured on 2026-12-29: 15 and 20 minutes of waiting, 16 before. The repository is public, so the minutes are free.
- `tests/tui/test_leaving.py` can crash on Linux with 3.13 (1 of 95 exits; seen once on 3.13 and, in this ticket's first run, once on 3.12). T-0080's repair is taken in with `main` before the merge and can now turn `test.yml`
  red as well. It ends 6 to 20 processes in each run (two cases, each 3 to 10 times), so if that rate holds here, about one run
  in sixteen on 3.13. For 3.14 and 3.15 on Linux there is no figure. If it happens, run and job are noted and nothing is retried to hide it.
- On 3.15 a red job in a green workflow sends no mail, weekly run included: somebody has to look.
- GitHub switches a schedule off after 60 days without activity in a public repository.

## What the first version got wrong, and what was not taken over

- It said that the migration guides promise nothing about 405 or `HEAD`. Not true: `docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md:1041` names
  `HEAD` among the 405 answers. The search had stopped on a shell error that was overlooked. T-0084 corrects the guide.
- It counted two exits per run of `test_leaving.py`; there are 6 to 20.
- The local rehearsal of the `pillow` check is dropped, as one member proposed: the step does not change, and T-0047 recorded it.
- Point 5 of the committee's list, the warning's stack, is met only in part; see above.

# Coverage report, first round

| Rows | Tests | Measured coverage | Uncovered, and why |
|---|---|---|---|
| 1, 2 | 2 | row 1 red on `f54771a`, green after it; 11 mutations | whether a version installs in CI: the run itself |
| 3 | 4, and 5 that run the audit step | red, then green; 21 mutations, most of them asked for by the reviews | `smoke_install.sh` itself, tested by its own run |
| 4 | 1 | red, then green; 2 mutations | the schedule starts on `main` only |
| 5 | 2, 5 that run the counting step and 3 that run the check of the interpreter | red, then green; 12 mutations. The job's steps for real on this Mac: 8 passed on 3.10 and on 3.13 | – |
| 6, 7 | 6, one for each workflow, and the old synthetic cases | five red, then green; 12 mutations | composite actions: there are none |
| 8 | 1 | red, then green; 2 mutations | – |

All mutations are caught and the control passes: `mutations.txt`. The tests that run a step (audit, memory) came with rows 3 and 5 and with the reviews.

**Stage 8 so far**, macOS arm64: an environment with `h11` 0.14.0 that gets `serve` from the wheel of `497baaa` has 0.16.0 afterwards, with `uv` and with `pip`, and `cantus serve` answers
on loopback (T-0084's probe, none unexpected). `runtime` from the same wheel on 3.13.14, with `uv` and with `pip`: `outlines` 1.3.3, torch 2.16.0 and transformers 5.27.1 can be imported.
README's `runtime` command on 3.15.3: stops while `outlines-core` 0.2.14 is built.

**Stage 8 in CI, first round**, pull request 137. Two whole runs, on `c983671` and on `737dd0f`; the commits after them take out the demonstration and take in `main`.

| Check | `c983671` (test run 52440877424) | `737dd0f` (test run 52442282588) |
|---|---|---|
| suite, 3.10 to 3.14, Linux | green but for 3.12: one failure, `test_leaving.py`, case `crash`, status -11: the known rare crash, here on 3.12 for the first time (job 162223341118; T-0080 has the evidence). Not run again | **all green:** 5091, 5231, 5297, 5300 and 5300 passed |
| suite, 3.15 | 5223 passed | **1 failed, 5299 passed: the test that was made to fail there** |
| memory tests, macOS | 3.10 red (both controls), 3.13 green, with setup-python | both 8 passed, none skipped, with uv's 3.10.22 and 3.13.18 |
| install smoke, 3.12 and 3.13, three systems | six green; the log names 3.12.10 or 3.12.16 and 3.13.17 or 3.13.18 | six green |
| audit | five green; each prints its interpreter; `main` has five acknowledgements on both versions; nothing new found | five green |

**A failure on 3.15 is seen and does not block.** On `737dd0f` the pytest step and the job "pytest on Python 3.15" are red, the workflow `test` is a success. The pull request stays mergeable (`MERGEABLE`), but
GitHub calls its state `UNSTABLE` and `gh pr checks` ends with status 1. So whoever merges sees a red check and has to look which one it is. The commit that made it fail (`737dd0f`) is taken out by the next one.

**Time:** the jobs of the suite took 11 to 20 minutes side by side, the whole wait 20 minutes (3.15, the slowest, on the second run; 15 on the first). Before this ticket it was 16.

**The conditions for the second round hold,** all in the runs on `737dd0f`: 3.10 to 3.14 green, smoke and audit passed on 3.13, the record on 3.15 written.

# Coverage report, second round (rows 9 to 12)

| Row | Tests | Measured coverage | Uncovered, and why |
|---|---|---|---|
| 9 | 1 | red on `879b4a5`, green after the change; 2 mutations | – |
| 10 | 9, and 7 of T-0074 that now ask for the version | red, then green; 4 mutations | whether the command works: typed, below |
| 11 | 9 | red, then green; 4 mutations | whether the prose is true and clear: row 12 |
| 12 | – | two reviewers at stage 6: `stage6.md` | – |

All mutations are caught and the control passes (`mutations.txt`; a first run without a Git repository in the copy was void and is not kept).

**Stage 8, second round.** The three English quickstarts typed on 2026-12-29 as the pages stand in `4b06236`, macOS 27.2.1, arm64, by a script (*local*) that takes the commands from the page: an empty
folder, a new home folder, and a PATH on which the only Python is Apple's 3.9.6, the case in which T-0074 saw the install end with "No solution found". `uv venv --python 3.13`
downloads 3.13.14; `cantus` 0.7.2 comes from PyPI and is imported from the new environment.

| Page | Went through | Not run |
|---|---|---|
| build an agent piece by piece | install, steps 1 to 6 in one file | the last section, a real model |
| desktop | install, the tool, the model object with a made-up key, `serve`: a tool call gets 401 without the token and `{"result":42}` with it | the agent's answer (needs a real key), tunnel, TUI, Ollama, MLX |
| model APIs | install, the tool, the OpenAI model object with a made-up key | every request to a provider, the other extras |

Nothing was sent to a provider. The later commits change sentences of these pages, no command. The Traditional Chinese pages have the same commands (a test compares them). Not typed: Windows and Linux.

**The whole change in CI,** pull request 137, commit `1f4b82a` (both rounds, with T-0080's repair from `main`): all 29 checks green. Test run 52453213544: 5158 passed on 3.10, 5301 on 3.11, 5368 on
3.12, 5371 each on 3.13, 3.14 and 3.15; memory tests 8 passed on 3.10 and 3.13. Runs 52453213565 (five audits) and 52453213632 (six smokes, six times leaving the TUI). The
suite took 11 to 14 minutes. The commits after it take in T-0092 from `main`, documentation pages only, and this record.
