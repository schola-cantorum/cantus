---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the approved spec or tickets on the branch required by AGENTS.md.
Use the existing approved test plan and seams; obtain approval only for missing or
materially changed ones before writing tests.

Use /tdd at those seams: for each R row, one failing test, one minimal implementation,
then the next behavior; G and P rows follow workflow.md stage 5. Continue until the
approved acceptance criteria are covered.

Run affected tests during the loop and the project's required checks at completion,
including the full existing test suite once. Run typechecking when the project has
it configured; do not add a toolchain merely to satisfy this instruction. After a
failure or further edit, rerun affected checks. Record the coverage report table
required by workflow.md, including unmeasured or uncovered areas.

Commit on the ticket branch, pass the check of the records (workflow.md, stage 5),
then use /code-review on the change. Resolve findings within the approved scope;
raise material scope changes. Follow workflow.md for the stage-5 and stage-6 records,
the review of fixes made after stage 6 or 7, and the security and end-to-end gates.

For the workflow's commit, load the project /tw-emoji-commit skill and use its
sanitized UTF-8 message file. A commit is not evidence that later gates or landing
are complete. Report the completed deliverable, checks and remaining gates.
