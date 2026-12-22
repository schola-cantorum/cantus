# T-0047 — CVE-2026-137940 in pillow 13.0.0 (research, 2026-12-22)

Question: why did `pip-audit (main)` and `pip-audit (openhands)` start failing on 2026-12-22, and is
there a remedy other than acknowledging the advisory? Sources were fetched on 2026-12-22.

## What failed

`.github/workflows/supply-chain.yml`, run 50942074081 on PR schola-cantorum/cantus#93, both groups:
`pillow 13.0.0  CVE-2026-137940`, no fix version printed. `mlx` passed. That PR changes no
dependency declaration.

## The advisory

| | |
|---|---|
| Ids | CVE-2026-137940, GHSA-rr9w-vmjp-9cg9 |
| What it is | ImageMath's integer divide and modulo check for a zero divisor but not for INT32_MIN by -1. The CPU raises a divide exception and the process dies (SIGFPE). That is x86 behaviour; the advisory does not discuss other processors, and 64-bit Arm's divide instruction does not trap, so Apple Silicon may give a wrong pixel instead (not tested). The GitHub advisory's impact is availability only (its CVSS v4 vector has no confidentiality or integrity impact, and a local attack vector) |
| Needs | an application that runs an ImageMath divide or modulo with a -1 operand on a mode `I` image holding INT32_MIN, which a crafted TIFF can supply |
| Severity as recorded | "low" in Pillow's own advisory, "MODERATE" in GitHub's advisory database |
| Affected | every release up to 13.0.0 (OSV: introduced 0, last affected 13.0.0) |
| Fixed | Pillow's advisory names 13.1.0. The fix (python-pillow/Pillow#10641, commit f1d7ae1) was merged to its `main` on 2026-11-27 |
| Published | 2026-12-21 17:54 UTC by Pillow, 2026-12-22 00:26 UTC in GitHub's database |

Sources: `https://api.osv.dev/v1/vulns/GHSA-rr9w-vmjp-9cg9`; the GitHub API for
python-pillow/Pillow (security advisory, pull request 10641, commit, milestones);
`https://pypi.org/pypi/pillow/json`.

**No fixed release exists today.** 13.0.0 (2026-10-16) is the newest release on PyPI and on GitHub.
Pillow's 13.1.0 milestone is due 2027-01-02 with no open issue; that date is a plan.

## Remedies looked at

| Remedy | Result |
|---|---|
| Upgrade | nothing newer than 13.0.0 |
| Bound pillow below 13.0.0 | no release is outside the advisory, and older ones add others: OSV lists 63 records for 12.3.0 and 97 for 11.3.0 (pip-audit printed 42 for 12.3.0 with the acknowledged ids ignored; the difference was not traced). reportlab 5.1.3 (openhands) also requires >=13.0.0 |
| Install the fix from Pillow's `main` branch | not proposed: PyPI refuses a package whose metadata has a direct URL dependency, so users would not get it, and CI would audit something users do not have |
| Drop pillow | outlines and smolagents require it unconditionally |
| Leave the check red until 13.1.0 | possible; every PR stays red until then, which also hides any new finding behind a known failure |
| Acknowledge, tied to 13.0.0 | chosen for the PR; merging it is the user's decision |

Once 13.1.0 is out CI picks it up by itself: none of the parents sets an upper bound
(outlines `pillow`, smolagents `>=10.0.1`, openhands-sdk `>=12.1.1`, browser-use `>=11.2.1`,
reportlab `>=13.0.0`; read from the wheels' metadata). The version check then fails the job, which
is the cue to delete the acknowledgement. That only concerns new installs: an environment that already
has pillow 13.0.0 or older keeps it until its owner upgrades, and cantus declares no lower bound on
pillow. Which pillow Colab preinstalls was not checked.

## How pillow gets installed

Resolved with `uv pip compile` for Python 3.12 on Linux, each extra alone and the two CI groups:

- extra `runtime` (also part of `all`): through outlines 1.3.3.
- extra `huggingface`: through smolagents 1.26.1.
- extra `openhands`: through openhands-sdk 1.21.0, browser-use 0.11.13 and reportlab 5.1.3.
- No pillow in the closures of: no extras, `serve`, `tui`, `mcp`, `memory`, `langchain`, `dspy`,
  `dev`, `providers` (sentence-transformers 6.3.0, in `memory`, does not require it), and `openai`, `anthropic`, `google`, `groq` alone. For `mlx` the evidence is the
  CI job on macOS passing. Other combinations were not resolved.

`runtime` is the extra that runs Gemma on Colab, so unlike orjson (T-0045) this package is in the
environment many students use.

## Does cantus reach the affected code

No path was found.

- `cantus/`, `tests/`, `docs/site/`, `notebooks/`, `examples/`, `README.md` and `pyproject.toml` have
  no match for `\bPIL\b`, `pillow` or `imagemath` (`git grep -niE` on `origin/main`).
- The Python sources of the installed packages were searched for `ImageMath` and `imagingmath`.
  Only Pillow's own `ImageMath.py` matches, so no other Pillow module uses it either.
  - `main`: 137 of 158 packages. Not scanned: torch, triton, bitsandbytes and the nvidia/cuda
    packages.
  - `openhands`: 196 of 198 from wheels, and the other two (caio, func-timeout) from their source
    archives.
- So the known path is a user's own code calling `PIL.ImageMath` on an image from someone else.

Limits: a text search does not see a name built at run time or compiled code calling the C module.
The proof of concept was not run.
