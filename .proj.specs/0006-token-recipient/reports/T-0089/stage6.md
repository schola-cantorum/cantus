# T-0089, stage 6: the reviews and what became of each finding

Five fresh `harness-reviewer` contexts on `c129297` (diff against `508adf4`), 2026-12-30: **S** Spec, **D** Standards, **N** a reader of the product diff `v0.7.2..main` who was not shown the author's list (row 12), **P** the pages of TR-71 in both languages (row 14), and later **F**, the fixes. No P0.

## P1

| ID | Finding | Disposition |
|---|---|---|
| S-1 | The table of risks quoted a sentence of the question as the user's answer | fixed in `risks.md` and OQ-027: the answer was 「都照建議並核准合入」 |
| S-2 | Three cells say "accepted" without a record | fixed: what was told with #148, #152 and #153 stands in `risks.md`, as the coordinating session relayed it. For `FetchResult.data`, widgets and clients of one's own (half of risk 5) there is none: the cell says so, and **it is named to the user with this ticket's merge** |
| S-3, N-9 | A1 says that 0.7.2 draws a dashboard again after `q` | right, run on both builds (`twice.txt`): after `q` neither draws again, after a crash 0.7.2 does. Both records changed. Sibling: T-0085's list, number 10, says it rightly |
| S-4 | Five items of the lists stand in no record (85/7, 88/5, 88/6, 88/8, 88/9) | fixed in C8, each held by a test |
| D-1, S-7 | A heading says that the token goes only where the user wants | fixed: "less likely to go to the wrong place", and the known risks are named there |
| D-2 | No `mutations.txt` for row 18 | fixed: run on the clean commit |
| D-3 | T-0099 says that every port with zeros is passed over | fixed: only one of more than five digits. The records said it rightly |
| N-1 | `dev`, and with it `all`, asks for newer packages; no record says so | fixed: CHANGELOG and I1. A new test compares every version in I1 with `pyproject.toml` |
| P-1 | On the serve page the warning about proxies comes after the first `curl` with a token | fixed in both languages, with a pointer at the two later places. Older than this epic |
| P-2 | The serve page does not say that a 0.7.2 log at `INFO` can hold channel tokens | fixed |

## P2

| ID | Finding | Disposition |
|---|---|---|
| S-5, N-10 | `[::ffff:127.0.0.1]` is this computer too | fixed in C1 |
| S-6 | A word that can be read as "connection refused" | fixed |
| S-8, D-5 | Risks 4, 9, 11 and 17 are not held by a test | fixed |
| S-9 | "What stays a risk" leaves out what is not masked, and two dashboards | fixed: a line that leads there |
| S-10, N-11 | Encoded tokens are found in messages | fixed in C7 |
| S-11 | "Before the pull request" can be read as 0.7.2 | fixed, with the commit, and the numbers of the CI log itself: 2.047 s and 2.031 s, run 52494537828 |
| S-12 | "J2 ended" says too much | fixed |
| D-4, D-6 | Versions compared with the test's own words only; mutations without the message, and none for a word that stands elsewhere | fixed: each mutation has its message, and there is a third kind; the number of the final run is in `mutations-records.txt` |
| D-7, D-9 | Records from a commit with changes; no path in `guide-blocks.txt` | run again on the clean commit. The hash of the wheel is in `stage8.txt` |
| D-8 | **Departure from the plan:** rows 1 to 8 are R, but texts and tests were written together, and the red run came afterwards | right. `red-green.txt` is a run of the new tests on the texts before them: 82 fail. Most fail because the guide does not exist, which says little about a single sentence; the mutations are the proof |
| D-10 to D-15 | Names in tests; wording; a missing link; paths in T-0099 | fixed |
| N-2, N-3, N-4, N-5, N-6, N-7 | The dict for Anthropic's memory tool; the MCP adapters; when Gemini's SDK still runs functions; `main(["serve"])`; tests that catch requests for `localhost`; a key that cannot sign | fixed: named. The first three are other tickets' (#144, #146); this ticket writes the CHANGELOG, so they are said here |
| N-8 | A model with a lower limit may refuse 16,000 | not checked against real models. M1 says to give a smaller `max_tokens` for such a model |
| P-3 to P-11 | A warning on 0.7.2 use; which program to close first; two dashboards; `ws://`; a cancelled request; a login and a proxy; the flag is not shown; version labels; `llms.txt` | fixed, both languages |

## Other departures

- T-0086's ticket, plan and `ticket-rules.md` got dated corrections here, although they are another ticket's: AC-16 belongs to the epic, and the plan says so.
- The IDs S4 and M1 and the kinds of the entries are as the plan has them; C2 and C3 have a series as planned.
- Row 5 names "prose: the others"; the lists stand in the test.

## Reviews of the fixes

**First** (F), on `c129297..b781fda`, Spec and Standards: no P0, 2 P1, 7 P2.

