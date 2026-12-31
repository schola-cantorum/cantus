# T-0038 — stage 6 findings and dispositions

Review of the staged change on `tickets/T-0038/host-check-blocks-dns-rebinding` against base
`origin/main` `1145413` (HEAD `e369dcb` holding the approved test plan; staged diff SHA-256
`073b227be5e536a7b4465d5e11802ec4af7d8ac84507b0beaec53d73e526ecd1`, nothing unstaged or untracked). Two fresh `harness-reviewer` invocations, one per axis,
read the same packet on 2026-12-11. No reviewer had a shell: measured numbers come from the main
session's runs. The snapshot did not change while they read. The fixes below were made after both
reports were in, and are in the commit that adds this file; the delta review of those fixes is
recorded at the end.

Dispositions: **fixed**, **moved** (to the named ticket), **dropped** (with reason). Severity as the
reviewer graded it. The user approved the dispositions, the dropped findings included, and the
contract additions (P-1/P-8, P-2, P-9) on 2026-12-11.

## Standards axis (S)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | Ticket still `status: processing` with stage 5 done | med | fixed: `review` |
| S-2 | The ticket's zh-TW section lacked TR-43, H2 and the CLI line | low–med | fixed |
| S-3 | Suite total, mutation controls and "the tree this commit holds" described different trees (2294 vs 2295; 125 vs 126) | med | fixed: every mutation rerun on the final tree; the coverage report rewritten from that run |
| S-4 | "27 mutations" for 28 entries | low | fixed: the count is taken from the file (34 after the fixes) |
| S-5 | M6 listed 8 of 17 failing ids | low | fixed: the runner lists every failing id |
| S-6 | Notes credited M14 to the refusal row; M8 and M12 differ from the mutations the approved rows name | low | fixed: Notes state which row each proves and the two substitutions |
| S-7 | Approved rows not fully exercised: relayed `/hooks/x`; opt-out 200 cases without an address and with `Via`; `root_path` with a token | low–med | fixed: three tests added |
| S-8 | Page and docstring stated the `include_router` blind spot as unconditional; older FastAPI flattens included routers | med | fixed: "on current FastAPI versions … may get" on the pages; the docstring says "on current FastAPI" |
| S-9 | Config-cliff note: "remote ones too if you set the opt-out" is partly false for relayed requests | low–med | fixed, both languages |
| S-10 | `RequestGuard.__call__` docstring described only the remote gate | low | fixed |
| S-11 | `credential_accepted` was a new unlisted public name | med–low | fixed: private, `_credential_accepted` |
| S-12 | The CLI line says `0.0.0.0` is refused even when it is in `allowed_hosts` | low–med | fixed: no line then (see P-2) |
| S-13 | `config.py` comment on `allowed_hosts` inaccurate | low | fixed |
| S-14 | `_settings_error_text` docstring narrower than its behaviour | low | fixed: the docstring says the sentence goes on every `SettingsError` |
| S-15 | "adding a tunnel's public name while auth is none lets in every request" overstated | low | fixed: conditional on an unmarked relay or the opt-out |
| S-16 | Quickstart and channel pages omitted "unless the tunnel's name is in `allowed_hosts`" | low | fixed, both languages |
| S-17 | Module docstring omitted two H2 conditions | low | fixed |
| S-18 | Kelvin sign accepted through `.lower()` | low | fixed (see P-10) |
| S-19 | zh-tw 「稱呼伺服器」 reads unnaturally | low | fixed: 「`Host` 必須是允許的名稱」 |
| S-20 | Commit message says 「合約」 where 「契約」 is also common | low | dropped: both are in use in Taiwan and the commit is made |
| S-21 | Ticket AC cites `serve.md:109` and `:299`, stale since T-0037 | low | fixed: a Comment gives the current lines; the AC text is stage 4's and is left as written |
| S-22 | Helpers copied from `test_remote_access.py` while others were imported from it | med | fixed: `_recording_app`, `_client`, `_app_with_websocket` are imported; `_asgi_request` stays, with a comment on how it differs |
| S-23 | A third hand-written ASGI scope in the legacy test | low | dropped: `tests/legacy/` files stand alone so they can be deleted with the aliases |
| S-24 | `_credential_demanded` named the opposite of what it answers | med–low | fixed: `_relayed_exempt` |
| S-25 | `RemoteGateAtBuild` now also holds `allowed_hosts` | low | dropped: renaming it touches T-0037's records and tests for no behaviour; its docstring names all three facts |
| S-26 | `_Escaped` marker type is an implicit protocol | low | dropped: one producer, one consumer, both in `_guard.py`; T-0039 can revisit when it adds two more header fields |
| S-27 | Two keyword arguments on `log_value` with one caller | low | dropped: same reason as S-26 |
| S-28 | Repeated expressions in `_guard.py` | low | fixed: `_forwarding_text`, `_built`. The `Host`-value collection stays separate from `header_log_value` (one decides, one describes) |
| S-29 | `owner: Any` | low | dropped: `_guard.py` avoids importing FastAPI's application type, as before |
| S-30 | Comment implied the scope copy is required by Starlette | low | fixed: the comment says a matcher may write into its scope (FastAPI's included router does) and who reads `scope["route"]` |
| S-31 | `route.matches` and the credential check run outside Starlette's error middleware | low | dropped: an exception there reaches the ASGI server as a 500, as any error in the guard would; no route class in cantus raises from `matches` |
| S-32 | `_ipv6_entries` parses the entries on each bracketed request | low | dropped: a handful of entries, only for bracketed `Host` values |
| S-33 | Validator placed between field groups | low | dropped: it sits next to its field |
| S-34 | CLI fixture left `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE` set | low | fixed |
| S-35 | Test path `/included-nowhere` misleading | low | fixed: `/no-such-path` |
| S-36 | Test module docstring omitted AC-01 (H2) | low | fixed |

## Spec axis (P)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| P-1 | `allowed_hosts` accepted IPv6 entries with a zone identifier, whose text may hold a space or `/` (measured: `"[::1% ]"` accepted) | med | fixed: an entry containing `%` is rejected. **Contract addition to D6** |
| P-2 | D7's line is untrue when the operator put `0.0.0.0` in `allowed_hosts`, which D7 itself suggests | low–med | fixed: the line is not printed when the bind address is an `allowed_hosts` entry. **Contract addition to D7** |
| P-3 | = S-15 | low | fixed |
| P-4 | Documentation-routes paragraph omitted the credential way out | low | fixed |
| P-5 | "unless the request carries a credential" does not hold under the opt-out | low | fixed: the page says only `allowed_hosts` applies there |
| P-6 | "prints that address" wrong for `::` | low | fixed |
| P-7 | Rule 2 applies only to apps built with auth on; D9's wording does not say so | low | fixed in the records: Notes and the docstring state it. Behaviour kept (stricter; settings after build only tighten) |
| P-8 | `Host: [::1%eth0]` passed as loopback (measured) | low | fixed: a zone identifier in a `Host` literal is refused. **Contract addition to D5** |
| P-9 | `serve()` used an `allowed_hosts` value assigned after construction without validating it | low | fixed: `serve()` checks the list again and raises `ValueError` naming `allowed_hosts`; the guard compares lower-cased entries and ignores a value that is no longer a list |
| P-10 | Kelvin sign lower-cased into an accepted name | low | fixed: the name pattern is ASCII before lower-casing |
| P-11 | = S-7 | low | fixed |
| P-12 | = S-3 | low | fixed |
| P-13 | = S-11 | low | fixed |
| P-14 | The JSON-list sentence is added to every `SettingsError`, a student's own `BaseSettings` included | low | dropped: such an error is also a structured variable that is not JSON, and the sentence's example names a cantus variable only as an example. pydantic-settings at its floor stays unverified (test plan) |
| P-15 | = S-34 | low | fixed |
| P-16 | For a server bound to `::1` the local advice names `http://127.0.0.1` | low | dropped: the same sentence names `http://localhost`, which reaches a `::1` bind; the wording is the user's (D8) |
| P-17 | Other spellings of the unspecified address printed no line | low | fixed: any literal `ipaddress` reports as unspecified |
| P-18 | A WebSocket route that lists `require_auth` would have been exempt by rule 1 | low | fixed: rule 1 applies to HTTP requests only, as D9 says |
| P-19 | No 401-versus-400 table; no word on `dependency_overrides`; entry forms incomplete | low | fixed, both languages |
| P-20 | "keeps it from reading the answers" credits the `Host` check with what the same-origin policy does; the opt-out text still names DNS rebinding | low | first half fixed (the sentence now says the check stops DNS rebinding); second half dropped: D11 keeps the warning text |

## Not covered by the reviewers

No executed evidence beyond `checks.txt`; fastapi other than 0.166.0 and pydantic-settings 2.4;
stage 8. T-0037's test plan was read by the Standards reviewer only through this ticket's citations.

## Delta review of the fixes (D)

One fresh `harness-reviewer` invocation read the diff between the reviewed snapshot and the fixed tree
(shipped files and records separately) on 2026-12-11, against the findings above. Its findings are
fixed in the commit that follows `a4d7169`, together with the stage-7 changes
(`review/security-T-0038.md`); that commit's changes to shipped files were reviewed in turn, as
recorded below.

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| D-1 | M2, M31 and M32 were run before the last CLI test was added, so "rerun on the final tree" was untrue | med | fixed: all 41 mutations run after the last test was written; the records take their numbers from that run |
| D-2 | Ticket said M30 → 4; the file says 5 | low | fixed |
| D-3 | "`:109` and `:320`" was already stale | low | fixed: `:330` |
| D-4 | `checked_allowed_hosts` was a new unlisted public name | med–low | fixed: `_checked_allowed_hosts` |
| D-5 | `serve()`'s docstring and the page did not mention the new `ValueError` | low | fixed |
| D-6 | `::ffff:0.0.0.0` counts as unspecified on recent Python and printed a URL that cannot connect | low | fixed: no line for an IPv4-mapped literal (measured on 3.13.11: it was printed) |
| D-7 | `--host 0` prints no line | low | dropped: `0` is not an IP literal; with auth `none` the start is refused all the same |
| D-8 | `_unspecified_bind_hint` docstring narrower than its behaviour | low | fixed |
| D-9 | The 401-versus-400 table held only for an app built with auth on and a marked request | med–low | fixed: the sentence above the table states its scope and what the other cases get, both languages |
| D-10 | Module docstring and "Routes you add yourself" did not say rule 1 is HTTP only | low | fixed |
| D-11 | The ticket's zh-TW section contradicted D7 and lacked the stage-6 additions | low | fixed |
| D-12 | One docstring line of about 145 characters | low | fixed |
| D-13 | No mutation for the `%` rule in `config.py` or the guard's lower-cased comparison; M2's mechanism changed | low | fixed: M34, M35; the test plan's notes explain M2 |
| D-14 | P-14's reason may not hold if `SettingsError` has other causes | low | dropped: the stage-7 false-positive pass read pydantic-settings' source (2.14.1, from another environment; this ticket measured 2.16.4): the message holds the field and source names only, and is raised when a structured value fails to parse |
| D-15 | With the opt-out, an invalid `allowed_hosts` was refused after the opt-out warning had been emitted | low | fixed: checked first (M40) |
| D-16 | S-30's disposition quoted words the comment did not contain | low | fixed: the docstring now says "FastAPI's included router does" |
| D-17 | `config.py` comment said relayed requests meet the check, without the exemptions | low | fixed |

## Second delta review, of commit `77e6a51` (E)

One fresh `harness-reviewer` invocation read the diff `a4d7169..77e6a51` on 2026-12-11 on the
Standards, Spec and Security axes. It found no address for which a request skips both the remote
gate and the `Host` check (`arrived_on_remote_ip` implies `remote_by_address`, so the gate always
runs first), proved that cutting a value to 201 characters before escaping leaves every record
unchanged, and found the `try/except` in the route lookup fail-closed. Its findings are fixed in the
commit that follows `77e6a51`; stage 8 was rerun on that commit.

| Id | Axis | Finding | Sev. | Disposition |
|---|---|---|---|---|
| E-1 | Spec | The ticket's contract list held a literal no-break space where it meant to show its escape | med | fixed: `\u00a0` |
| E-2 | Security | `arrived_on_remote_ip` left IPv4-mapped addresses to the Python version | low | fixed: judged by the IPv4 address; not observable on the Pythons measured (test plan notes) |
| E-3 | Spec | The Unix-socket sentence omitted `0.0.0.0`, malformed addresses and the auth-on condition | low | fixed, both languages |
| E-4 | Spec | The sentence above the table did not say the request arrived on loopback | low | fixed, both languages |
| E-5 | Standards | "anyone behind a reverse proxy" reads as the back-end side | low | fixed: "anyone who reaches the server through …", both languages |
| E-6 | Standards | Four docstrings or comments behind the code; `_relayed_exempt`'s name narrower than its scope | low | docstrings and comments fixed; the name is kept, its docstring states the scope |
| E-7 | Spec | No assertion on which advice an odd-address request gets | low | fixed: a test and M41 |
| E-8 | Security | For a Unix socket the local advice names URLs that cannot reach it; the `host` record has no address field | low | dropped: the record's fields are the user's D8; a Unix-socket server is outside what `cantus serve` starts |
| E-9 | Standards | An inert `noqa`; the swallowed exception is not logged | low | fixed: the `noqa` is gone and a comment says why nothing is logged there |
| E-10 | Spec | The white-space escaping also changes the path in T-0037's `remote` record | low | accepted: the ticket's contract list states the addition for every refusal record; T-0042 writes it up |
| E-11 | records | The security report's placeholder and one unclear phrase | low | fixed |
| E-12 | records | D-14 did not name the version read | low | fixed |
| E-13 | Spec | The breaking scope of SEC-3 omitted a Unix-socket server behind a proxy | low | fixed in the ticket's contract list |
| E-14 | Standards | The `.local` warning sat beside a `dev.local` example; awkward zh-tw wording | low | fixed: the sentence says to prefer a hosts-file name and names the example, both languages |
| E-15 | Standards | A few lines over 100 characters | low | dropped: no line-length rule is enforced (`E501` is not selected) |

## Third delta review, of commit `4e86a9a` (F)

One fresh `harness-reviewer` invocation read the files `4e86a9a` changed on 2026-12-11 (no diff
file; the old code as quoted to it) on the three axes. It compared `arrived_on_remote_ip` before and
after for every address shape: the only difference is `::ffff:0.0.0.0` on older Python patch
releases, which now keeps the `Host` check. Nothing above P2. Its findings are fixed in the commit
that adds the stage-8 records; that commit changes tests, page wording and docstrings only, and was
not reviewed again (the ticket's stage-8 comment says so).

| Id | Axis | Finding | Sev. | Disposition |
|---|---|---|---|---|
| F-1 | Security | No test for a loopback connection address other than `127.0.0.1` with a forwarding header | low | fixed: four addresses and M42 |
| F-2, F-3 | Spec | "treated like one through a relay" suggested the relay advice and read as covering loopback; the English list read as complete | low | fixed, both languages: "neither a loopback address nor the IP address of a remote connection (for example …)", "under the same rule"; the log paragraph says "a request that carries a relay's header" |
| F-4 | Standards | Two docstring lines over 100 characters, against D-12's precedent | low | fixed; `_guard.py` has no line over 100 characters now |
| F-5 | Standards | Awkward sentence about `.local` names in both languages | low | fixed. Whether a hosts-file entry wins over mDNS for a `.local` name on every system was not checked |
| F-6 | records | The coverage report named the wrong commit | low | fixed |
| F-7 | records | The security report understated what `4e86a9a` changed | low | fixed |
| F-8 | records | M41's claim was wider than what it proves | low | fixed |
| F-9 | records | The coverage report did not carry the "no mutation for the IPv4-mapped line" note and counted six odd addresses | low | fixed |

