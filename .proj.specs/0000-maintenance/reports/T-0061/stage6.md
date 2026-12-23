# T-0061 stage 6

Two fresh `harness-reviewer` runs on commit a42a653 (base 970c999), 2026-12-23. High 0. "Fixed" means in the commit that
adds this file, unless another is named. The page of each finding is the one it was reported on.

## Standards (medium 6, low 15)

| Finding | Disposition |
|---|---|
| M1 CHANGELOG "the previous known issue" now points at the new entry | fixed: named by its content, and the proxy case added |
| M2 `NO_PROXY=…` typed as written sets no exported variable | measured (`extra2_cases.py`), fixed: the full `export` command; PowerShell and cmd forms in the CHANGELOG, marked as not run on Windows |
| M3 the ticket's zh-TW section says "or" where the CHANGELOG asks for both | fixed |
| M4 `tui.md:89` contradicts `:38` and `:52` | fixed, after the coordinating session added both lines to the scope; measured with `tabs_cases.py` |
| M5 no stage-5 and coverage tables | fixed |
| M6 the TUI warning packs in too much and does not say why `localhost` | fixed: a list, with the reason |
| L1 the new known issue names no release for a fix | dropped: no release has been decided for the code side |
| L2 "see the next item" is unclear in a nested list | fixed |
| L3 two entry titles do not cover their content | fixed |
| L4, L5 lowercase `no_proxy` only in the CHANGELOG; mixed case of names unexplained | fixed |
| L6 the note comes after the commands | dropped: the examples are safe as written without a proxy, and the note names the calls it covers |
| L7 `localhost` in `/tools`, `/events`, `/health` examples | `/tools` and `/events` fixed; `/health` in the quick start runs with auth off |
| L8 「聽在」 | fixed: 「監聽」 |
| L9 clumsy English sentence | fixed |
| L10 advice repeated on several pages | dropped: each page is read alone |
| L11 the 0.7.1 guide mentions only `[::1]` | fixed |
| L12 whether the user has seen the challenger's report | the coordinating session shows it to the user |
| L13 `floor.py` belongs to another ticket | kept, its purpose now stated in `measurements.txt` |
| L14 the scripts are hard to rerun | how to rerun them is now stated; the style is left |
| L15 order of the comments, "one sentence" | fixed |

## Spec (medium 3, low 12)

| Finding | Disposition |
|---|---|
| F1 `export` missing | as M2 |
| F2 the crash entry does not mention lowercase `no_proxy` | measured (a bad `no_proxy` with a good `NO_PROXY` crashes and prints the token), fixed |
| F3 lowercase `no_proxy` wins, not said on the pages | measured for `curl` too, fixed |
| F4 "the previous known issue" | as M1 |
| F5 a password in `--url` goes to the proxy or `[::1]` without `--auth-mode` | measured, fixed |
| F6 the `https://` sentence is too general | fixed: a proxy that forwards and does not decrypt |
| F7 no advice for a server on the LAN | fixed in the CHANGELOG |
| F8 the guides do not mention the proxy | 0.7.1 guide T1 fixed; the 0.4.1 guide is history (its two changed hosts were restored before the PR) |
| F9 "`localhost` works too" against AC 2 | fixed: "Do not write `localhost`" |
| F10 `tui.md` does not say that the system proxy was simulated | dropped: the page says "can" and links the CHANGELOG, which says so |
| F11 "`NO_PROXY` alone is not enough" depends on its value | dropped: the sentence gives the value it is about |
| F12 the ticket claims more than was measured for a password in `--url` | fixed in the ticket |
| F13 AC 5 has no record yet | stage 8 follows |
| F14 `serve.md` does not ask readers of the old examples to change the token | dropped: the page describes the current commands; reported to the coordinating session |
| F15 the details are in Chinese only | the English pages now carry the command and the reasons; the changelog stays Chinese |

