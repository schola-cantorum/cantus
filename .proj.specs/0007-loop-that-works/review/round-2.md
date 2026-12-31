# Review round 2

> Later on 2026-12-31 the user took "Tools receive objects" out (「維持 dict」). The rows V1 to V14, C24, B2 and B3, and U3 and U9 that this file names are those of before; section 3.4 has four rows now, and the breaking changes and U10 moved up.

- Epic `0007-loop-that-works`, 2026-12-31. Packet: commit `226d3ef3b57affa41810fe40cf1066aabe73b9ac`, a clean checkout that nobody changed until the last reviewer had reported. Prompt: byte for byte that of round 1 (SHA-256 `bdbac9be…`). It names U1 to U6 as open; U7 to U9 were added after it was frozen.
- Four new reviewers on `claude-opus-5-6`, launched as in round 1; axis 4 with a shell and a new clone at this commit. The transcripts show no access to a round record.
- All four **complete**. Reports: `round-2-reports/`, paths of this computer replaced, nothing withheld.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness | 0 | 4 | 13 |
| 2 Verifiability | 0 | 9 | 10 |
| 3 Contract conflict | 0 | 6 | 12 |
| 4 Red team | 0 | 6 | 8 |
| **Sum** | **0** | **25** | **43** |

**Result: zero P0, so stage 3 passes at this commit.** There is no third round.

**Size signal** (workflow.md, stage 3): 25 P1 against a threshold of 5. It goes to the user with this count. The recommendation is not to split again, because of where they lie:

- **10 share one cause,** the translation between plain data for hooks and objects for the Tool, which was new in this round: 1-1, 1-2, 1-3, 4-F2 to F6, 3-F1, 3-F2. The cause was taken out, not repaired: a Tool with a hook works exactly as in 0.7.3.
- **12 are about how a criterion is judged or what a page says:** 2-1 to 2-9, 3-F4, 3-F5, 3-F6. The protocols they missed were run since.
- **3 are gaps of one sentence:** 1-4, 3-F3, 4-F1.

Against it: the simplification was made after the last round, so no reviewer of stage 3 has read it. One fresh agent attacks it (`attack.md`), as was done for epic 0003, where that attack found what the rounds had not. Answer of the user: *outstanding*.

**Corrected on the same day, after the challenge of the ticket cut.** The first reason above was not true when it was written: the attack found the same cause a third time. It is gone since the user took "Tools receive objects" out. And 4-F1 was behaviour, not a gap of one sentence; it is gone for the same reason. What speaks against a split now: 12 of the 25 had to do with objects (1-1 to 1-4, 3-1, 3-2, 4-F1 to F6); the other 13 are about judging, pages and one sentence, and the ticket cut keeps the one part that had new findings each time, `allow_tool`, in a ticket of its own. What speaks for it: 13 is still above 5.

| Input | SHA-256 (start) |
|---|---|
| `spec.en.md` | `69d6f891585b6951` |
| `traceability.md` | `48b748048a427056` |
| `requirement.md` | `0a48c952c4c1c2d5` |
| `reports/user-questions.md` | `1447d22c74a5edb1` |
| `reports/README.md` | `1be683b53b0419d0` |

## Where each finding went

The spec itself was changed, not a file beside it, so that the user reads one text. *Run* as in `round-1.md`. Row numbers are those after the change.

| Subject | Findings | Disposition |
|---|---|---|
| **Hooks see one thing, the Tool another** | 4-F2 to F6; 1-1, 1-2, 1-3, 1-6, 1-7, 1-14 (c); 2-10, 2-11; 3-F1, 3-F2, 3-F7 | **The case was dropped:** V4 and V5. A Tool with a hook is that of 0.7.3 in all points. *Run* against 0.7.3: the red team's cases, the first recipe of `patterns.md` |
| A guard for a dict in `allow_tool` | 4-F1 | C24, B2, point 5 of "The check". *Run*: with `model_dump()` all eight work |
| The line that repairs a guard fits one kind of type | 1-4, 4-F7, 4-F12 | `TypeAdapter(...)` lines in V11, V12, B2. *Run* for dataclass, list, dict, `Optional`, alias, on both versions |
| The sentence for the user, imported Tools | 3-F3, 4-F11 | it no longer lists ways; C12, C23, point 3 |
| Criteria without a protocol, vacuity or environment | 2-1, 2-2, 2-3, 2-4, 2-5, 2-9, 2-12, 2-13, 2-15, 2-17, 2-19; 3-F4 | V13; AC-08, 09, 10, 13, 14; K2; P11. *Run*: `surface.py` with all of S6 and the example in a kernel, `mlxcheck.py` with L7 and `generation_tokens`, `pipcheck.sh`, `intro.py`, `trial7.py` with a scripted model |
| Whose name a text holds | 2-6 | section 1, `<Class>` |
| "No page holds a false sentence" without an end; history of versions | 2-7, 2-8, 2-16; 3-F13, 3-F15; 1-16 | AC-11 and AC-12 with search terms and reasons; K1, K5, K9; the list of pages |
| `Careful` cannot be run by the page runner | 2-14, 3-F6 | K7 |
| The page on memory was to say something false | 3-F5 | corrected: `delete` deletes nothing |
| Awaitables, prefixes | 1-17 (a), 4-F13, 3-F17 | A2. *Run* |
| `Exception` only; ADR-0002 | 3-F8 | C22 |
| Keyword or position | 4-F10 | section 2: by keyword. *Run* |
| What a check cannot see | 4-F9 | C21, point 6 |
| Readers with a loop of their own | 4-F8 | P10, B10 |
| Fences, `None`, `bytes` | 1-8, 1-9 | the rule of 3.2; D8 |
| Edges of the prompt | 1-11, 1-12, 1-17 (b) | M12, M13, D2. *Run* |
| `generate_messages` | 1-10 | D3, B13 |
| Results, defaults, sets, new names | 1-13, 1-14 (a, b), 1-15 | V14, V1, K10, B15. A default that is no object of its type stays what it is |
| What the check sees without a parameter, names that the model invents | 1-5, 1-17 (d) | C8 |
| Open questions, ADR-0015, ludus, the text for `_dispatch_skill`, N+, ADR-0016 | 3-F9, F10, F11, F12, F14, F18 | K9, U10, "The check", "Not verified" |
| "Never copied" | 3-F16 | "on the way to the Tool" |
| T1 for a value of another type | 4-F14 | T1 |
| Comparing the JSON of a Tool | 2-18 | section 4; C4; A2 |
| **Not taken** | | |
| A string annotation (`from __future__ import annotations`) | 1-17 (c) | as in 0.7.3; goes to the ticket of V1 as a test. What it lets through: such a Tool may fail when it is made, as today |
