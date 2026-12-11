# T-0039 — stage 6 findings and dispositions

Review of the committed change on `tickets/T-0039/origin-and-json-block-cross-site-calls` against
base `origin/main` `7bafc69` (= merge-base), HEAD `facb2c2` (four commits; nothing staged, unstaged
or untracked). Two fresh `harness-reviewer` invocations, one per axis, read the same packet on
2026-12-11: the diffs by layer (`cantus/`, `tests/`, pages, records), the commit list and the main
session's executed checks. No reviewer had a shell: measured numbers come from the main session's
runs. The snapshot did not change while they read. The fixes below were made after both reports and
both stage-7 passes were in, and are in commit `6b9b541`; the delta review of that commit is
recorded at the end.

Dispositions: **fixed**, **moved** (to the named ticket), **dropped** (with reason). Severity as the
reviewer graded it. Nothing above medium was reported on either axis.

## Standards axis (S: documented standards and precedent; J: smells, judgment calls)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | The ticket's zh-TW section still read as at stage 4: no D14 option B, 415 before 401, advice sentences, `http`-only own origins | med | fixed |
| S-2 | Notes said N12 proves the refused `Origin` values; it fails 6 of 34, and the row's "userinfo" case is not among them | med | fixed: mutations N44, N46, N48–N51, N56, N57 added; every one of the 34 cases now fails under at least one mutation, and the Notes name which |
| S-3 | "N1 to N4 prove the validator" overstated: no mutation for `*`, userinfo, `null`, non-ASCII, port 0, unbracketed IPv6 | med | fixed: N44–N47 and N55 added (30 of the 31 invalid entries fail under N55; the thirty-first is a non-string, which pydantic's own type check rejects); the Notes are corrected |
| S-4 | Mutations that differ from the ones the approved rows name (N8, N18, N22, N40) were not declared | low | fixed: declared in the Notes, with N42 |
| S-5 | The coverage report said both "measured on this commit" and "the two lines then missing" | low | fixed: remeasured on the final tree; the report names the lines |
| S-6 | The dev-path check, `verify-project.py` and the docs build were claimed for HEAD but run on the commit before | low | fixed: every check rerun on the final commit |
| S-7 | `mutations.txt` said "plus uncommitted changes" without saying they are HEAD's | low | fixed: the final run is on a committed tree with nothing uncommitted under `cantus/` or `tests/` |
| S-8 | The contract-surface list omitted two rejected entry forms (unbracketed IPv6; a bracketed host that is not IPv6) | low | fixed |
| S-9 | Docstrings said "a `POST` to a Tool route"; the code covers every `POST` under the prefixes | low | fixed |
| S-10 | A port of 0 or above 65535 got the "add it to `allowed_origins`" advice though no entry can name it | low | fixed (same as P-2) |
| S-11 | `_origin_allowed`'s docstring left out own origins and the after-build rule | low | fixed |
| S-12 | Lines over 100 characters, against T-0038's precedent | low | fixed in `_guard.py` and `config.py`; test files are left (no rule is enforced; T-0038 E-15) |
| S-13 | `tui.md`: "the server refuses requests from web pages on other sites" overstates | low | fixed, both languages |
| S-14 | Config-cliff note credited the `Host` and `Origin` checks with what the same-origin policy does | low | fixed, both languages |
| S-15 | "Which requests meet it" omitted `::` and malformed addresses | low | fixed, both languages |
| S-16 | The P row lists the opt-out paragraph; it was not amended and the Notes did not say so | low | fixed: the paragraph now names the allowed origin; its quoted warning text stays (T-0038's D11) |
| S-17 | zh-tw: 「出路」 for "way out"; the preflight sentence read as "without asking the browser" | low | fixed: 「怎麼處理」; the sentence rewritten in both languages |
| S-18 | `test_json_only.py`'s raw-ASGI helper duplicated one that exists, without saying why | low | fixed: a comment states the difference (the other always adds a JSON `Content-Type`) |
| S-19 | The relayed-request test asserted only `calls` and skipped the own origin for the odd address | low | fixed: exact call lists; the own origin of `testserver` (`http://localhost`, port 80) is asserted |
| J-1 | The loopback-host test written twice; `_is_ipv4(host) and` redundant in `is_own_origin` | low | fixed: `is_own_origin` reads the host with one call; `host_is_allowed` (T-0038) is left as it is |
| J-2 | An origin as an unnamed tuple, read by index | low | fixed: `_Origin`, a named tuple |
| J-3 | The request-side `Origin` parser lives in `config.py`; `_guard` imports private names | low | dropped: an entry and a header must be read by one parser, and `config` cannot import `_guard` (the import runs the other way) |
| J-4 | `is_tool_call` names more than a Tool call | low | dropped: the name is kept; its docstring now states the three cases (S-9) |
| J-5 | `host_checked` derived from `origin_checked` reads as a dependency | low | fixed: both derive from `on_remote_ip` |
| J-6 | `RemoteGateAtBuild` now holds four kinds of fact | low | dropped: as T-0038's S-25; its docstring names all four |
| J-7 | Adding an allow-list setting touches five places; hosts and origins each have their own "build ∩ current" code | low | dropped: two lists, each normalised differently; a shared abstraction would be speculative |
| J-8 | `__call__` repeats a refuse block per check | low | dropped: four blocks read in order top to bottom, which is the order the pages state |
| J-9 | Build-time entries parsed on each request with an `Origin`; the header read three times on a refusal | low | dropped: a handful of entries; as T-0038's S-32 |
| J-10 | `_records`, `TOKEN`, `BEARER`, `XFF`, `OPEN`, `LAN`, `_bearer` written in both new test files | low | fixed: `test_json_only.py` imports them from `test_origin_check.py`. `test_host_check.py`'s own copies (T-0038) are left |
| J-11 | A string split in the docs test to dodge a sweep rule that would not have matched | low | fixed: written plainly |
| J-12 | The `curl` scan missed `$ curl`, `-d'…'`, `-F` | low | fixed, with assertions on the scan itself |
| J-13 | `bytes(value).decode(...)` without a reason | low | fixed: the wrapper is gone |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | A scheme containing U+017F (`httpſ://a`) passed the case-insensitive pattern and raised `KeyError` in `Settings`, in `serve()` and, for an entry appended after build, inside the guard (measured on Python 3.13.11) | low | fixed: the pattern is ASCII-only; tests for the entry, and for an entry appended after build; mutation N45 |
| P-2 | = S-10 | low | fixed: `_parse_origin` reads no port outside 1 to 65535, so such an `Origin` gets the third advice sentence; the answer (403) is unchanged. Recorded in the Notes as a narrowing of D12's "1 to 5 digits" |
| P-3 | `ftp:x`, `about:blank`, `data:…` (a scheme without `//`) get the third sentence, not the second | low | dropped: a browser sends `null` for such pages; and a rule without `//` would read `localhost:8765` as a scheme |
| P-4 | = S-16 | low | fixed |
| P-5 | The table of relayed requests did not mention that a request with an `Origin` gets 403 and a non-JSON tool call 415 before the route answers | low | fixed: one sentence above the table, both languages |
| P-6 | = S-13 | low | fixed |
| P-7 | = S-4, plus the "userinfo" case of the R\* row | low | fixed |
| P-8 | = S-19 | low | fixed |
| P-9 | = S-3 | low | fixed |
| P-10 | The escaping test had no format character that Latin-1 can carry | low | fixed: U+00AD added; mutation N53 |
| P-11 | = S-5 | low | fixed |
| P-12 | An IPv6 host is stored in its compressed spelling, which D13 and the contract list did not say | low | fixed in the records: stated in the Notes and the contract list. How Python versions other than 3.13.11 spell an IPv4-mapped address was not checked; matching is by address, not by spelling |
| P-13 | A port the ASGI server reports as text gives no own origin; decided nowhere | low | fixed in the records: a Note states it |
| P-14 | "Which requests meet it" named only a `0.0.0.0` bind; the entry form did not say IPv6 needs brackets | low | fixed, both languages (with stage 7's C-3) |
| P-15 | `protocols/tool.md`: "its responses carry two extra headers" does not hold for a refused alias request | low | moved to T-0042: untrue since T-0037's refusal, outside TR-66's page list; T-0042 writes the reference content |

## Not covered by the reviewers

No executed evidence beyond `checks.txt`; `spec.en.md` and `traceability.md` were read by the Spec
reviewer only; browser behaviour (stage 8); zh-tw pages outside the hunks this change touches.

## Delta review of the fixes (D)

One fresh `harness-reviewer` invocation read the diff `facb2c2..6b9b541` (shipped files only) on the
Standards, Spec and Security axes on 2026-12-11.

It found fixes 4 and 5 (the one-call host test in `is_own_origin`; `on_remote_ip`) identical in
behaviour to the code they replace, value by value, and found no fix that loosens a check: no
`Origin` that was refused is now accepted, and no request that met a check now skips it. Its
findings are fixed in commit `bf84303`, which changes docstrings and one comment under `cantus/`,
page wording and one test parameter, and was not reviewed again; stage 8 was not rerun for it.

| Id | Axis | Finding | Sev. | Disposition |
|---|---|---|---|---|
| D-1 | Spec | D12 says a header port is "1 to 5 digits, read as a number"; ports outside 1 to 65535 are no longer read. Observable: the advice sentence for such a value, nothing else that can be reached | low | fixed in the records: the test plan's Notes state the narrowing |
| D-2 | Standards | `_parse_origin`'s docstring dropped the "1 to 5 digits" limit | low | fixed |
| D-3 | Standards | A comment cited decision "D5", which a reader of the package cannot look up | low | fixed: it names `host_is_allowed` |
| D-4 | Standards | "its port is not a number" where the code tests for an integer | low | fixed |
| D-5 | Standards | `__call__`'s docstring still said "a `POST` to a Tool route" | low | fixed |
| D-6 | Standards | `_origin_allowed` reads its setting with `getattr`, `_host_allowed` does not | low | dropped: `Settings` always has both fields; T-0038's code is left as reviewed |
| D-7 | Security | Without the `bytes(...)` wrapper a header value that is a `memoryview` raises inside the guard (a 500) | low | dropped: the ASGI specification says byte strings, and Starlette's own `Headers` calls `.decode` the same way |
| D-8 | Security (docs) | "prefer a hosts-file name" answers the `.local` risk, not the plain-`http` one | low | fixed: `https` for a page served from another machine, both languages |
| D-9 | Spec (docs) | "another site" is looser than "another origin": a page on another port of the same host is the same site | low | fixed: the `Origin` section defines the phrase as "another origin", both languages |
| D-10 | Spec (docs) | The quickstart's "refuses the tool calls among them" overstates: an own-origin page's call is accepted | low | fixed, both languages and both copies |
| D-11 | Security (docs) | Only `redoc_url=None` was offered, without a reason, though `/docs` loads CDN scripts too | low | fixed: the reason is given and `docs_url` named. That ReDoc renders description HTML unsanitised was not verified here; the page says "may" |
| D-12 | Standards | zh-tw: 「格式錯誤的請求」 where the page elsewhere says 「格式異常的值」 | low | fixed |
| D-13 | Standards | "does not show a page another site's answers" reads awkwardly | low | fixed |
| D-14 | Spec (tests) | The `curl` scan misses combined short options (`-sd`), `--form-string`, a bodyless `-X POST`, other prompts | low | dropped: none is in use on the scanned pages; recorded as uncovered in the coverage report |
| D-15 | Spec (docs) | `MIGRATION_v0.4.0_to_v0.4.1.md` shows `curl -d` without the header | low | dropped: decided at stage 5 (earlier versions' guides are listed, not edited); listed in the coverage report |
| D-16 | Spec (tests) | No test that `serve()` raises `ValueError`, not `KeyError`, for a U+017F entry assigned after construction; `re.ASCII` on the advice pattern cannot be observed | low | first half fixed (a test parameter); second half noted: header bytes are Latin-1, so the flag there has no observable effect |
| D-17 | Standards | The full suite had not been run on `6b9b541` | low | fixed: run on `bf84303`, the final commit (2615 passed, 3 skipped), with every other check |