## Delta review of ac04b9d (Spec first, then Standards; medium 3, low 11)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| M1 the crash advice can drop a LAN host from `NO_PROXY` | fixed: keep existing hosts, add the host of `--url` |
| M2 `/health` still uses `localhost`, and the reader is told to add the header | fixed |
| M3 the quickstarts leave out the proxy, and "so" does not follow | fixed |
| L1, L2 "filters nothing", "shows whatever a server sends" are too strong | fixed |
| L3 the guide's proxy sentence lacks `http://` and system settings | fixed |
| L4 the English pages send Windows readers to a Chinese changelog | fixed: the commands are on the TUI page; the guide and the quickstarts link there |
| L5 a LAN server was not measured | fixed: the sentence now gives only the rule that was measured, the host must be listed |
| L6 the TUI page has no advice for a server on another computer | fixed |
| L7 `all_proxy` and the shell are not named | fixed |
| L8 `export` replaces an existing list | fixed |
| L9 a colon left hanging | fixed |
| L10 `serve.md:472` says the Inspector shows only the redacted summary; `tui.md:3` sounds carefree | the first fixed; the second is about keystrokes and is outside the lines agreed for that page, reported |
| L11 the cross-reference names half an entry; the known issues have no anchor | the first fixed; the second dropped, the heading changes at the release |

## Delta review of 0041de8 (Spec and Standards; high 1, medium 3, low 12)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| S1 high: the quickstart fails at step 5, no OpenAI SDK | measured (`qs5.py`), fixed: `"cantus-agent[openai]"` in the first install |
| S2 "keep the existing `NO_PROXY`" keeps the IPv6 range that crashes the TUI | fixed: take such ranges out |
| S3 the quickstarts promise crash advice the TUI page does not have | fixed: the TUI page has it |
| S4 PowerShell may refuse the activation script | fixed as advice to use cmd; not tested |
| S5 "the TUI then shows it" | fixed: "can" |
| S6 "as it is" | fixed |
| S7 the click on a framed `/docs` was not run | fixed: the page says so |
| S8 `[::1]` was not measured with `api-key` | dropped: both modes use one client and differ in one header (read) |
| S9 the command that overwrites comes before the advice to add | fixed on the TUI page; on the serve page the advice follows the command |
| S10 `uv venv` may pick a Python older than 3.10 | dropped: not observed, and the page lists 3.10 as a requirement |
| S11 `pip install` blocks on the TUI and serve pages do not work in an environment made by `uv venv` | outside this ticket's lines, reported |
| S12 the 0.7.0 advice lacks quotes and the version | fixed |
| D1 "two names" is ambiguous | fixed |
| D2 the anchor with a dash breaks on GitHub | fixed: explicit id on both pages |
| D3 「框架」 | fixed: `iframe` |
| D4 "publish" | fixed: "offer" |

## Delta review of 7a72c42 (Spec and Standards; high 0, medium 3, low 10)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| P1 a kept `[::1]` in `NO_PROXY` crashes the TUI as well | measured (`extra3_cases.py`), fixed: the advice is now to replace the value in this terminal, the form that was measured |
| P2 the English list of crash causes reads as complete | fixed: "include", and the broken redirect added |
| P3 "two ways" contradicts the own-origins paragraph | fixed |
| P4 no warning beside "unset or correct" | fixed |
| P5 `include_router` can start with the default lifespan | measured (`outer.py`): with `app.state.channels` set it starts and runs the Tool; fixed |
| P6 a token written into the student's page | fixed: never write it into a page (advice, not measured) |
| P7 "hides nothing" | fixed |
| P8 the CHANGELOG gives the command before the advice on an existing value | fixed by P1's change |
| P9 two crash causes are not in `measurements.txt` | measured and added |
| P10 the TUI page does not say to change the token | fixed |
| Q1 `{#enabling-api-key}` does not work on GitHub | holds on the site only, like every explicit id on that page; the disposition of D2 above is limited to that |
| Q2 hard sentences | two reworded; `html.escape` named as Python's; "lifespan" stays, it is uvicorn's option |
| Q3 「占用」, 「框架」 in the ticket | fixed |

## Delta review of d4da089 (Spec, then Standards; high 0, medium 1, low 10)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| M1 "add the host" crashes the TUI for an IPv6 address in brackets | measured (`extra4_cases.py`: with brackets it crashes, without it runs), fixed |
| L1 "does not look for secrets, so" is the wrong reason | fixed |
| L2 the warning about a working proxy lacks `http://` | fixed |
| L3 a bad `NO_PROXY` with an `https://` server has no advice on the TUI page | dropped: the CHANGELOG entry the page links to has it |
| L4 `SSL_CERT_FILE` "unset" only | fixed: correct or unset |
| L5 the broken redirect printed the credential with `api-key` only | dropped: it is listed as a cause of the crash, and the CHANGELOG has the difference |
| L6 the serve page does not say to add another host | fixed |
| L7 the test result does not cover "never write the token into a page" | fixed: a sentence of its own, with the reason |
| L8 `text/plain` was not measured with `app.state.channels` set | measured (`outer2.py`): the Tool ran |
| L9 wording | fixed |
| L10 the ticket: "two ways", 「聽在」, a missing section here | fixed |

