You are one of five members of a decision committee for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents used by senior-high-school students. The members are five different AI models. In this round you INVESTIGATE ALONE; you do not see the others. A second round follows in which you read each other's findings and discuss. Everything is recorded word for word.

The repository (public, `main` at 2580608 = release 0.7.2 plus records) is your working directory. READ ONLY: read and search files; do not edit, commit, push, install, or contact any service. Look things up in the code instead of trusting this text. Cite `path:line` for what you verified, and mark what you only infer or remember. Rules live in `AGENTS.md`, `docs/agents/workflow.md`, `docs/adr/`. Tickets are in `.proj.tickets/`, open questions in `.proj.specs/OPEN-QUESTIONS.md`.

Context: the maintainer wants all sensible work done before epic 0003 (async core, v0.8.0, minimum Python 3.12) starts. Fixed already, do not reopen: T-0072 runs now; the token work is a small epic of its own before 0003; K2 = a loopback address never goes through a proxy; K3 = `localhost` tries 127.0.0.1, then [::1]; gateways never run an agent (student work). Chat bots are hardly used in class now. The maintainer alone approves merges, tags and publishing. Prefer the smallest thing that solves a real problem.

## Questions

Q1. Which work goes in before epic 0003? For each of T-0032, T-0033, T-0034, T-0043, T-0065, T-0076, T-0077, T-0078, T-0079: `before`, `later` or `drop`, with a short reason. Which can share one ticket branch or one session, and which must wait for another?

Q2. A crash at exit. `CI-CRASH-LOG.txt` (in the working directory, not part of the repository) is the failed step of a run on `main`: `cantus tui` on Linux, Python 3.13.18, OpenSSL 3.5.5, ended with status -11 after `q` while a TLS handshake ran in the daemon thread of `cantus/tui/_tls.py`. The test is `tests/tui/test_leaving.py`. In the logs of the last 40 runs: 1 of 95 exits on Linux 3.13, 0 of 96 on Linux 3.10, 0 of 96 on macOS, 0 of 90 on Windows. A small reproduction gave 0 of 57 (Linux arm64, 3.12).
 a) What is the most likely cause? What in the evidence supports or contradicts it (note the 2.7 s, the empty faulthandler file, the restored terminal)? How would you prove it cheaply?
 b) If the cause is OpenSSL's cleanup at process exit racing with the thread, which fix: (A) once the terminal is restored and output flushed, leave by `os._exit(status)` when such a thread is still alive; (B) wait at exit for the thread, for a bounded time; (C) run TLS in a child process; (D) accept and document; (E) other? Consider library users of `IntrospectionClient`, exit status, atexit handlers, Windows.
 c) It changes runtime behaviour. May it go without spec and adversarial review (workflow stages 2, 3) as T-0066, T-0067 and T-0069 did, with plan, code review, security review and stage 8 kept? `yes`/`no`.

Q3. The token epic (OQ-027). Read OQ-027 and the chains K4, K5, K7 in `.proj.specs/0002-serve-hardening/review/chain-analysis.md`, J1-J3 in `.proj.specs/0005-tui-availability/review/chain-analysis.md`, and `cantus/tui/client.py`.
 a) J3: a name in an `http://` URL leads to another address while the TUI runs. (A) keep the first address for the whole run; (B) stop and say so when the address changes; (C) refuse to send a token over `http://` to a non-loopback name or address unless a flag allows it; (D) document only; (E) other.
 b) K4: a program takes the port of a stopped local server. (A) after a lost connection send no token until the user presses a key; (B) document only; (C) other.
 c) K7: a server sends the token back and the TUI draws it. (A) mask the known token in everything drawn; (B) document only; (C) other.
 d) Does part of T-0076 or T-0077 belong into this epic? Which part?
 e) Is it one epic with a spec, or small enough for single tickets? About how many tickets?

Q4. The LINE, Telegram and Discord pages (`docs/site/channels/`) start the student's worker with `python scripts/worker.py` in another shell; the queue is in the memory of the server's process, so that worker never sees an event (OQ-011). A worker in the same process, in a script that builds the app with `serve()` and runs uvicorn beside its loop, was tried with 0.7.2 and a fake LINE: receive and send work. (A) a small documentation ticket now: LINE and Telegram get the working form, Discord and Google Chat a note of what does not work; (B) only a one-paragraph warning on the pages now; (C) wait for the epic about bots (after 0004); (D) other.

Q5. The nine questions of T-0079: for each, `yes`, `no` or `change`, with the wording you would use in one line. Remember that every rule costs time in each ticket.

Q6. What is missing from this agenda that should be decided or done before epic 0003 starts? At most three points.

## Answer
In Traditional Chinese as used in Taiwan, at most about 1500 characters per question. For each question: what you checked, your conclusion, confidence 0 to 1, what would change your mind. Your final message IS the record, so put the whole answer in it. End with one JSON code block and nothing after it:
{"Q1":{"T-0032":"","T-0033":"","T-0034":"","T-0043":"","T-0065":"","T-0076":"","T-0077":"","T-0078":"","T-0079":""},"Q2a":"","Q2b":"","Q2c":"","Q3a":"","Q3b":"","Q3c":"","Q3d":"","Q3e":"","Q4":"","Q5":{"1":"","2":"","3":"","4":"","5":"","6":"","7":"","8":"","9":""},"Q6":["",""]}
