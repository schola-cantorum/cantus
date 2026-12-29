---
status: proposed
enforcement: manual
date: 2026-12-29
---

# Python versions: which are tested, declared, recommended and dropped

cantus declared Python 3.10 to 3.12 from its first release on and had no rule for changing that. By December 2026 Python 3.10
had ended upstream, Colab's default was 3.13, and most new installations got 3.15; CI's suite covered neither. The user decided six points
on 2026-12-26 (`.proj.specs/_reports/python-version-2026-12/`), in place of "3.10 stays supported" of 2026-12-23. The sixth asks for this
principle, flexible on purpose.

This ADR stays `proposed` until the user has answered the question under "First use".

## The principle (the user's sixth point)

1. **Dropped.** A version that upstream has ended leaves in the next minor release of cantus at the latest. Leaving earlier is a decision
   of its own.
2. **Recommended.** The version that the install pages name follows Colab's default, once CI and one real run have passed on it. It
   does not change during a school term.
3. **Flexible.** The maintainer may decide otherwise in a single case. The decision and its reason are added to this file as a
   dated amendment; without one, the two rules above hold.

A changed minimum counts as a change of the contract (first point), so it takes the full pipeline of `AGENTS.md`, a CHANGELOG entry
and a migration guide. The rules do not say whether a release that drops a version waits for the end of a term: that is asked each time.

## How a version comes in

- **Tested:** the suite runs on every Python from the minimum to the newest release. The user decided for 3.15 that it does not
  block; the newest version is treated the same way until it is declared. The ticket that prepares a minor release adds a new one.
- **Declared** in the classifiers of `pyproject.toml`: a version that is new there first passes the suite on Linux, the install smoke on three systems and
  the dependency audit, and `runtime` installs with `pip` and with `uv` and its packages can be imported. (The committees of 2026-12-26 and
  2026-12-29.) Versions declared before this ADR were not checked like that: smoke and audit do not cover 3.10 and 3.11.
- What CI does not show, for any version: that a local model runs (`runtime`, `memory`, `mlx`).

## First use

- **3.13** is the version to declare and to recommend, once its checks have passed.
- **3.14 and 3.15 are not declared.** With `pip` on 3.14 `runtime` gets an `outlines` of 2024 that cannot be imported; on 3.15 (macOS, arm64) it does not
  install. v0.8.0 moves `outlines` into an extra of its own, and raises the minimum to 3.12: both decided, neither done here.
- **During the term or after it?** The pages recommend "3.11 or newer", so naming 3.13 changes a recommendation. The user's fourth
  point asks for that as soon as the checks pass, the second rule asks for no change during a term. The user is asked when the merge of the pages
  is asked for, and the answer is written here.
- **While Colab support is paused** the recommendation does not follow Colab, and the real run is a quickstart typed on a computer.
  Before it follows Colab again, one notebook has to run there.

## Enforcement

The maintainer checks both rules before a minor release and before the recommended version changes; the agent that prepares the release
(ADR-0013) looks up which versions upstream has ended and what Colab runs, and reports it. Nothing does this by itself.
`tests/test_guardrail_config.py` keeps the files in step: the minimum is tested, and what is declared is tested and may not fail.

## Considered options

- **Decide each case on its own** (one of the four members of 2026-12-26: rules would let Colab's calendar force a class to change).
  Rejected, but the reason is why the principle has the third rule and does not move a recommendation during a term.
- **Fixed rules without exceptions.** Rejected: Colab once announced its change a week ahead.
- **Declare what resolves.** Rejected: on 3.14 with `pip` everything resolves, to an `outlines` that cannot be imported.

## Consequences

- A new Python costs one test job.
- A red job for the newest Python leaves the workflow green, so somebody has to look at it.
