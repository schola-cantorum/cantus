# T-0040 — stage 6 findings and dispositions

Review of the work in progress on `tickets/T-0040/documentation-routes-under-auth` against base
`main` `f3b828a` (= merge-base = HEAD at the time: nothing was committed yet). The packet held
`git diff HEAD` with the new files (1617 lines, sha256 `16cad64992dfa022…`), the status list and a
manifest; `.scratch/` was excluded. Two fresh `harness-reviewer` invocations, one per axis, read
the same packet on 2026-12-11. No reviewer had a shell: measured numbers come from the main
session's runs. The snapshot did not change while they read (the diff's hash was compared before
the first fix). The fixes below were made after both reports were in and are in the branch's
first commit, `8f9a178`; the delta reviews of the fixes are recorded at the end.

Dispositions: **fixed**, **moved** (to the named ticket), **dropped** (with reason). Severity as the
reviewer graded it. One finding was graded high (S-1) and one medium on the Spec axis (P-2).

## Standards axis (S: documented standards and precedent; D: docs wording; J: smells, judgment calls)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | `mutations.txt` held the developer's checkout path (M18's pytest output); `check_no_dev_paths.sh` would fail once the file is tracked, and the coverage report said the check passed (it ran before the file existed) | high | fixed: the mutation runner removes the checkout path from what it records; the file was produced again; the check is rerun on the commit |
| S-2 | Coverage report: "M18 → 2" (it is 1) and "M14 → 5" (it is 6) | med | fixed: the report was rewritten from the evidence of the rerun |
| S-3 | The five anchor cases were green when written and M18 proved one; zh-tw channel pages, both quickstarts and the title quoted by `docs/quickstart-desktop.md` were not checked | med | fixed: the anchor is checked on both serve pages, the link on all ten linking pages, and the quoted title against the heading; mutations M18, M31–M33 |
| S-4 | The `docs/api/` row's deviation was only in the ticket, not in the plan's notes | low | fixed: "Notes added after approval" |
| S-5 | The plan's first paragraph said D19–D24; there is a D25 | low | fixed, and noted |
| S-6 | "New tests" omitted `tests/cli/test_serve_documentation_urls.py` | low | fixed in the notes (the approved text is left) |
| S-7 | The ticket's zh-TW section did not mention D23 or that a browser cannot open `/docs` with auth on | low | fixed |
| S-8 | The build check's `RuntimeError` (contract surface) entered with the revised draft, which was not sent through the challenger again | low | dropped: the check is the challenger's own proposal (G8) and the user approved the plan that holds it; recorded in the notes |
| S-9 | `processing` was never set on the ticket | low | dropped: true, and it cannot be corrected afterwards; recorded in the notes |
| S-10 | The coverage report was measured on a working tree, with no commit to tie it to | low | fixed: measured again on the branch's first commit |
| S-11 | Comment in `tests/legacy/test_alias_routes.py` said the documentation paths are in every list and sort first; neither is true | low | fixed |
| S-12 | The new message constant sat after `serve()`; the `RuntimeError` text was inline | low | fixed: three constants beside the module's other messages |
| S-13 | Module docstring of `app.py` and the comments in `config.py` did not mention the new behaviour | low | fixed |
| D-14 | "the request guard" appeared for the first time in a student page and in the CLI error | med | fixed: the page and the message name the remote gate and the `Host` and `Origin` checks |
| D-15 | "would answer remote requests even with `auth_mode=none`" reads backwards (also P-6) | low | fixed, both languages |
| D-16 | zh-tw: 「以狀態 1 結束」 against the page's own 「結束代碼是 1」 | low | fixed |
| D-17 | zh-tw: "request guard" left in English | low | fixed with D-14 |
| D-18 | zh-tw channel pages and quickstart: the long modifier could be read as "every tool's `/docs`" | low | fixed, four pages |
| D-19 | zh-tw serve page: 「要帶憑證」 for a route, 「也」 in the title, 「漏在外面」 | low | fixed |
| J-1 | `uvicorn_calls` fixture written a fourth time | low | dropped: the three other copies belong to T-0037–T-0039; collecting them is a change to their files (as T-0038's and T-0039's dispositions) |
| J-2 | A second `curl` extractor, misnamed, beside `curl_commands()` | low | fixed: the test imports `curl_commands` |
| J-3 | The set of the four paths written twice in one test file | low | fixed; the legacy test keeps its own sorted list |
| J-4 | One parametrised test branched on the kind of page | low | fixed with S-3 (three tests) |
| J-5 | `settings` is a dict in two tests and a factory in one; `FOUR` names a count | low | dropped: local to one file, each use is three lines from its definition |
| J-6 | `_gate_documentation_routes` works on `app.router.routes` with four `type: ignore`; if cantus itself later adds a route before the call, the error would blame FastAPI | low | fixed in part: the message now says which routes were found and that FastAPI "may" be the cause. The reliance on the route list is D20's stated trade-off |
| J-7 | One constant mixed an f-string with `str.format`; the `CANTUS_SERVE_` prefix repeated | low | fixed: plain `str.format`; the prefix is written out as in `_NON_LOOPBACK_WITHOUT_AUTH` |
| J-8 | Adding a documentation setting touches four places | low | dropped: FastAPI has three such settings and no fourth is planned |
| J-9 | The branch for an app without a redirect URL is never taken | low | dropped: it mirrors FastAPI's own rule, so the expected set stays right if `serve()` ever passes the parameter |
| J-10 | Constants in the middle of the test file; a lazy import | low | fixed |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | = S-2 | low | fixed |
| P-2 | D23's refusal compares a literal prefix: `docs_url="/{p}/docs"` or `openapi_url="/{p}/openapi.json"` is accepted and answers `/channels/…`, outside the guard. Reasoned by the reviewer; then measured by the main session: auth `none`, 200 for a LAN address and for a relayed request with a foreign `Host`, where `/x/…` answers 403 | med | fixed, by the user's decision of 2026-12-11: a documentation URL that contains `{` is refused. Six red cases first; mutation M29; plan notes, D25's list, both serve pages |
| P-3 | The build-check test did not assert the found paths in the message | low | fixed: the expected list and the found list are asserted for each case; mutation M30 |
| P-4 | G-row assertions with no mutation of their own (`servers` under `root_path`; PUT and DELETE; the 404s and the schema URL with custom URLs; the by-address half; the `Origin` half; built with `none` then switched; the Tool routes after gating; `api-key` without a key), and M14 and M17 showed the first failing line only | low | fixed: M20–M28; the evidence now shows the failing line of each failing test |
| P-5 | "so no documentation route is left open by an upgrade" claims more than a check at build can give | low | fixed, both languages: the sentence says what is compared and what a mismatch does |
| P-6 | = D-15 | low | fixed |
| P-7 | "`gated_routes` lists the four" holds only while all four exist; a `HEAD` 401 has no body | low | fixed, both languages |
| P-8 | = S-5 | low | fixed |
| P-9 | `test_security.py` gained an assertion the plan did not list (`/tools/echo` in the schema) | low | dropped as a defect, kept as a test: it is what makes the scan non-vacuous (M19); declared in the notes |
| P-10 | = S-3 | low | fixed |
| P-11 | The relay bullet did not mention the `Origin` check; the settings table did not mention the path rule. The `dependency_overrides` exception is in the table above the bullet | low | fixed: the bullet and the three table rows, both languages; the exception stays where it is |

