# 01: Remediate the advisories the first audit acknowledged

Entered: 2026-08-29
Pending reason: remediation is a dependency-compatibility decision, not a patch — bumping the transformers floor in particular crosses a major version the project deliberately left unbounded, and the maintainer has to decide that. The detector shipped first on purpose.

## What to build

The dependency audit stops carrying an acknowledged-advisory list, because the
advisories are fixed rather than acknowledged.

The audit's first successful run found 19 advisories across five packages. All
of them are reached through the heavy optional extras; the surface a reader
installs with the serve extra carries none of them. They are acknowledged by ID
in the audit workflow, each with a comment naming the package, the extra it
enters through, and its fix version.

The five packages, and why each is a decision rather than a bump:

- The agent-framework dependency carrying eleven advisories is transitive; its
  floor cannot be raised directly without either constraining the direct
  dependency that pulls it or adding a constraint entry.
- The model-runtime dependency's remaining fixes land only in its next major
  line. The project's range for it is deliberately unbounded upward, so nothing
  forces the bump — and forcing it would change what resolves for every user of
  that extra.
- The two orchestration-framework packages and the cache package are smaller,
  but two of them arrive through the same direct dependency, so they move
  together.

## Acceptance criteria

- [ ] Each acknowledged advisory is either resolved by a version bump or has a
      recorded reason it cannot be
- [ ] The audit workflow's ignore list shrinks to only what remains unresolvable
- [ ] The audit is green with no acknowledged advisory that has an available fix
- [ ] The compatibility impact of every raised floor is stated

## Log

- 2026-09-05: the `pip-audit (main)` job went red on PR #32 with a newly
  published advisory, CVE-2026-9856 (transformers 4.57.6, fixed in 5.10.0).
  Same shape as the existing transformers entries — the fix lives only in the
  5.x line and the job installs the `huggingface` extra (`transformers<5`), so
  it was acknowledged in the workflow under the transformers block. The
  acknowledged list is now 20 entries; nothing here changes the decision this
  ticket is waiting on.
- 2026-09-05 (later): the five transformers acknowledgements (PYSEC-2025-217,
  PYSEC-2026-2288, PYSEC-2026-2289, PYSEC-2026-2290, CVE-2026-9856) are
  resolved by `cantus-hf-adapter-smolagents`: the `huggingface` extra now
  depends on `smolagents` instead of pinning `transformers<5`, so the audit
  job resolves transformers from the `runtime` extra (5.x, no open advisory)
  and the entries were removed from the workflow. The acknowledged list is
  now 15 entries, all reached through `dspy` / `langchain` / `openhands`; the
  decision this ticket waits on is unchanged for those.
- 2026-11-10: `pip-audit (main)` had been red since at least 2026-10-19 with thirteen
  advisories newly published against litellm 1.80.0 (PYSEC-2026-3861, -4066, -4067, -4069
  to -4076, GHSA-hhww-mrg2-969h, GHSA-g5ff-637f-6q2m), all in the LiteLLM Proxy server.
  litellm had stayed on 1.80.0 because every later release requires `openai>=2.8` and the
  `openai` extra pins `openai<2`. dspy 3.5.0 (released that day) made litellm an optional
  extra, so the `main` group no longer installs litellm and the `openhands` group's
  litellm 1.109.0 is outside every range. T-0003 removed the eleven litellm entries instead
  of adding thirteen. The acknowledged list is now four entries (diskcache, langchain-core,
  langsmith), all reached through `dspy` / `langchain`.
- 2026-12-11: `pip-audit (main)` and `pip-audit (openhands)` went red on PR #88 with four
  advisories published on 2026-12-08 and 2026-12-10 against orjson 3.13.0 (PYSEC-2026-4403 to
  -4406), the newest release, with no fixed version. orjson comes in through dspy, langsmith (as
  held by google-genai) and lmnr; no version those parents allow is outside the advisories. T-0045
  acknowledged the four ids on the `main` and `openhands` matrix entries with
  `acknowledged_for: "orjson==3.13.0"`, so the job fails again as soon as another orjson is
  installed; a fix the resolver does not pick (for example a 4.x release, which lmnr excludes)
  would not trigger that and is revisited by hand. The shared list is unchanged at four entries.
- 2026-12-22: both groups went red again, on PR #93, with CVE-2026-137940 against pillow 13.0.0, the
  newest release; upstream names 13.1.0 (planned 2027-01-02) as the fix. T-0047 acknowledged it on the
  `main` and `openhands` matrix entries next to orjson's four ids and changed each entry to
  `<package>==<version>:<ID>`, so every id carries its own version check. The shared list is unchanged at four entries.
