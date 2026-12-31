# The trial before the tickets, 2026-12-31

*Run* on an Apple M1 with 8 GB: `mlx-community/Qwen3-1.7B-4bit` at `3b1b1768`, `mlx-lm` 0.32.2, thinking on, greedy, through cantus's `MLXChatModel` of `main` (256 new tokens for a reply), at most 8 turns. The messages, the rule's last line and the reading rule are those of `spec.en.md` with `ticket-rules.md`, rule 10, in a throwaway script (`trial.py`). Every reply is kept (`replies-*.json`).

**The limit was fixed and committed before the first run** (`a3aa81b3`, rule 15): at least 9 of questions 1 to 12 and 2 of 13 to 16; 0.7.3 at 2 or fewer of 1 to 16. Questions 17 to 24 are new and only reported.

| | 1 to 12 | 13 to 16 (two Tools) | 17 to 24 |
|---|---|---|---|
| New, 256 tokens | **11** | **1: the limit is missed** | 4 |
| 0.7.3, 256 tokens (control) | 0 | 0 | not run |
| New, 1,024 tokens (exploratory, after the miss) | 11 | 1 | 6 |

Of the eight that failed: in 15, 18 and 24 the thinking was cut off at 256 tokens again and again, and `MLXChatModel` does not say so; 13 and 16 have the right number but no Tool was used; 8, 17 and 20 are wrong answers of the model. Of all 65 replies, 21 were cut off inside the thinking and 4 inside the JSON behind it; one finished reply was refused, for a stray quotation mark behind its object (question 15).

The control used all 8 turns in every question and never ran a Tool: each of its 128 replies begins with thinking, which 0.7.3 does not accept. With 1,024 tokens the thinking was cut off in 6 of 54 replies instead of 21 of 65; questions 15 and 17 came right, 14 went wrong, and **the second half still misses the limit**. So more tokens help, and two Tools in a row stay beyond this model with this prompt.

`endtoken.py`: the first token that the chat template puts behind an assistant's text is `<|im_end|>` for both models here; with it alone as a stop Qwen ends its reply, with none it runs on.
