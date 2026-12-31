# T-0089: the objections of `harness-challenger` to draft 1, and the answers

2026-12-30. Verdict: conditional. It read the files and ran nothing; T-0088's list was not on this branch.

| # | Objection | Answer |
|---|---|---|
| O1, blocking | Epic 0005's ended criteria (K2-7) and K2-4 have no row; V2-11 has no number | right: row 17, and "What the harness is" in the full run |
| O2 | An entry can be missing in the CHANGELOG, or a sentence that `ticket-rules.md` wants, and all tests pass | right: row 4 has them, each with a mutation |
| O3 | "Changelog only" hides changes that break something: proxy addresses of Google Chat, `stop_reason` of Gemini | right: entries S4 and M1; what stays in the changelog only has its reason |
| O4 | The question to the user went by words that nobody had found yet | right: the words first; what has none is asked too. The answer of 2026-12-30 has its question and where it stands |
| O5 | Whether a failure on 3.15 is accepted is the user's, not the coordinating session's | right, changed. The control and T-0088's build have run on 3.15 since: as on 3.13 |
| O6, blocking | The question leaves out what the ticket wants said about Textual 8.2.8 and the vote | right: both in the table and in the question |
| O7, blocking | Two points of the question sound milder than the table; C-08 is missing; no reason, no consequence | right: the question is a table of who gets what, with reason, consequence and when to look again. C-08 is in risk 9. (Later measured: it does not reproduce; `login_without_host.txt`) |
| O8 | Nothing checks that each risk stands on a page | right: row 4 |
| O9 | The table of known issues claims too much about `https` proxies and about a login | right, corrected |
| O10 | `x.localhost`, `timeout` under 2 s and the log line are missing | right, added |
| O11 | The front matter of an ADR cannot name a test | right: the line goes, and the test that cites the ADR is named |
| O12 | The point about CSS needs a disposition and evidence | dropped with its reason; the evidence is read in the code: masked with the tags and again without. T-0088's approved head stays as it is |
| O13 | No rule for the repeated run of a case that measures time | right: a rule before the run |
| O14 | Which entries have code is left open; both builds are called 0.7.2 | right: listed, after the four series were tried on both builds; hashes are recorded |
| O15 | Row 10 repeats a test that exists | right: the existing test and a mutation |

No objection is set aside.
