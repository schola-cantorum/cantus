# Trial of the default prompt, 2026-12-31

Everything here is *run*, on an Apple M1 with 8 GB, `mlx-lm` 0.32.2, `mlx` 0.33.0, greedy decoding. Models from huggingface.co, downloaded with the user's consent (`../user-questions.md`) and deleted on the same day:
`mlx-community/Qwen3-1.7B-4bit` at `3b1b1768`, `mlx-community/gemma-3-1b-it-4bit` at `2d44e83d`. Both are far smaller than the models that the pages recommend. Nothing here says how a larger model, Gemma 4 or a server such as Ollama answers.

## Single replies (`trial.py`, `results-single.txt`, `replies/`)

Twenty fixed questions per wording: a first reply that has to call the right Tool with the right arguments (8), the answer after the Tool's result (8), an answer without a Tool (4). Qwen's thinking is switched off. Counted by the parser of 0.7.3 (*as is*) and by one that takes the object at the start of the reply
and ignores what follows (*start*).

| Wording | Layout | Qwen as is | Qwen start | Gemma as is | Gemma start |
|---|---|---|---|---|---|
| `today` (control) | one JSON text, no rule | 0 | 0 | 0 | 0 |
| `rule_after` | the same, rule with placeholders behind it | 2 | 8 | 0 | 2 |
| `example_after` | the same, rule with filled-in examples | 16 | 18 | 0 | 0 |
| `turns_rule` | conversation, rule with placeholders | 14 | 17 | 0 | 2 |
| `turns_example` | conversation, rule with examples | 16 | 19 | 0 | 8 |
| **`turns_remind`** | the same, with a reminder after each result | **16** | **19** | **0** | **11** |
| `plain_sig` | conversation, Tools as `name(argument: type)` | 14 | 16 | 0 | 4 |
| `plain_call` | conversation, Tools as an example call | 16 | 18 | 0 | 8 |

Chosen: `turns_remind`. Why Gemma has 0 as is: `mlx-lm` does not stop at `<end_of_turn>` for this model, so something always follows the object. Gemma also copies parts of the JSON Schema into the arguments; cantus drops unknown names, so that does no harm unless a parameter has such a name (`title`).

Corrections on the way: the first judge refused arguments with additional names, which cantus accepts; all saved replies were judged again. The first runs of `trial.py` had the names `prompts2.py` and `prompts3.py`.

## Whole runs on new questions (`loop.py`, `results-loop.txt`)

Twelve questions that no wording was tuned on, at most five turns, through cantus's `MLXChatModel` as it is on `main`: 256 tokens for a reply, Qwen's thinking on. Here "first" is an earlier and looser reading rule: everything up to the last `</think>` is dropped, then the first object counts, wherever it stands. **The rule of the spec has not been measured in whole runs**, and the full replies of these runs were not kept. The row "0.7.3" is the parser of 0.7.3 with the new wording, not 0.7.3 as a whole.

| Model | Parser | Runs that end as wanted | Calls of the model |
|---|---|---|---|
| Qwen3 1.7B | 0.7.3 | 0 of 12 | 60 |
| Qwen3 1.7B | first | 11 of 12 | 23 |
| Gemma 3 1B | 0.7.3 | 0 of 12 | 60 |
| Gemma 3 1B | first | 3 of 12 | 51 |

So the wording alone does not make either model run through `MLXChatModel`; a rule that passes over the thinking does it for Qwen, whose thinking stands in front of every reply. Gemma 3 1B stays too weak: it calls a Tool for "Name two planets" and puts the schema into the arguments.

## Limits

Twenty and twelve questions, two models, one run each. The wording was chosen on the twenty. A difference of one or two is no difference.