The Spec reviewer found D19–D22 and D24 implemented as decided, the P row's items present on the
pages and mirrors, no other statement made false under `docs/`, the READMEs or the notebooks, the
`docs/api/` deviation accurate, and the changes to existing tests as the plan lists them (but P-9).

## Delta review of the fixes (E)

One fresh `harness-reviewer` invocation read the diff from the tree the two reviewers had read to
commit `8f9a178` (shipped files only, 494 lines) on the Spec and Standards axes on 2026-12-11. It
found the fix for P-2 correct and sufficient against Starlette's path compilation (a parameter
needs `{`; everything else is escaped and anchored), no legitimate value refused, and every row
marked fixed present in the diff except the parts listed below.

A process fault it reported (E-1): while it and the stage-7 candidate reviewer were reading the
checkout, the main session ran the mutations there for about a minute, so both saw `app.py` and
the serve page in a mutated state before the files were restored. Both then judged from the
captured diffs. No mutation was run again while a reviewer was reading, and the later reviews
(the stage-7 false-positive pass and the second delta review) read an unchanging tree.

| Id | Axis | Finding | Sev. | Disposition |
|---|---|---|---|---|
| E-1 | Standards | The checkout changed during the review (mutations M9 and M18 seen) | med | fixed as a practice, see above; cannot be undone |
| E-2 | Standards | The records in the checkout (`mutations.txt` with M1–M19 and a developer path; no coverage report in the ticket) did not match stage6.md | high if committed | not in any commit: the records were uncommitted then. The committed `mutations.txt` is the run on `1bcca8e` (33 mutations, no path); the coverage report is in the ticket |
| E-3 | Spec | "one with a parameter would also answer under `/channels/`" is untrue for `/redoc/{anything}` (also stage 7's S-4) | low | fixed in `4d37c8d`: "can" |
| E-4 | Spec | A value that is both under `/channels/` and has a brace gets the brace message first, then the prefix message after the operator fixes it; no test fixes the order | low | dropped: two readable errors in a row, no effect on what is refused |
| E-5 | Spec | A `{` that is not a parameter (`/docs{`) was called a path parameter | low | fixed in `4d37c8d`: "contains a brace" |
| E-6 | Spec | The build check's message read as contradictory when a route has no handler (expected and found are equal) | low | fixed in `4d37c8d` and `1bcca8e`: the message names that cause |
| E-7 | Standards | The messages said "remote-access, Host and Origin checks"; the page says "the remote gate" | low | fixed in `4d37c8d` |
| E-8 | Standards | A new lazy import of `SecretStr`, and a `SecretStr` no finding asked for | low | fixed in `4d37c8d`: the import is at the top; the value stays, with a comment (it makes M26 fail on the 401 assertion and not on an error) |
| E-9 | Standards | The docs test's docstring did not mention the anchor, link and title tests | low | fixed in `4d37c8d` |
| E-10 | Standards | "lists the ones that exist in `gated_routes`" is ambiguous | low | fixed in `4d37c8d` |
| E-11 | Standards | "Same rule for the path" in the settings table names no rule | low | fixed in `4d37c8d`, both languages |
| E-12 | Spec | The reason sentence left out DNS rebinding and said "every other route refuses" | low | fixed in `4d37c8d`, both languages |
| E-13 | Standards | zh-tw: one more 「要帶憑證」 in the Swagger UI row | low | fixed in `4d37c8d` |
| E-14 | Standards | The `{` refusal is contract surface decided at stage 6 without a challenger gate | low | dropped: the user decided it directly on a measured finding; recorded in the plan's notes |
| E-15 | Spec | The ticket's contract list said a `HEAD` gets the 401 body | low | fixed in the ticket |
| E-16 | — | `docs_url="/channels"` is accepted and `/channels/` then answers a 307 outside the guard (as stage 7's S-3) | info | dropped: the approved plan lists `"/channels"` as accepted; an input for the epic's chain analysis |

## Second delta review (F)

One fresh `harness-reviewer` invocation read `8f9a178..4d37c8d` (192 lines) on the Spec, Standards
and Security axes on 2026-12-11. It found no change of behaviour, every existing assertion on the
messages still matching, nothing on the Security axis, and the new sentence about the two
`*_requires_auth` flags true of the code. Its findings are fixed in commit `1bcca8e`, which
changes a docstring and the wording of one message under `cantus/` and page text, and was not
reviewed again; the process rows of stage 8 were rerun on it, the browser rows were not.

| Id | Axis | Finding | Sev. | Disposition |
|---|---|---|---|---|
| F-1 | Spec | The docstring said "every value with a brace"; the code tests for `{` only | low | fixed |
| F-2 | Spec | The page and the `Raises` docstring still said "contains a path parameter (a `{`)" while the message says "brace" | low | fixed: "contains a `{` (the mark of a path parameter)", both languages. The test's assertion on "path parameter" stays |
| F-3 | Spec | "has no handler to register again" does not cover a route without methods | low | fixed: "cannot be registered again as it is" |
| F-4 | Standards | After the added sentence, "they" could refer to `/tools` and `/introspection/tools` | low | fixed, both languages: "the documentation routes" |
| F-5 | Spec | "Each route then answers 404" still has the counter-examples (400 for a foreign `Host`, 403 for a remote request without auth) | low | fixed, both languages: "a request that passes the checks above" |
| F-6 | Standards | The DNS-rebinding clause was scoped differently in the two languages | low | fixed: the English follows the mirror |