| ID | Finding | Disposition |
|---|---|---|
| F-1 (P1) | This file said "fixed" of records that were not there yet | right: they were made on the clean commit afterwards |
| F-2 (P1) | Two new bullets in front of an old one changed what "this risk" meant there | fixed; the old bullet says its subject itself now |
| F-3 to F-8 | The heading of A1; what a limit costs, and that an `Agent` has no place for it; the Chinese page led to the wrong section; two dashboards missing in the CHANGELOG; "refusal" in English; a missing "otherwise" | fixed |
| F-9 | Sentences added on the pages had no test | fixed: `_SAID_SINCE_T_0089`, and the order of the warning on the serve page |

**Second** (B), on `b781fda..ce1a38c`, with the check of the security candidates (`../../review/security-T-0089.md`): no P0, 2 P1, 8 P2.

| ID | Finding | Disposition |
|---|---|---|
| B-1 (P1) | `ExitOnForwardFailure=yes` alone does not help: without the address `ssh` binds `[::1]` and goes on | right, measured (`ssh_forward.txt`); the whole command stands at all four places, and tests hold it |
| B-2 (P1) | The reading of two reopening conditions was not true to the guide's text | fixed: the guide names no proxy's address any more; the reading about a login is put to the user with the merge |
| B-3 to B-10 | Neighbouring sentences; tokens in examples; the teacher's paragraph; a tunnel is a public one; three tests too weak | fixed |

**Third** (L), on the texts and tests of `ce1a38c..9e530df`: no P0, 1 P1, 4 P2.

| ID | Finding | Disposition |
|---|---|---|
| L-1 (P1) | A1 leads to its own example, which gives two apps the same token | fixed with the reviewer's words: it leads to N2 |
| L-2 to L-4 | Three sentences whose neighbours had changed | fixed with the reviewer's words |
| L-5 | `ssh` with the address and without the option was not tried | tried: it goes on (`ssh_forward.txt`) |

**Fourth**, on `dd5a675`: right, no P0, no P1. One P2, that A1 no longer points to its own example: taken with the reviewer's words, and not reviewed again. The user is told the count: four reviews of the fixes, and the security pass.

## After the pull request was opened

The coordinating session had #156 checked by two fresh readers at `bd16b48`. No high finding, two medium.

| ID | Finding | Disposition |
|---|---|---|
| C-1 (medium) | "Linux x86_64" can go from both records and no test fails | fixed: held in both |
| C-2 (medium) | The condition on the flag, "a network that you run yourself", can go and no test fails | fixed: held in the introduction and in C1, and its counterpart in the CHANGELOG |
| C-3 | "A proxy gets the login also when the address has no host" is false. It came from C-08 of `security-T-0086.md`, which nobody had run | right, measured here on Python 3.13 and 3.10, on the build with httpx 0.29.0 and 0.27.0 and on 0.7.2 with 0.29.0 (`login_without_host.txt`; the coordinating session ran 0.7.2 with 0.27.0 and 0.28.1): the proxy gets a connection and not a byte. `http://user:12345` does reach it. Corrected in the guide, both TUI pages, OQ-027 and `risks.md`; the user's question stays as it was, with a note. The record of T-0086 stays |
| C-4 | With the other program on `0.0.0.0`, `ssh` goes on without a warning | right, measured (`ssh_forward.txt`). The texts now speak of `127.0.0.1` with that port only |
| C-5 | Risks 5 and 6, the alias and "8.2.8 does not" are not held | fixed: 5 and 6 in both records, the other two in the guide |
| C-6 | Records: the five bullets, where the suite ran, the control of one timing case, an old number | fixed in the plan, `stage8.txt` and above |
| C-7 | The reading of risks 9 and 16 was too kind to itself | fixed: by the letter the condition is met; the risk is unchanged, and the user is told |
| C-8 | "After version 0.7.2" on channel pages | fixed. The test of version sentences looks for it now, and found three more places |

**Fifth review of the fixes** (H), on `bd16b48..bbbd600`: no P0, 1 P1, 5 P2.

| ID | Finding | Disposition |
|---|---|---|
| H-1 (P1) | The note at point 5 gave a sentence of the draft as what the user accepted | fixed: it says that the table was a shortened one, and who says what stood in it |
| H-2 | `http://user:12345` reaches a proxy only when the password can be a port | fixed at three places |
| H-3 | The new words on `ssh` are held in the guide only | fixed: also on both TUI pages and in the CHANGELOG |
| H-4 | `mutations-records.txt` was the run before | replaced by the run on the clean commit |
| H-5 | Which httpx ran on which version | fixed, above |
| H-6 | This review was not recorded, and the count was four | fixed |

**Sixth**, on `11259df`, the fixes of the fifth: right, no P0, no P1. One P2: the new condition on the password has no test. Fixed with the reviewer's three strings and proven by the mutations; not reviewed again. The user is told the count: six.
