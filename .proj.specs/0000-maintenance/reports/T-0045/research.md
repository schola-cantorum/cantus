# T-0045 — four unpatched orjson advisories (research, 2026-12-11)

Question: why did `pip-audit (main)` and `pip-audit (openhands)` start failing on 2026-12-11, and
what can this repository do about it? Three investigators and two independent verifiers ran in
fresh contexts; this file keeps what was verified and says what was not. Sources were fetched on
2026-12-11.

## What failed

`.github/workflows/supply-chain.yml`, run 48715665712 on PR schola-cantorum/cantus#88: `orjson 3.13.0`
with `PYSEC-2026-4403`, `-4404`, `-4405`, `-4406`, no fix version printed, in the groups `main` and
`openhands`. `mlx` passed in the same run. The same workflow's previous pull-request run, on
2026-12-10 14:07 UTC for PR #87's branch, succeeded (`gh run list --workflow supply-chain.yml`). PR #88 changes no
dependency declaration, workflow or script.

## The advisories

From the OSV API (`https://api.osv.dev/v1/vulns/<id>`) and the PyPA advisory database
(`pypa/advisory-database`, `vulns/orjson/`); re-fetched by the verifier.

| Id | Aliases | Function | What it is | Affected, as the record states | Fixed |
|---|---|---|---|---|---|
| PYSEC-2026-4403 | CVE-2026-111182, GHSA-8w9h-qcf8-jg86 | `loads` | the object-key cache reuses a key on a 64-bit hash match without comparing the strings: a crafted key can be substituted for another, also across requests in one process | 2.0.10 to 3.13.0 | none |
| PYSEC-2026-4404 | CVE-2026-111186, GHSA-gxwc-9pfr-x84p | `dumps` | heap overflow serializing a list or tuple of strings followed by numbers, default compact format | 3.12.0, 3.13.0 | none |
| PYSEC-2026-4405 | CVE-2026-111189, GHSA-xx49-6mph-j9xm | `loads` | use-after-free when the application passes a released `memoryview` | 3.5.0 to 3.13.0 | none |
| PYSEC-2026-4406 | CVE-2026-120506, GHSA-x24x-6cph-g679 | `dumps` | heap overflow writing `]` when closing nested arrays, default compact format | 3.8.4 to 3.8.9 (some wheels), 3.10.6 to 3.13.0 | none |

- Published 2026-12-08 (4406) and 2026-12-10 12:00 UTC (the others); last modified 2026-12-10 22:15 UTC.
- No record carries a severity or CVSS score. The article the records cite (Trail of Bits,
  2026-12-10, `https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/`)
  calls them critical; that is the article's claim, not a score in any record.
- **No fixed release exists.** PyPI's JSON API: orjson 3.13.0 (uploaded 2026-10-07) is the latest of
  151 releases, none yanked. The only versions outside all four ranges are 1.0.0 to 2.0.9 (2018–2019).
- Not checked: when PyPI's advisory feed, which pip-audit reads, began serving the four ids. The
  publication times fit the pass on 12-10 and the failure on 12-11; nobody compared them with the
  run times.

## How orjson gets installed

Reproduced with `uv pip compile` outside the checkout (uv 0.11.21, target Python 3.12, Linux
platform; the orjson version matches CI, the rest of the closure was not compared with the runner).

- cantus never imports orjson (`cantus/`, `tests/`: no match). `pyproject.toml` does not name it.
- It arrives through three parents: **dspy** (extra `dspy`), **langsmith** through langchain-core
  (extra `langchain`, only when installed together with `all`, whose google-genai holds langsmith at
  0.8.5; `langchain` alone resolves a langsmith that no longer uses orjson), and **lmnr** through
  openhands-sdk (extra `openhands`).
- No orjson in the closures resolved for: no extras, and each of `serve`, `tui`, `mcp`,
  `huggingface` and the provider extras taken alone. Combinations other than the two CI groups were
  not resolved. For `mlx` the evidence is the CI job on macOS passing; the local resolution targeted
  Linux, where that extra's marker installs nothing.
