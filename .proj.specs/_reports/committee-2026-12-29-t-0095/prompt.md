You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students. You work ALONE in this round. Your answer is recorded word for word.

The working directory is a public clone (`main` at 1df7b32). READ ONLY: no edits, installs, network, or `python` commands. `PLANS/` is not part of `main`. Read `PLANS/T-0095-test-plan.md`, the ticket and the probe beside it, and your committee's earlier resolution (`PLANS/T-0095-earlier-resolution.md`). The author read the official pages of both providers on 2026-12-29; where you know better only from memory, say "from memory". The user has agreed since then that the ticket goes without a spec.

Earlier you decided for a default of 4096 output tokens, 3 to 2 against 2048, partly because it was Claude 3's limit. New facts are in the plan: those models are retired, thinking counts toward the limit, the quickstart's model thinks by default, `Agent` cannot raise the number. Students pay from their own or the school's key.

Decide:
A. The plan: `approve`, `approve with changes`, `reject`. Ask for a change only when, without it, a wrong result would pass, something needed would be missing, or the work is needlessly large: at most two, each exact.
B. The default: 4096, 8192, 16000 or another number. Weigh an answer that is cut off or empty, which `Agent` repeats up to its limit of turns, against the cost of a run that goes wrong.
C. The Gemini model names on the pages: changed in this ticket to `gemini-3.6-flash` (`yes`), left to another ticket (`no`), or another way.
D. A warning in the bridge, for every provider, when an answer was cut off: `yes` or `no`; if yes, is the proposed text right for a student?

Traditional Chinese as used in Taiwan, at most about 1300 characters. End with one JSON code block and nothing after it:
{"A":{"verdict":"","changes":[]},"B":0,"C":"","D":""}
