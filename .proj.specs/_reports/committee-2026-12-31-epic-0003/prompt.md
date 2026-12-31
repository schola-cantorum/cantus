You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students. You work ALONE. Your answer is recorded word for word.

The working directory is a clone at the branch of epic 0003 (the async core, v0.8.0). READ ONLY: no edits, installs, network, or `python` commands. Read `.proj.specs/0003-async-core/spec.en.md`; for question 1 `reports/reading-rule/README.md` and `results.txt`, `reports/prompt-trial/README.md` beside it; for question 2 `cantus/core/agent.py` (`_dispatch_tool`, `run`) and `docs/site` where it names `_dispatch_tool` or `pre_hook`.

Your advice goes to the user, who decides; both points change public behaviour.

1. **How a model's reply is read.** 0.7.3 accepts only a reply that is exactly one JSON object. Models that think first (Qwen) or whose end marker is not cut off (Gemma through MLX) then never get anywhere. Choose:
   - `strict`: as 0.7.3; such models do not work.
   - `mine`: one think block and a code fence in front are skipped, the first object counts, whatever follows is ignored.
   - `N+`: the same in front; behind the object only white space, a closing fence, the model's end marker and stray `}` or `]`; anything else is refused. In the spec now.
   - `other`, exactly.
   A Tool may do anything a student wrote. A web page's text that a model repeats must not turn into a call more easily than needed. Say which of the remaining shapes (6 and 7) matters in a classroom.
2. **A student's own check in `_dispatch_tool`** (for example `if input("allow?") != "y": ...`, or one that reads the notebook's `sqlite3` connection). Since 0.7.0 it is the documented place for a permission check. In the spec it must become `async def`, and it runs on the shared loop: `input()` there holds up every other run, and the `sqlite3` connection fails. The spec sends such checks to a `def` `pre_hook` of each Tool. Choose:
   - `spec`: as it stands; a `def` override raises when the class is defined, with the new way in the message.
   - `keep`: a `def _dispatch_tool` override goes on working as in 0.7.3 (it runs on the thread that called `run()`, and `super()._dispatch_tool(action)` returns the observation), beside the `async def` form. Two ways to keep; harder to explain and to test. Say whether you see how it would work, and where it breaks (async Tools, `arun()`).
   - `other`, exactly.

Each vote with its strongest reason and the strongest reason against. Traditional Chinese as used in Taiwan, at most about 1000 characters. End with one JSON code block and nothing after it:
{"1":{"choice":"","change":""},"2":{"choice":"","change":""}}
