# Evidence of epic 0007

| Folder | What | Where from |
|---|---|---|
| `prototype/` | the prototype of this epic and what was run on it, 2026-12-31 | made here |
| `trial-2026-12-31/` | whole runs with Qwen3 1.7B, new prompt against 0.7.3 | epic 0003, `reports/final-trial/`, commit `681f49c9`, unchanged |
| `reading-rule/` | the rules for reading a reply, compared on saved replies | epic 0003, `reports/reading-rule/`, the same |
| `user-questions.md` | questions and answers of the user, word for word | epic 0003, the same, with the opening questions in front |

Paths, rule numbers and row numbers inside the copied files are those of epic 0003.

## The prototype

Throwaway; not under review and not the implementation. `patch.py <folder>` turns a checkout of `6293b0a5` into it, `patch_mlx.py <folder>` does the same for `MLXChatModel`. All *run* on macOS, arm64, with Pydantic 2.14.4.

| Script | Shows | Result |
|---|---|---|
| `checks.py` | the rows of `traceability.md` marked *P* but for those below | `results-checks.txt`, Python 3.13.14. Compared by `diff` with 3.12.12 (the same) and 3.14.3 (the same but for arguments nested 50,000 deep, which 3.14 reads and refuses at the validation, not at the reading) |
| `repairs.py` | V1, V2, A1, A2, C1, C8, M10 to M13, D3, D8, names and surrogates in the prompt | `results-repairs-*.txt`. The sections marked `==` print the same on 0.7.3 and on the prototype, but for the name of the observation of a failed validation; the same on three Pythons by `cmp` |
| `bodyguard.py` | V1: the eight guards of the red team in a `pre_hook`, inside the Tool and in the check | `results-bodyguard.txt`: all 24 stop the call; the first two places on 0.7.3 too |
| `as-before/` | V1: the scripts with which the attack looked for differences, Tools with a hook and without one | `diff-hook.txt`, `diff-nohook.txt`: 0.7.3 against the prototype. Without a hook none; with one only the words of two errors |
| `sysrole.py <folder with a tokenizer>` | D10: a chat template that refuses the role `system`, with `mlx-lm` and a scripted reply | `results-sysrole.txt`: 0.7.3, the prototype before the repair, and after it. The template is written here in the manner of published ones; no such model was downloaded |
| `dictline.py` | V3, V4 and what the check shows; the committee's points 1, 2, 3 and 6 | `results-dictline.txt`, the same on 0.7.3 but for the line on the check. Point 4, by hand: `mypy --strict` takes `Book.model_validate(book)` and calls `book["title"]` an error |
| `pipcheck.sh` | K2 with two controls, without a network | `results-pip.txt` |
| `intro.py` | E1 over HTTP from a real `uvicorn` | `results-introspection.txt` |
| `trial7.py` | the harness of AC-13, through `Agent.run`, replies kept at `ChatModel.chat` | `results-trial7-scripted.txt`: a dry run with a scripted model on both versions. **Not run with a real model** |
| `v2.py` | row V2: 20 parameters of ordinary types receive the same values on 0.7.3 and on the prototype | same output on all three Pythons, by `diff` |
| `surface.py` | S1 to S7 with their controls and AC-14: a script with Ctrl-C, a script with a terminal, a real Jupyter kernel (`ipykernel` 7.4.0) | `results-surface-prototype.txt`, `results-surface-0.7.3.txt`; the same on 3.12.12, 3.13.14 and 3.14.3 by `diff`. They differ between 0.7.3 and the prototype where the class has an `allow_tool` (**0.7.3 never asks it, and says nothing**), where a reply stands in a fence, and by the assembler, which 0.7.3 lacks |
| `mlxcheck.py <folder with a tokenizer>` | rows L1 to L5 with `mlx-lm` 0.32.2, `mlx` 0.33.0, the tokenizer of Qwen3 and a scripted model | `results-mlx.txt`. On 0.7.3's adapter: 256 tokens and `end_turn`; without the marker in the model's list the reply goes on behind it |
| `carry.py <folder of the trial>` | that the trial speaks for this prototype | `results-carry.txt`: 247 of 247 saved replies are read the same, 119 of 119 prompts are the same letter by letter |

cantus's own tests on the prototype, Python 3.13, without `tests/tui`: 4,386 pass, 24 fail; two of these because the prototype now asks for Python 3.12 while CI still names 3.10 (K1). 3 of the other 22 fail on 0.7.3 as well, because `smolagents` was not installed there. The other 19 read the prompt as one JSON text, call `_build_prompt`, or name the three fields of `Agent`: breaking changes B2, B3 and B9 of the spec.

**Designs that were dropped.** Giving the Tool a copy made before the check closes row C14, but a Tool that is to fill a list or write to an object from its `pre_hook` then fills the copy, without a word, and a connection or a lock cannot be copied at all (`copying_instead` in the results).
Objects for Tools, in three forms, are in `objects-three-ways.md`; `count_params.py` counted who uses such parameters.
