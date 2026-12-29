# Spec: who receives the token of `cantus tui`

- Epic: `0006-token-recipient`
- Status: draft for review round 1
- Source of truth for rows and acceptance criteria: `traceability.md`, whose section 1 defines the terms used here
- Requirement: `requirement.md`
- Baseline: `main` `2580608`, whose `cantus/` is that of 0.7.2; changes are described against 0.7.2
- Release: 0.7.3, the last one for Python 3.10 and 3.11, through the gate of ADR-0013

## Problem Statement

A student or a teacher gives `cantus tui` a token and the address of a server. Others can receive that token as well: a proxy that the computer uses, also for a server on the same computer; a program that listens
on `[::1]` when the address says `localhost`; whoever is on the way of an `http://` address, or whoever its name leads to; in Python, the server of another client. A server that repeats the token gets it drawn on the screen that a
teacher projects. Two mistakes go unnoticed: an authentication mode that does not exist sends no token, and a login in the address replaces it. All of it was measured (`requirement.md`, E1 to E6).

## Solution

The token goes to the server that was named. A server on this computer is asked directly. `localhost` means `127.0.0.1` first and `[::1]` only when nothing has accepted there yet. Over `http://` to another computer the token is not sent; the program says so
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

- **This machine is judged by the URL alone.** The rule is that of `cantus serve` for a loopback host. It is applied to the host that the HTTP library parsed, so the check and the connection cannot read the address differently. A name is never looked up to decide, because the answer can change.
- **No proxy setting is read for this machine.** The settings are not evaluated and then ignored: they are not asked for. So a broken one cannot stop the client.
- **`localhost` becomes two addresses in the client.** The second is tried only when no TCP connection to the first was made, now or earlier by this client. Without "or earlier", a program that waits on `[::1]` would get the token whenever the server restarts. What happens after the TCP connection does not matter. The library's own race between IPv6 and IPv4 is not used, because the first to answer would win.
  The request keeps `localhost` in its `Host` header, and the certificate is checked for `localhost`.
- **The check for `http://` happens when the client is made,** before a lookup or a connection. The URL of a client does not change and redirects are not followed, so one check is enough.
- **With a token only `http` and `https` are accepted.** The HTTP library also takes `ws`, and would send the token in clear past the check.
- **One argument allows it,** off by default, a real `bool`, with one name on the command and in Python, and no environment variable.
- **A client reads its token once** and holds it where neither its `repr` nor that of its attributes shows it. The rule of 0.7.2, that an exception leaves the client without the values of its frames, stays.
- **Masking works on whole values before they are shortened or escaped,** at the border between data and drawing. The app gets the masking from its client and not from the environment. The data that the app keeps, and the ids it asks for, stay as they were sent.
- **A report has no variables.** Masking them would need every form in which a report can write a token, and would leave out short tokens and passwords in the address. The messages are masked.
- **The report fails closed.** The hook where it is made is private in Textual 8, and 0.7.3 is the last release for two versions of Python, so a later 8.x must not bring the variables back. What prints at the end is a public attribute of the app; it prints our report, or a fixed line, and never one that Textual
  rendered. The prototype does this, and a case of the harness takes the hook away.
- **Eight characters** is the shortest token that is masked, so that a word on the screen is not replaced by accident. It says nothing about how long a token should be.
- **The probe's prototype** (`reports/probe/prototype.diff`) shows that all this fits in the client, the app and the panes without a new dependency. It is not the implementation.
- ADR-0019 records the decision that is hard to take back: no token over `http://` to another computer by default. `CONTEXT.md` gets no new term.

## Acceptance Criteria

Each names its rows in `traceability.md`. "Receives" is judged at listeners that record every byte, never at a mock.

- **AC-01** (TR-01 to TR-04). For a server on this machine no proxy receives a connection, and no proxy setting changes the result, whatever the environment or the system says, at the start and while the program runs. For another computer proxies work as in 0.7.2.
- **AC-02** (TR-05 to TR-18). With `localhost`, `[::1]` receives a request only when `127.0.0.1` has never accepted a TCP connection of that client, this request included. The deadline, `Host`, the name in the certificate and the path are as the rows say.
- **AC-03** (TR-20, TR-25, TR-26). Without the flag, a client with a token and an `http://` URL of another computer is not made; the text is PLAIN. With a token and another scheme than `http` or `https` it is not made either, flag or not; the text is SCHEME. In both cases no lookup and no connection happens, and `cantus tui` ends with status 1 and draws nothing.
- **AC-04** (TR-21 to TR-24, TR-27, TR-28, TR-60). With the flag, without a token, with `https`, and for this machine, AC-03's PLAIN does not come, and who receives the request is what the rows say. Only `True` switches it on.
- **AC-05** (TR-30 to TR-35, TR-64). Every request of a client carries the token of the moment it was made, or none if there was none, whatever happens to the variables later. With two clients each server receives its own token only.
- **AC-06** (TR-36 to TR-39). The token of a client is not in its `repr` and not in that of its attributes. A crash at any place of TR-37 prints no token and no variables. It is tried with the oldest and the newest Textual that the extra allows. When Textual makes its report in another way, LEFT-OUT is printed
  in its place. A control without the protection finds the token.
