---
status: accepted
enforcement: manual
date: 2026-12-29
---

# Python versions: which are tested, declared, recommended and dropped

cantus declared Python 3.10 to 3.12 from its first release on and had no rule for changing that. By December 2026 Python 3.10
had ended upstream, Colab's public files named 3.13, and somebody who installed Python without naming a version got 3.15; CI's suite
covered neither. The user decided six points on 2026-12-26 (`.proj.specs/_reports/python-version-2026-12/`), in place of "3.10
stays supported" of 2026-12-23. The sixth asks for this principle, flexible on purpose.

What is accepted is what the text gives a source for: the user's six points of 2026-12-26 and the answer of 2026-12-29 under "First use", and the committees'
condition for declaring a version and duty of the maintainer. A part that is marked *proposed* has no such source and is a suggestion until the user decides on it.

## Dropped and recommended (the user's sixth point)

1. **Dropped.** A version that upstream has ended leaves in the next minor release of cantus at the latest; it may leave earlier.
2. **Recommended.** The version that the install pages name follows Colab's default, once CI and one real run have passed on it. It
   does not change during a school term.

- *Proposed, for the time while Colab support is paused:* rule 2 has nothing to follow then. The version to recommend is 3.13, which Colab's
  files named on 2026-12-26, and the real run is a quickstart typed on a computer. Before the recommendation follows Colab again, one
  notebook has to run there.
- *Proposed:* the maintainer may decide otherwise in a single case; the decision and its reason are then added here as a dated
  amendment, as they are in other ADRs.
- *Proposed:* raising the minimum counts as a change of the contract, although the Charter's list does not name Python versions. The user
  decided it so for v0.8.0. It takes the full pipeline, a CHANGELOG entry and a migration guide.
- Open: whether a release that drops a version waits for the end of a term. It is asked each time.

## Tested and declared

- **Tested.** The user decided on 3.13, 3.14 and 3.15 beside the versions that were there, and that 3.15 does not block. *Proposed* as the
  rule for later: the suite runs on the minimum, on the newest release of Python and on everything between; only the newest may fail
  without blocking.
- **Declared** in the classifiers of `pyproject.toml`. A version that is new there has passed the suite on Linux, the install smoke on three
  systems and the dependency audit, and `runtime` installs with `pip` and with `uv` and can be imported (the committees of 2026-12-26 and
  2026-12-29). The versions declared before were not checked like that: smoke and audit do not cover 3.10 and 3.11.
- CI does not show, for any version, that a local model runs (`runtime`, `memory`, `mlx`).

## First use

- **3.13** is declared and recommended: its checks passed on 2026-12-29 (`.proj.specs/0000-maintenance/reports/T-0072/test-plan.md`).
- **3.14 and 3.15 are not declared.** On 3.14 a plain `pip install` of `runtime` stops while it builds
  `outlines-core`; `uv` installs it. Only when `pip` may take nothing but ready-made packages does it fall back to an `outlines` of 2024 that
  cannot be imported. On 3.15 both stop at `outlines-core` (tried on macOS, arm64; corrected on 2026-12-29, T-0034). v0.8.0 moves `outlines` into an extra of its own with a lower bound above that old
  release (today's `>=0.0.40` lets `pip` fall back to it), and raises the minimum to 3.12: both decided, neither done here.
- **During a term, by the user's explicit choice.** The pages recommended "3.11 or newer", so naming 3.13 changed a recommendation, and rule 2
  asks for no change during a term. The user was asked on 2026-12-29: 「安裝頁要現在就改成建議 Python 3.13 嗎？」 ("Shall the install pages
  recommend Python 3.13 now?"), with rule 2, both options and their costs, and that environments with 3.10 to 3.12 go on working. The
  answer: 「現在改」 ("Change it now"). Directly before the question they were told: 「離開 TUI 的偶發當機在 3.12 和 3.13 都出現過，所以不影響這個選擇；
  修正會隨 0.7.3 發佈。」 ("The rare crash on leaving the TUI has been seen on both 3.12 and 3.13, so it does not bear on this choice; the repair
  comes with 0.7.3.") 0.7.2 can meet that crash on Linux, and no repair was released on that day. Question, sentence and answer were relayed by the coordinating session. This file
  reads 「現在改」 as an answer for this one change, so rule 2 holds for the later ones.

## Enforcement

The maintainer checks rules 1 and 2 before a minor release and before the recommended version changes (settled with T-0072's plan by the
committee, 2026-12-29). *Proposed:* the agent that prepares the
release looks up which versions upstream has ended and what Colab's files name, and reports it with the items of
[ADR-0013](0013-release-gate.md). Nothing does this by itself. `tests/test_guardrail_config.py` keeps the files in step: the
minimum is tested, and what is declared is tested and may not fail.

## Considered options

- **Decide each case on its own** (one of the four members of 2026-12-26: rules would let Colab's calendar force a class to change).
  Rejected; its reason is why a recommendation does not change during a term and why an exception is possible.
- **Fixed rules without exceptions.** Rejected: Colab once announced its change a week ahead.
- **Declare what resolves.** Rejected: on 3.14 everything resolves with `pip`, and `runtime` does not install.

## Consequences

- To test a version costs one job in each run; to declare it, three smokes and two audits more.
- A red job for the newest Python leaves the workflow green, so somebody has to look at it.
