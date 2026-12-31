Second round of the cantus decision committee: DISCUSSION. The five answers of round 1 are below, word for word, as M1 to M5 without the names of the models. You are **@@ME@@**. Read all of them. Answer the arguments of the others by their label, say where they convinced you and where not and why. Change your vote when an argument or a fact is better than yours, not to agree. If you still differ at the end, say so: a minority opinion is recorded.
@@TOOLS@@

## Already agreed by all or by all but details; not discussed again unless you object with a new fact
- Before epic 0003: T-0032, T-0033, T-0034 (after T-0072), T-0043, T-0079. T-0078 later.
- The crash fix may go without stages 2 and 3, by the maintainer's word.
- Token epic: one epic with a small spec; of T-0077 only the unknown `auth_mode` and the login in `--url`; T-0076 stays outside.
- The LINE and Telegram pages get the working form, Discord and Google Chat an exact note.
- T-0079: 5 yes, 7 yes, 8 no; 4 change (stage 7 only when permissions, tools, hooks, commands, MCP servers or approval rules change).

## New facts since round 1 (measured by the coordinating session)
1. `.proj.specs/0005-tui-availability/review/security-T-0069.md:10` (C1) had foreseen the crash and accepted it as LOW after 195 clean exits; the CI job was kept to watch for it. M5 and M3 found this.
2. The test that M2 and M4 proposed was run in a Linux container (arm64, Python 3.12.16, OpenSSL 3.5.10, handshake with a 10,000-bit group, thread started 20 ms before `sys.exit`), 12 runs each:

| way of leaving | crashes | thread at Python's atexit | median time of the whole process |
|---|---|---|---|
| as today | 0 | alive in 9 of 12 | 1.01 s |
| as today, `sleep(3)` registered with `__cxa_atexit` before `import ssl` | 0 | alive 12 | 4.01 s |
| the same, no TLS work | 0 | - | 4.00 s |
| the same sleep, `os._exit(0)` | 0 | alive 12 | 0.99 s |
| the same sleep, thread not a daemon | 0 | ended 12 | 4.82 s |
| thread not a daemon | 0 | ended 12 | 1.97 s |

So the widened window did NOT produce the crash there, against the prediction of M2 and M4. Not checked: whether OpenSSL's handler was registered after ours and really ran before the sleep; x86_64; Python 3.13; OpenSSL 3.5.5. No core dump exists.
3. Python's `atexit` of cantus: none registered in `cantus/`.
4. The maintainer said on 2026-12-28 that bots are hardly used in class now, and accepted T-0065 twice as a known issue (0.7.1, 0.7.2).

## Discuss and vote

D1. The crash. The cause is not proven and the simplest prediction failed. (A) `os._exit(status)` in the command `cantus tui` only, when a TLS thread is still alive after the terminal is restored and output is flushed; (B) bounded wait at exit; (N) make the thread non-daemon, so Python always waits for it; (BA) short wait in the command, then `os._exit`. Say also: must the cause be shown with a native backtrace on Linux x86_64 with Python 3.13 before a fix lands, or is a fix acceptable that avoids the whole finalisation whatever the cause is? How much effort for the reproduction before one stops? How does one show that the fix works when the crash is 1 in 95?
D2. T-0065 (webhook size limit): `before` or `later`.
D3. T-0076 (proxy password in messages of `cantus serve`): `before` or `later`.
D4. The rest of T-0077 (private names of httpcore and anyio): `before` or `later`.
D5. J3: (C) refuse a token over `http://` to a non-loopback address unless a flag allows it, or (D) document only, or (W) one clear warning at the start and go on. Consider: this breaks a teacher who watches a class server over `http://` in the local network. If C: in a 0.7.3, or only in 0.8.0?
D6. K4: (A) pause after a lost connection until a key is pressed, or (B) document only.
D7. K7: (A) mask the known token, or (B) document only. If A: the shortest token that is masked, and what the page promises.
D8. K5 in Python: does `IntrospectionClient` bind its token when it is created (contract change), inside the token epic? `yes` or `no`.
D9. A release 0.7.3 before the code of 0003 lands, as the last line for Python 3.10 and 3.11: `yes` or `no`. What must be in it at least?
D10. T-0079, one letter each: question 1 (Y: all workflow, dependency and guard-script plans go to the user; C: only those that widen permissions or secrets, add or loosen a dependency's source, weaken a guard, or accept a security finding), 2 (Y: stays as it is; C: as it is, plus one sentence in the record on what the brief held), 3 (Y: one dated line in both ADRs; N: nothing), 6 (Y: the approval names PR and head commit, and the acting session reads the user's original answer; C: names PR and head, a relayed answer quotes question and answer), 9 (Y: a test in every run over a named list of files; C: only at a release).
D11. Extra work before 0003, `yes` or `no` each: (a) let the two version tests accept `0.8.0.dev0`; (b) make the interrupt tests independent of a fixed port and a fixed wait; (c) compare the requirement of 0003 with today's `main` (Colab postponed, minimum 3.12, J10, J11, thread rules at exit) as the first step of 0003, not as a ticket before it.

## Answer
Traditional Chinese as used in Taiwan. For each of D1 to D11: the strongest argument against your position and your reply, whether you changed since round 1, your vote, your confidence. At most about 600 characters each, D1 up to 1500. Your final message is the record. End with one JSON code block and nothing after it:
{"D1":{"fix":"","cause_first":true},"D2":"","D3":"","D4":"","D5":{"vote":"","release":""},"D6":"","D7":{"vote":"","min_length":0},"D8":"","D9":"","D10":{"1":"","2":"","3":"","6":"","9":""},"D11":{"a":"","b":"","c":""}}

# ROUND 1 ANSWERS

