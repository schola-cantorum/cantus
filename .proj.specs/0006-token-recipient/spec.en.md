# Spec: who receives the token of `cantus tui`

> **2026-12-29:** frozen after review round 2. Where `ticket-rules.md`, section 2, differs from this file, `ticket-rules.md` holds. The user confirmed Q3 and Q4 on 2026-12-29 (its section 1).

- Epic: `0006-token-recipient`
- Status: revised after review round 1 (`review/round-1.md`), for round 2
- Source of truth for rows and acceptance criteria: `traceability.md`, whose section 1 defines the terms used here
- Requirement: `requirement.md`
- Baseline: `main` `2580608`, whose `cantus/` is that of 0.7.2; changes are described against 0.7.2
- Release: 0.7.3, the last one for Python 3.10 and 3.11, through the gate of ADR-0013

## Problem Statement

A student or a teacher gives `cantus tui` a token and the address of a server. Others can receive that token as well: a proxy that the computer uses, also for a server on the same computer; a program that listens
on `[::1]` when the address says `localhost`; whoever is on the way of an `http://` address, or whoever its name leads to; in Python, the server of another client. A server that repeats the token gets it drawn on the screen that a
teacher projects. Two mistakes go unnoticed: an authentication mode that does not exist sends no token, and a login in the address replaces it. All of it was measured (`requirement.md`, E1 to E6).

## Solution

The token goes to the server that was named. A server on this computer is asked directly. `localhost` means `127.0.0.1` first and `[::1]` only as long as nothing has listened there. Over `http://` to another computer the token is not sent; the program says so
in one line, and a flag allows it for those who accept that. A client in Python keeps the token it was made with. A server that sends the complete token back is shown with `***` in its place, on the screen and in a crash report.
A crash report prints no variables any more. The two mistakes become errors.

## User Stories

1. As a student with a proxy on the computer, I want the dashboard to ask my own server directly, so that the proxy never sees my token and I need no `NO_PROXY`.
2. As a student on a shared computer, I want `localhost` to reach my server and not somebody else's program, so that nobody collects my token.
3. As a student who typed `http://` for `https://`, I want to be stopped before the token leaves, so that I need not replace it.
4. As a teacher who watches a class server over `http://` in a network of my own, I want the error to tell me what to add and what that costs, so that I can go on in a minute.
5. As a teacher who projects the dashboard, I want a token that a server repeats to be hidden, so that the class does not read it.
6. As a student who watches two servers from one notebook, I want each client to keep its own token, so that neither server gets the other's.
7. As a student who mistypes the authentication mode or leaves a login in the address, I want an error that names the mistake.
8. As somebody who upgrades, I want every changed behaviour listed with what to do, so that nothing stops working without an explanation.

## Trust boundaries and secrets

| Boundary | What this epic does there |
|---|---|
| `cantus tui` → a proxy of the environment or the system | not crossed for this machine; as before for another computer |
| `cantus tui` → another program or user of this machine | `localhost` prefers `127.0.0.1`. A program that takes the port of a stopped server is not recognised (K4, accepted) |
| `cantus tui` → the network | no token over `http://` unless it is allowed; `https` as before |
| a server, or its callers → the screen, the report, whoever sees them | the complete known token is masked. Everything else a server sends is still not trusted |
| code in the same process → the client | not a boundary: such code can read the environment |

| Secret | Who may receive it |
|---|---|
| the token | the server that the URL names; with the flag, or behind a proxy that `https` is broken open by, also those on the way |
| a login in the URL | the server that the URL names, as before; a report hides what stands in front of the `@`, as before |

## Implementation Decisions

- **This machine is judged by the URL alone.** The rule is that of `cantus serve` for a loopback host, but for addresses with a zone; the client cannot import it, because that module needs the `serve` extra, so it moves to a common place or a test compares the two. It is applied to the host that the HTTP library parsed, so the check and the connection cannot read the address differently. A name is never looked up to decide, because the answer can change.
- **No proxy setting is read for this machine.** The settings are not evaluated and then ignored: they are not asked for. So a broken one cannot stop the client.
- **`localhost` becomes two addresses in the client.** The second is tried only when the system refuses the connection to the first, and never again once an attempt at the first ended otherwise. Without "never again", a program that waits on `[::1]` would get the token whenever the server restarts.
  "Not connected" is not enough: a connection that was made and reset at once looks like that too (run: in 82 of 100 on Linux, 20 of 100 on macOS). The library's own race between IPv6 and IPv4 is not used, because the first to answer would win.
  The request keeps `localhost` in its `Host` header, and the certificate is checked for `localhost`.