- CI resolves fresh (`uv pip install --system ".[extras]"`); `uv.lock` is untracked. orjson 3.13.0
  has been the newest release since 2026-10-07, so the earlier runs very likely installed it too
  (inferred; the 12-10 run's install log was not read).
- The parents' own requirements, from PyPI's JSON API for the versions the groups resolve: dspy
  3.5.0 `orjson>=3.9.0`; langsmith 0.8.5 `orjson>=3.9.14` (not on PyPy); lmnr 0.9.6
  `orjson<4.0.0,>=3.0.0`. litellm 1.113.2 (openhands group) names orjson only under its `proxy`
  extra (`orjson<4.0,>=3.11.6`), which this group does not request.

## What an orjson version bound can do for the audit: nothing

`orjson!=3.13.0` and `orjson<3.13` resolve both groups to 3.12.0 (listed under all four ids);
`orjson<3.12` resolves to 3.11.9 (three of the four). `orjson<2.0.10`, the only range outside every
advisory, is unsatisfiable in both groups (the parents require >=3.0, >=3.9.0 and >=3.9.14). A
`[tool.uv] constraint-dependencies` entry would also change only what the source tree resolves, not
the wheel's metadata, so CI would audit something other than what a PyPI user gets.

A bound can reduce exposure without clearing the audit (measured 2026-12-11, raised by stage 7):
`orjson<3.10.6` resolves both groups to 3.10.5 with no other package changing in `main`. By the OSV
ranges 3.10.5 is outside PYSEC-2026-4404 and -4406 (the two heap overflows) and inside -4403 and
-4405. The article says older versions may also be affected and advises against downgrading. Doing
this means declaring orjson in the three extras, which changes what users install; it is not part
of this ticket. Bounding the parents instead (older dspy, langsmith or lmnr) was not evaluated.

## Exposure through cantus (read from the installed wheels; nothing was executed)

- `cantus serve` does not use orjson: request bodies go through the standard library's `json`, and
  FastAPI uses orjson only in its opt-in `ORJSONResponse`, which cantus never uses.
- `dspy`: cantus's adapter builds and calls `dspy.Tool`, which calls nothing in orjson. A student who
  runs dspy modules reaches `orjson.dumps` (cache keys on every LM call; streaming and some
  optimizers dump LLM-produced fields, which can be lists mixing strings and numbers).
- main group with LangSmith tracing switched on by the operator: tool arguments and results chosen by
  the LLM go through a compact `orjson.dumps`. Off by default.
- `openhands`: per the reading of the wheels, cantus's adapter imports `openhands.events`, which
  openhands 1.16.0 does not ship, so cantus drives none of that code (file layout only; the import
  was not run, and if true it is a defect of its own). Someone running OpenHands itself with
  observability on reaches `orjson.dumps` through lmnr, and the LiteLLM proxy, if someone runs it,
  parses request bodies with `orjson.loads` when orjson is installed.
- PYSEC-2026-4405 needs the caller to pass a released `memoryview`; no parent does.
- Not determined: the exact data shapes that trigger 4404 and 4406 (no proof of concept was run);
  whether other libraries in a student's environment pick orjson up when present; the `loads` call
  sites that PYSEC-2026-4403 would reach in dspy, langsmith and lmnr were not inventoried beyond the
  ones named above.

## Other levers that exist, not evaluated

The article announces a fork, `meteorjson` (first PyPI release 2026-12-09), and a shim package that
redirects `import orjson` to it. langsmith 0.16.12 already depends on meteorjson; dspy and lmnr still
require orjson, and the main group cannot reach that langsmith because of the websockets split with
google-genai. Neither package was installed or assessed here; adopting a days-old dependency is its
own decision.

## Repository conventions before this ticket (`supply-chain.yml` comments, T-0003 and T-0021 as precedent)

- An advisory that cannot be acted on is acknowledged with its id and a comment naming the package,
  version, parent and fix status. When more than one group installs the package the written rule
  sends it to the shared `--ignore-vuln` list, which has no version check. The per-group form
  (`acknowledged` with `acknowledged_for: <package>==<version>`) fails the job when another version
  is installed, and is written for a package only one group installs.
- T-0045 changes that rule: the per-group form is now the one to use on every group that installs
  the package (the user's choice, 2026-12-11).
- `continue-on-error` is forbidden. `tests/test_guardrail_config.py` does not inspect the lists.
- The change edits `.github/workflows/`, so stage 7 runs (lightweight path); the report goes to
  `.proj.specs/0000-maintenance/review/security-T-0045.md`. The frozen backlog ticket under
  `.proj.tickets/_legacy/pending/supply-chain-backlog/` gets a log line.