## Delta review of 526fa3f (Spec and Standards; high 0, medium 0, low 5)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| L1 "add its host" does not say to both variables | fixed on the serve page, the TUI page and in the CHANGELOG |
| L2 the serve page lacks "without its brackets" | measured (`extra5_cases.py`: with brackets `curl` sends the token to the proxy, without them it does not), fixed |
| L3 which variables to unset became unclear | fixed: those that do not work |
| L4 an unbracketed IPv6 host was measured only for the crash | measured with a server on `[::1]`: the proxy is skipped |
| L5 「伺服器」 and 「方括號」 | fixed in the new sentences |

## Delta review of 6b4eead (high 1, conditional; low 2)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| F1 high, conditional: "a proxy variable that does not work" lets a reader keep a SOCKS proxy that works elsewhere, and the TUI crashes with the token on screen | fixed: any proxy variable the TUI cannot use, such as a SOCKS proxy (measured before, `extra_cases.py`) |
| F2 "both values" is unclear | fixed: the two variable names |
| F3 the two halves were measured separately | dropped: `extra2_cases.py` covers both names, `extra5_cases.py` the brackets |

## Delta reviews of 9a5907f (low 5) and 352a31f (medium 1, low 4)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| 9a5907f-1 the crash advice alone can turn a crash into a leak | fixed: it points to the `NO_PROXY` item |
| 9a5907f-2 "in bash or zsh" is too narrow for `no_proxy` | fixed: macOS and Linux; other shells were not run |
| 9a5907f-3 a server on another computer was not measured | holds: `extra5_cases.py` used `[::1]` on this computer; the rule is in httpx's code (read) |
| 9a5907f-4 a non-ASCII host name in `NO_PROXY` may crash the TUI | dropped: read, not measured, rare |
| 9a5907f-5 wording, a missing comma | fixed (the comma in 352a31f) |
| 352a31f-F1 "`serve()` stores nothing itself" is false: it keeps runs in memory for `/introspection` | fixed: nothing goes into this store |
| 352a31f-F2 setting the other server's token in the same shell overwrites your own | fixed: another terminal |
| 352a31f-F3 `--auth-mode none` sends nothing | fixed |
| 352a31f-F4 "do so" refers to the wrong thing | fixed |
| 352a31f-F5 the link lands on the section, not on the note | dropped: it is the right section |

## Delta review of aeef7be (low 2), the last one before the PR was opened

| Finding | Disposition |
|---|---|
| L-1 `tui.md:100` "once the server is exposed publicly" can read as expose first, auth later | open when the PR was opened; fixed in e2e2bcd |
| L-2 `tui.md:94` sends the reader to a new terminal, where `NO_PROXY` of `:92` is not set | open when the PR was opened; measured (`extra6_cases.py`: the token goes to the proxy, also after repeating the command of `:92` without that server's host), fixed in e2e2bcd |

The verification of PR 108 by the coordinating session (two agents, no P0 or P1) asked for both, and for the corrections to
the ticket and `stage8.txt` made after it.

## Delta review of e2e2bcd (medium 1, conditional; low 2)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| F1 the new sentence names `NO_PROXY` only, while a lower-case `no_proxy` wins | fixed: the host goes into every value of the command |
| F2 a new terminal can bring back a SOCKS variable or a bad `SSL_CERT_FILE` | fixed: repeat the steps of the first two items |
| F3 "does not apply there" is too absolute, a terminal can inherit values | fixed: the statement is gone |

## Delta review of 56e6325 (medium 1, conditional; low 2)

"Fixed" here means in the commit that adds this section.

| Finding | Disposition |
|---|---|
| M1 「前兩項」 can mean the two items just above | fixed: both items are named by their titles, in both languages |
| L1 "every value" is unclear | fixed: the rule of `tui.md:92` for a server on another computer applies, which names both variables |
| L2 the host is needed for `http://` only | fixed the same way: that rule is about `http://` URLs |

## Delta review of 737c4c9 (low 1)

| Finding | Disposition |
|---|---|
| L-1 (low confidence) a reader could take the command of `tui.md:92` as meant for their own computer only, and add the host to an inherited value | dropped: `:94` asks for the whole item again, and `:92` says not to append to the old value |