- **The check for `http://` happens when the client is made,** before a lookup or a connection. The URL of a client does not change and redirects are not followed, so one check is enough.
- **With a token only `http` and `https` are accepted.** The HTTP library also takes `ws`, and would send the token in clear past the check.
- **One argument allows it,** off by default, a real `bool`, with one name on the command and in Python, and no environment variable.
- **A client reads its token once** and holds it where neither its `repr` nor that of its attributes shows it. The rule of 0.7.2, that an exception leaves the client without the values of its frames, stays.
- **Masking comes before a value is shortened or escaped,** at the border between data and drawing, and looks at no more of the value than its limit needs. Masking a long value whole would bring back what epic 0005 bounded: 0.3 s for one answer, against 0.01 s (run). The app gets the masking from its client and not from the environment. The data that the app keeps, and the ids it asks for, stay as they were sent.
- **A report has no variables.** Masking them would need every form in which a report can write a token, and would leave out short tokens and passwords in the address. The messages are masked.
- **The report fails closed.** Our report takes the place of Textual's, which is not made at all then. The hook where that happens is private in Textual 8, and 0.7.3 is the last release for two versions of Python, so a later 8.x must not bring the variables back. What prints at the end is a public attribute of the app; it prints our report, or a fixed line, and never one that Textual
  rendered. The prototype does this, and a case of the harness takes the hook away.
- **Eight characters** is the shortest token that is masked, so that a word on the screen is not replaced by accident. It says nothing about how long a token should be.
- **The probe's prototype** (`reports/probe/prototype.diff`) shows that all this fits in the client, the app and the panes without a new dependency. It is not the implementation.
- ADR-0020 records the decision that is hard to take back: no token over `http://` to another computer by default. `CONTEXT.md` gets no new term.

## Acceptance Criteria

Each names its rows in `traceability.md`. "Receives" is judged at listeners that record every byte, never at a mock.

- **AC-01** (TR-01 to TR-04, TR-77). For a server on this machine no proxy receives a connection, no proxy setting is asked for, and none changes the result, at the start and while the program runs. For another computer proxies work as in 0.7.2.
- **AC-02** (TR-05 to TR-19). With `localhost`, `[::1]` receives a connection only while every attempt of that client at `127.0.0.1` that came to an end was refused. The deadline, `Host`, the name in the certificate and the path are as the rows say.
- **AC-03** (TR-20, TR-25, TR-26). Without the flag, a token and an `http://` URL of another computer end in PLAIN. A token and another scheme than `http` or `https` end in SCHEME, flag or not. No lookup and no connection happens.
- **AC-04** (TR-21 to TR-24, TR-27, TR-28, TR-60, TR-69). In the cases of these rows PLAIN does not come, and who receives the request is what they say. Only the full flag, a prefix that argparse takes for it, or `True` switches it on.
- **AC-05** (TR-30 to TR-35, TR-64). Every request of a client carries the token of the moment it was made, or none if there was none, whatever happens to the variables later. With two clients each server receives its own token only. Proxy settings are read as in 0.7.2.
- **AC-06** (TR-36 to TR-39, TR-53 to TR-58). The token of a client is not in its `repr` and not in that of its attributes. A report prints no variable: a random value in a local variable at the place of the crash is not in it. It names the type and the place. Two runs that differ in the token only print the same report, for a token of 1 and of
  32 characters. When Textual prints a report of its own, or ours cannot be made, LEFT-OUT stands there and the status is 1. Tried with the oldest and the newest Textual of section 5. **Controls,** one for each protection, that fail without it alone: a login in the message of a library (the client drops values); that random variable (no variables);
  a token that a server sent, in the message of an exception of the app (masking).
- **AC-07** (TR-40 to TR-44, TR-59). Each of the seven panes, and `FetchResult.error`, shows a value from a server exactly as 0.7.2 would show the masked value. Each pane is seen with the mask in it; a pane that was not drawn does not count. The costly answer of TR-59 is drawn, and `q` ends the program within 1 s.
- **AC-08** (TR-46, TR-47, TR-52). The texts of TR-46 stand in a report as they are with every written form of the known token masked. Lines of source files and file names are not changed. What the TUI itself logs about an error is its type.
- **AC-09** (TR-48 to TR-50). What the TUI does with a value goes by what the server sent; `FetchResult.data` is unchanged; helpers, added widgets and clients of one's own draw as in 0.7.2.
- **AC-10** (TR-45, TR-47, TR-50 to TR-52, TR-70, TR-71, TR-76). The pages and docstrings say what the rows ask for, the pages in both languages. The four lines are quoted, and a test compares them with the program. The page promises this and no more: the complete token of at least 8 characters, as it was sent, is shown as `***`. The rest is prose, which the
  reviewer of stage 6 judges sentence by sentence against the rows (kind P).
