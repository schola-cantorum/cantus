# Epic 0005 tickets: rules shared by every ticket

Tickets T-0052, T-0053, T-0054, T-0049, T-0055, T-0056 and T-0057 under `.proj.tickets/0005-tui-availability/`, and the prefactor
T-0051 under `.proj.tickets/0000-maintenance/`, implement this spec folder. Read this file before starting
any of them. It was written at stage 4, after the review; it is not part of the reviewed spec and
changes nothing in it. It lives here because the ticket directory accepts only `T-NNNN-<slug>.md` files.

Stage-4 gate: the user approved the breakdown on 2026-12-22 (「核准拆票」) after a `harness-challenger` check of
the draft (verdict: conditional; its conditions were met, one objection set aside: T-0054 keeps its edge to
T-0042).

## 1. The frozen spec stays frozen

`spec.en.md`, `spec.zh-TW.md`, `traceability.md`, `requirement.md` and the review records are not edited. A
finding of round 2 is resolved inside its ticket: the decided behaviour becomes an acceptance criterion
with the finding's id and a row of the stage-5 test plan table, which the user approves (hard rule 2).
Where a resolution changes how an AC is read, the ticket states the reading, and the AC is judged by it
at stages 6 and 8. Finding ids: the axis (C2, V2, K2, R2) and the number in `review/round-2.md`.

Two readings hold for every ticket:

- **R2-4 (user decision, 2026-12-22):** one pane draws a limited amount of text, and a notice says when
  something was left out. This is an exception to AC-12's "no other value is shortened" and to E9.
  T-0056 measures the number and puts it to the user in its test plan.
- **V2-19:** "0.7.1" in an expected text or line means `cantus/tui/` at `e4d6957`.

## 2. Process

- **Merging.** Every product PR of this epic waits for the v0.7.1 tag (user decision, 2026-12-22: 「全部等 tag」),
  T-0054 included; 0.7.1 lists the token in a crash as a known issue. Work on ticket branches may go on
  before. T-0051 and the specs PR change no shipped file and do not wait. Each merge still needs the user's
  approval of that change (hard rule 6).
- **Files left alone until T-0042 is on `main`:** the CLI module, `CHANGELOG.md`, `docs/migrations/`, the serve and
  desktop quickstart pages with their mirrors, and the page-runner files under `tests/docs/`.
- **Order.** One session works the tickets one after the other: T-0051, T-0052, T-0053, T-0056, T-0049, T-0055, T-0054, T-0057; T-0054 may
  come earlier once T-0042 is on `main`.
- **Pages travel with behaviour.** A ticket that adds a text, a limit or a changed key says so on the TUI
  page and its zh-tw mirror. Quoted lines are R rows checked by `tests/docs/test_tui_page.py`; other
  statements are P rows (V2-18).
- **Contract list.** Each ticket appends every changed public behaviour to a running list in its Comments,
  also what the spec's twelve items do not name. T-0057 builds the CHANGELOG and the migration guide from
  those lists.
- A decision on contract surface that a ticket makes (a new text, the number of R2-4) runs the
  `harness-challenger` gate before it is fixed.

## 3. How stage 8 is judged

The spec's rules for "not verified" and "failure" hold, with these fixed values (V2-1, V2-8, V2-9, V2-12):

- `control` passes when every press takes at most 0.3 s and `q` ends with status 0. It measured 0.05 to
  0.08 s on the baseline. When it does not pass, the whole run is void and is repeated.
- A press over 1 s in a run whose `control` passed is a failure. It is not repeated until it passes.
- Every scenario names a text that must be on the screen; without it the scenario fails.
- `label` is always run together with `control`, in one command.
- `chunks` uses a body small enough to end well before the deadline (256 kB; 1 MiB of one-byte chunks took
  4.8 s, at the edge of 5 s), and expects `up ·`. `informational` expects `/introspection timed out`.
- The record holds what ADR-0018 asks for: commit, wheel, `cantus.__file__`, Python, operating system,
  machine, command line, auth mode, keys pressed, and the screens that were judged.

## 4. Who completes which criterion

| AC | Completed by | Also in |
|---|---|---|
| AC-01, AC-02 | T-0052 | |
| AC-03, AC-04 | T-0053 | |
| AC-05, AC-06 | T-0053 | T-0052 (timed out), T-0056 (notices kept, half of TR-20) |
| AC-07, AC-08, AC-17 | T-0049 | |
| AC-09, AC-10 | T-0055 | T-0049 (TR-29, TR-33, TR-34; cancelling in TR-42 and TR-43) |
| AC-11, AC-12 | T-0056 | |
| AC-13 | T-0049 | T-0052 (TR-54) |
| AC-14 | the later of T-0054 and T-0049 | T-0049 holds TR-55 |
| AC-15 | the last of T-0052 to T-0056 | T-0052 holds TR-84 |
| AC-16 | T-0057 | |
| AC-18 | the later of T-0053 and T-0056 | |
| AC-19 | the last of T-0052, T-0054 and T-0049 | |

T-0057 shows AC-17 to AC-19 together on one build.

## 5. Where every round-2 finding goes

| Ticket | Findings |
|---|---|
| T-0051 | V2-1 (texts it can already fix), V2-2 (harness), V2-4 to V2-12, K2-13 |
| T-0052 | C2-5, C2-6, C2-12, C2-13 (`TIMED_OUT`), C2-14 (`down` row), C2-15 (closing in time), C2-17 (`timeout`, httpx 0.27), V2-3, K2-1, K2-11, R2-3, R2-7 |
| T-0053 | C2-7, C2-13 (`TOO_LARGE`, `COMPRESSED`), V2-1 (`chunks`, `informational`), V2-15, K2-5, R2-1, R2-5, R2-10 |
| T-0054 | C2-1, C2-11, C2-14 (token message), V2-13, V2-14, K2-2, K2-9, R2-2, R2-6 |
| T-0049 | C2-4 (the slot), C2-13 (worker events, no highlight event), V2-2 (criterion), V2-16, K2-3, K2-4, K2-8, R2-9 |
| T-0055 | C2-3 (title), C2-4 (text), C2-8, C2-9, C2-10, C2-13 (`LOADING_TEXT`, `move_cursor`), C2-16, K2-6, K2-7 |
| T-0056 | C2-2, C2-3 (empty graph), V2-1 (its texts), V2-17, R2-4, R2-8 |
| T-0057 | K2-10 |
| every ticket | V2-18, V2-19 |

Not taken, shown to the user on 2026-12-22:

- K2-12 (the word "seam") and C2-17's missing S1 to S9 in the decision table: wording of a frozen file.
- C2-15, an injected client whose `aclose` raises or never returns: that client's fault. The real client
  is covered by T-0052.
- C2-6, a host that answers nothing to a connection attempt: TR-07 and the hanging name lookup exercise
  the same path, the overall deadline while not connected.

Checked again at stage 4: `cantus tui --url 'http://['` runs, shows `— down (server unreachable)` and ends
with status 0 on `q`. The "had not ended after 20 s" in `review/round-2.md` came from a run that sent no
key; it is not a defect.
