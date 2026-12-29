You are one of five members of a decision committee (five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students. You work ALONE in this round; where the members differ on something that matters, a discussion follows. Your answer is recorded word for word.

The working directory is a public clone (`main` at 68e8193). READ ONLY: no edits, installs, network, or `python` commands. `PLANS/` is not part of `main`. Look things up in the code; cite `path:line`; mark what you infer or remember. The user alone approves merges and releases, changes of the public interface, and going without a spec; on those you advise.

Read `PLANS/T-0091-questions.md`. New since then, run by the coordinating session with the published 0.7.2 and the network blocked, `Agent(model=ChatModelAsHandle(load_chat_model(...), system="You are terse.")).run("hi")` for each provider:
- anthropic (SDK 0.125.0): TypeError, `max_tokens` is missing, before any network use, with and without `system`.
- **google (google-genai 0.8.0, which cantus resolves to; the extra allows >=0.3,<1): with `system`, as the README shows it, `TypeError: Models.generate_content() got an unexpected keyword argument 'system_instruction'`; without `system` it reaches the network.** The adapter passes `system_instruction` and `tools` at the top level (`cantus/model/providers/google.py:55-90`); the SDK takes them in `config=` (from memory for `tools`).
- openai, groq, nvidia, ollama, omlx: reach the network. mlx: not run.
The tests of both adapters use fakes that take every keyword (`tests/providers/`).

A release 0.7.3 is being prepared, the last one for Python 3.10 and 3.11.

Decide:
Q1. `expose_as_anthropic_memory_tool`: A, B, C or D, and when.
Q2. `delete` of AutoMemory: A, B, C or D, and when.
Q3. Anthropic without `max_tokens`: A, B, C or a mix. If a default: which number, and why (a JSON action or a long final answer has to fit; too large costs money or is refused by older models). What does a reader see when an answer is cut off?
Q4. Google: repair in 0.7.3 together with Q3 as one ticket, or otherwise? What has a test to look like so that a fake cannot hide such a fault again (both adapters, the lowest and the newest SDK that the extras allow)? Is there another place of the same kind?
Q5. Your advice to the user: may the repair of Q2, Q3 and Q4 go without a spec, reviews kept?

Traditional Chinese as used in Taiwan, at most about 2000 characters. End with one JSON code block and nothing after it:
{"Q1":{"option":"","when":""},"Q2":{"option":"","when":""},"Q3":{"option":"","default":0},"Q4":{"in_0_7_3":"yes/no","one_ticket_with_Q3":"yes/no","test":""},"Q5":"yes/no"}
