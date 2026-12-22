# T-0047 — stage 6 findings and dispositions

Review of the uncommitted change on `tickets/T-0047/pillow-imagemath-advisory` (HEAD = `origin/main`
`3ac4c51`) on 2026-12-22. Two fresh `harness-reviewer` invocations, one per axis, read the same
packet; neither had a shell. Stage 7 is in `.proj.specs/0000-maintenance/review/security-T-0047.md`.
The reviewed version kept two fields, `acknowledged_for` (now several versions) and `acknowledged`.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | The `openhands` pillow comment depended on the `main` one, which did not say to move its text | med | fixed: `main` says so; `openhands` names the research file |
| S-2 | The pillow comments and "Revisit when" did not say to correct the "As of T-0047" sentence | med | fixed in all three |
| S-3 | The guardrail-test row was a G row without a mutation | low | fixed: recorded as a check |
| S-4 | The search command described would also match `pil` inside words | low | fixed: the pattern that was run is quoted |
| S-5 | "No package uses ImageMath" ignored pillow itself | low | fixed |
| S-6 | The `openhands` comment had no exposure statement of its own | low | fixed |
| S-7 | zh-TW "does not leak or tamper" was firmer than the evidence | low | fixed: attributed to the advisory's rating |
| S-8 | The error text said "that package" when there is none, or two | low | fixed: message rewritten |
| S-9 | The rule did not say an absent package fails the step | low | fixed |
| S-10 | Unclear "that" in the rule | low | fixed: sentence removed |
| S-11 | "delete or rewrite it" would remove both packages' entries | low | fixed |
| S-12 | Nothing said what to do with an empty field | low | fixed |
| S-13 | "9 ignored" for five ids is unexplained | low | fixed in part: noted in the run's header; the reason was not traced |
| S-14 | OSV's 63 and pip-audit's 42 for 12.3.0 differ | low | fixed in part: both given with their source; the difference was not traced |
| S-15 | "Fails on every branch" overstated; a fix the resolver does not pick was missing | low | fixed |
| S-16 | No expected values for stage 8 | low | fixed |
| S-17 | The record does not show the user approving the script change | low | left to the user: the workflow's rules asked for it when a second package is needed; the PR body states it |
| S-18 | ADR-0001 still describes only `--ignore-vuln` | low | recorded in the ticket, as T-0045 did |
| S-19 | "142-package set" in an older comment is out of date | low | dropped: not in this diff, and it describes the run that chose uv |
| S-20 | One comment line too long | low | fixed |
| Smell | Two parallel fields leave ids unbound from versions | judgment | fixed with P-1 |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | Deleting a package's version but not its id left the id ignored with no version check; with one package per entry that case failed | med | fixed: each entry is `<package>==<version>:<ID>`, and `acknowledged_for` is gone |
| P-2 | A multi-line `acknowledged_for` would lose versions silently | low | fixed: the field is gone; a multi-line `acknowledged` drops ids, which fails closed |
| P-3 | = S-1, S-2 | low | fixed |
| P-4 | `memory` may bring pillow through sentence-transformers | low | dropped: 6.3.0's metadata has no such requirement and the resolved closure has no pillow; noted in the research |
| P-5 | = S-13 | low | fixed in part |
| P-6 | Some cases were not run | low | fixed: both packages absent, and entries in another form, were run |
| P-7 | AC 3's output is not saved | low | dropped: CI reruns it |
| P-8 | = S-8 | low | fixed |
| P-9 | Only the CVE id is listed, not the GHSA id | low | dropped: it is the id pip-audit prints; a change would fail closed |

## Review of the fix (F)

One fresh invocation read the diff between the reviewed and the fixed workflow (Spec, Security,
comments).

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F-1 | `<absent package>==none:<ID>` passed the form check and matched the step's own "none" | P1 | fixed: a version must start with a digit; run as a mutation |
| F-2 | Nothing checks that an id belongs to its package | P2 | dropped: stated in the rule comment, accepted at T-0021 |
| F-3 | A blank line in the block drops the entries after it without saying why | P2 | fixed in the rule comment; it fails closed |
| F-4 | A YAML list would give a confusing message | P2 | dropped: fails closed, and the message states the form |
| F-5 | A malformed entry was called out of date | P2 | fixed: message rewritten |
| F-6 | The version floor read as if it held for three packages | P2 | fixed |
| F-7 | "add its ID" does not mention the form | P2 | dropped: the text points at the rule, and a bare id fails |
| F-8 | A traceback is printed for an absent package | P2 | dropped: unchanged from T-0021 |
| F-9 | A short line left by re-wrapping | P2 | fixed |
| F-10 | Mutations ran on bash 3.2 only | P2 | stated in the coverage report |

## Review of the F-1 fix (D)

One fresh invocation read the last script change. It found the hole closed. The edits that answer it
change comments only and were not reviewed again.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| D-1 | A version written with a leading `v` cannot be acknowledged | P2 | dropped: fails closed, and build tools normalize it |
| D-2 | "without blank lines" missed uneven indentation, and the first line is what is read | P2 | fixed in the rule comment |
| D-3 | An id tied to a package whose version never changes never goes stale | P2 | dropped: = F-2 |
| D-4 | The rule did not say a version starts with a digit | P2 | fixed in the rule comment |
| D-5 | The message's advice does not fit every case | P2 | dropped: it names each entry and its problem |
| D-6 | No run on bash 5 | P2 | stated in the coverage report; the PR's run covers the control |
| D-7 | Uneven comment wrapping | P2 | fixed |
