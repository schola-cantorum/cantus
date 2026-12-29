You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students. You INVESTIGATE ALONE in this round; where the members differ, a discussion with all answers open follows. Your answer is recorded word for word.

The working directory is a public clone (`main` at 2580608, the code of 0.7.2). READ ONLY: no edits, installs, network, or `python` commands. `PLANS/` is not part of `main`. Read `PLANS/epic-0006-requirement.md` in full: the converged requirement of the small epic 0006, who receives the token of `cantus tui` and `IntrospectionClient`. Its decisions D1 to D14 stand (user and this committee, `PLANS/earlier-resolutions.md`). Five choices, Q1 to Q5, are open; its author's recommendations are in the table, and you owe them nothing. Look things up in the code, above all `cantus/tui/client.py`, `cantus/tui/app.py`, `cantus/cli.py`, `docs/site/tui.md`; the measurements are in `PLANS/epic-0006-probe-*.txt`. Cite `path:line`; mark what you infer.

It ships in 0.7.3, the last release for Python 3.10 and 3.11. Prefer the smallest thing that solves a real problem, and names that a student understands and that are hard to misuse.

Decide:
Q1. The public name of the flag and of the Python argument. (a), (b), (c), or a better one: write it out.
Q2. A login in `--url` beside an API key: (a) refuse beside either token; (b) refuse only beside a bearer token.
Q3. This computer's own network address, `0.0.0.0`, its own name: (a) another computer; (b) found out and asked directly. It narrows a choice of the user, who confirms it.
Q4. `localhost` while the server restarts: (a) always `127.0.0.1`, then `[::1]`; (b) once `127.0.0.1` has answered, this client never goes to `[::1]`. It narrows a choice of the user, who confirms it.
Q5. The crash report: (a) variables with the token masked; (b) no variables, messages masked.
Q6. At most two things in D1 to D14 or in the risks that are wrong or missing and would do harm if the spec froze now. Leave it empty if there is none.

Traditional Chinese as used in Taiwan, at most about 350 characters for each. For each: what you checked, conclusion, confidence, what would change your mind. End with one JSON code block and nothing after it:
{"Q1":{"flag":"","argument":""},"Q2":"","Q3":"","Q4":"","Q5":"","Q6":["",""]}
