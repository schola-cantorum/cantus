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
| `checks.py` | the rows of `traceability.md` marked *P* but for V2, 3.6 and 3.7; S3 for a hook, S5 without `super()`, S6 | `results-checks.txt`, Python 3.13.14. Compared by `diff` with 3.12.12 (the same) and 3.14.3 (the same but for a reply nested 50,000 deep, which 3.14 reads and refuses at the validation, not at the reading) |
| `v2.py` | row V2: 20 parameters of ordinary types receive the same values on 0.7.3 and on the prototype | same output on all three Pythons, by `diff` |
| `surface.py` | a real script with Ctrl-C, and a real Jupyter kernel (`ipykernel` 7.4.0): rows S1 to S5 with their controls | `results-surface-prototype.txt`, `results-surface-0.7.3.txt`; the same on 3.12.12, 3.13.14 and 3.14.3 by `diff`. They differ between 0.7.3 and the prototype only where the class has an `allow_tool`: **0.7.3 never asks it, and says nothing** |
| `mlxcheck.py <folder with a tokenizer>` | rows L1 to L5 with `mlx-lm` 0.32.2, `mlx` 0.33.0, the tokenizer of Qwen3 and a scripted model | `results-mlx.txt`. On 0.7.3's adapter: 256 tokens and `end_turn`; without the marker in the model's list the reply goes on behind it |
| `carry.py <folder of the trial>` | that the trial speaks for this prototype | `results-carry.txt`: 247 of 247 saved replies are read the same, 119 of 119 prompts are the same letter by letter |

cantus's own tests on the prototype, Python 3.13, without `tests/tui`: 4,388 pass, 22 fail. 3 of the 22 fail on 0.7.3 as well, because `smolagents` was not installed there. The other 19 read the prompt as one JSON text, call `_build_prompt`, or name the three fields of `Agent`: breaking changes B4, B5 and B11 of the spec.

**One design was dropped.** Giving the Tool a copy made before the check closes row C14, but a Tool that is to fill a list or write to an object from its `pre_hook` then fills the copy, without a word, and a connection or a lock cannot be copied at all (`copying_instead` in the results). The Tool therefore receives the very objects.