- **AC-07** (TR-40 to TR-44). Of a token of at least 8 characters that a server sends, no 8 characters in a row are drawn in any pane or stand in `FetchResult.error`, and `***` stands where it was. A token of 7 characters is drawn as in 0.7.2.
- **AC-08** (TR-46, TR-47, TR-52). The same holds for the messages in the report of a crash, for the token as it is, as `repr` writes it and percent-encoded. Source lines and file names are not changed. Textual's log gets the type of an error only.
- **AC-09** (TR-48 to TR-50). Requests, selection and the mark of an active tool use the values that the server sent; `FetchResult.data` is unchanged; helpers and clients of one's own behave as in 0.7.2.
- **AC-10** (TR-45, TR-51, TR-70, TR-71). The pages say what the rows ask for, in both languages. The texts PLAIN, LOGIN and SCHEME are quoted, and a test compares them with the program. The page promises this and no more: the complete token of at least 8 characters, as it was sent, is shown as `***`; a shorter,
  split, shortened or encoded one can still appear.
- **AC-11** (TR-61). An authentication mode that is not one of the three raises `ValueError` with MODE.
- **AC-12** (TR-62). A login beside a bearer token raises `ValueError` with LOGIN, and nothing is sent. Beside an API key, and without a token, it is sent as in 0.7.2.
- **AC-13** (TR-63, TR-65). Options and variables that no other row names behave as in 0.7.2. With two faults the first in the order of section 2.2 is told.
- **AC-14** (TR-72, TR-73). CHANGELOG and migration guide name the ten items of section 4, the first with its exact command; the open questions are brought up to date.
- **AC-15** (TR-74). Stage 8: every case of `reports/probe/probe.py` passes with the installed build, on macOS with the lowest and the newest supported Python and, by `run-linux.sh`, on Linux. **Vacuity:** a run counts only when `control` passes in it, every case ran, and the same harness on a build of
  `2580608` fails the cases that `baseline.txt` lists as failing. Otherwise the result is not verified. The protocol has run on both builds (`reports/probe/README.md`).
- **AC-16** (TR-75). On Windows the client class passes the named rows, in the CI job that runs the real program there. **Vacuity:** the test records what each listener received; when a listener that has to be there did not start, for example because the runner has no `[::1]`, the test fails and is not skipped.
  The time that a request to a server on `[::1]` only takes is written into the ticket. Over 4 s it goes back to the user, because the deadline is 5 s.

Not verified by this epic, and to be said so in the CHANGELOG: `cantus tui` as a whole on Windows with these changes, a real proxy product, a real second computer, the real proxy settings of a system.

## Testing Decisions

- A good test here has a listener for everyone who must not receive the token, and asserts on what each received. A test that only looks at how the HTTP client was configured does not count.
- Seams, all existing: `IntrospectionClient` against servers on loopback; `CantusTUI` headless with its panes; the command in a process of its own; the pages through `tests/docs`. No new seam.
- "Another computer" is tested without a network: a refusal happens before any lookup, and the lookup is replaced where one is expected.
- Prior art: the loopback servers and the secrets helpers of `tests/tui` (0.7.2), the harness of this epic.
- Tests of 0.7.2 that combine a token with a login, a proxy with this machine, or a changed variable with a client that exists assert the old behaviour. Each is changed on purpose by the ticket that changes the behaviour, and listed in its test plan.
- Tests of 0.7.2 that want variables in a report are changed the same way.
- Tokens in tests are made at random, because a report prints lines of source.

## Out of Scope

As in `requirement.md`. In particular: `cantus serve`; the messages of the server (T-0076); the use of private names of httpcore and anyio (the rest of T-0077); recognising a server that was replaced (K4); hiding a login.

## Further Notes

- **Where it meets other work.** T-0080 changes how `cantus tui` leaves, in the same command function. The tickets of this epic start after it has landed.
- **0.7.2 announced nothing of this.** Several changes break a working command or program in a patch release. The committee chose 0.7.3 for that, because users of Python 3.10 and 3.11 get no later one.
- **Waiting for the user:** the two decisions that narrow K2 and K3 (`requirement.md`, Q3 and Q4) and two facts about classes. An answer that changes a row changes this spec before its pull request is merged.