- **AC-11** (TR-61). An authentication mode that is not equal to one of the three ends in MODE.
- **AC-12** (TR-62). A login beside a bearer token ends in LOGIN, and nothing is sent. Beside an API key, and without a token, it is sent as in 0.7.2.
- **AC-13** (TR-63, TR-65). `--poll-interval`, `SSL_CERT_FILE`, `SSL_CERT_DIR` and what a row calls "as 0.7.2" behave as in 0.7.2. With two faults the first in the order of section 2.2 is told.
- **AC-14** (TR-31, TR-72, TR-73). CHANGELOG and migration guide name every item of section 4, the first with its exact command, the risks, and what was not verified; the open questions and the ADR are brought up to date as TR-73 says (kind P but for the list of items, which a test compares).
- **AC-15** (TR-74). Stage 8: `reports/probe/probe.py` passes with the installed build in the three environments of section 5. **Vacuity:** a run counts only when `control` passes, no case is skipped but those that section 5 allows, and the same harness in the same environment on a build of `2580608` fails the cases that `baseline.txt` lists as failing
  and passes the others. Otherwise the result is not verified. The protocol has run on both builds (`reports/probe/README.md`).
- **AC-16** (TR-75). On `windows-latest` a test of the client class passes the named rows on the lowest and the newest Python of the job that has it. This is **stage-5 evidence**; stage 8 stays not verified on Windows. The job `leaving` of the install workflow gets this test, which needs a change of the workflow. **Vacuity:** the test records what each listener
  received; when a listener that has to be there did not start, for example because the runner has no `[::1]`, it fails and is not skipped. It has failed once on `2580608`. The slowest of ten requests of TR-06 is written into the ticket; over 4 s the criterion is not met and goes to the user, because the deadline is 5 s.
- **AC-17** (TR-66 to TR-68). Each entry point ends in the way of the table in section 2.2 for each text that can reach it, and passes the argument on.

**Where this departs from ADR-0018.** The ADR runs `cantus tui` against a real `cantus serve`. Here the servers are the harness's own, because a real one neither repeats a token nor records who was connected to. One case, `real-server`, runs the `cantus` command in both modes against a real server.
**What it replaces of epic 0005:** its AC-14 and TR-56 count a crash only when the report has local variables. That rule ends with this epic; AC-06 has the new controls.

Not verified by this epic, and said so in the CHANGELOG: the command on Windows with these changes; a real proxy product; a real second computer; the real proxy settings of a system; the rows that section 5 leaves to stage 5.

## Testing Decisions

- A good test here has a listener for everyone who must not receive the token, and asserts on what each received. A test that only looks at how the HTTP client was configured does not count.
- Test interfaces, all existing: `IntrospectionClient` against servers on loopback; `CantusTUI` headless with its panes; the command in a process of its own; the pages through `tests/docs`. No new one.
- "Another computer" is tested without a network: a refusal happens before any lookup, and the lookup is replaced where one is expected.
- Prior art: the loopback servers and the secrets helpers of `tests/tui` (0.7.2), the harness of this epic.
- Tests of 0.7.2 that combine a token with a login, a proxy with this machine, or a changed variable with a client that exists assert the old behaviour. Each is changed on purpose by the ticket that changes the behaviour, and listed in its test plan.
- Tests of 0.7.2 that want variables in a report are changed the same way.
- Tokens in tests are made at random, because a report prints lines of source; the page tells users the same.

## Out of Scope

As in `requirement.md`. In particular: `cantus serve`; the messages of the server (T-0076); the use of private names of httpcore and anyio (the rest of T-0077); recognising a server that was replaced (K4); hiding a login.

## Further Notes

- **Where it meets other work.** T-0080 changes how `cantus tui` leaves, in the same command function. It is a ticket of the coordinating session whose file is not on `main` yet. The tickets of this epic start after it has landed.
- **0.7.2 announced nothing of this.** Several changes break a working command or program in a patch release. The committee chose 0.7.3 for that, because users of Python 3.10 and 3.11 get no later one.
- **Waiting for the user:** the two decisions that narrow K2 and K3 (`requirement.md`, Q3 and Q4) and two facts about classes. An answer that changes a row changes this spec before its pull request is merged.
