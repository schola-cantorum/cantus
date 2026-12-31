# Review round 1

> Later on 2026-12-31 the user took "Tools receive objects" out (「維持 dict」). The rows V1 to V14, C24, B2 and B3, and U3 and U9 that this file names are those of before; section 3.4 has four rows now, and the breaking changes and U10 moved up.

- Epic `0007-loop-that-works`, 2026-12-31. Packet: commit `da2cfa28354b25707fcd88f65131e14676c77769`, a clean checkout that nobody changed until the last reviewer had reported. Prompt: `review/prompt.md`, SHA-256 `bdbac9beda010fa1f4f46ccad5e5ca8282874a5a4fcf07206f3b293fdf259ff4`, frozen before.
- Four new reviewers on `claude-opus-5-6`, one axis each, started without this session's conversation. Axes 1 to 3 as `harness-reviewer` (reading only), axis 4 as `general-purpose` with a shell and a clone at that commit, whose `origin` was removed. The transcripts show no access to a round record. The project's instructions and memory index were loaded by the host, as always.
- All four **complete**. Reports: `round-1-reports/`; paths of this computer were replaced. **One finding of axis 4 (F20, P2) is withheld** from the repository: it concerns 0.7.3 as well and is not public. The coordinating session has it and tells the user.

| Axis | P0 | P1 | P2 |
|---|---|---|---|
| 1 Completeness | 0 | 8 | 17 |
| 2 Verifiability | 0 | 9 | 10 |
| 3 Contract conflict | 0 | 4 | 16 |
| 4 Red team | 0 | 7 | 13 |
| **Sum** | **0** | **28** | **56** |

**Zero P0, so stage 3 would pass here.** Round 2 is held all the same, because the repair of 4-F1 changes what hooks receive, and nobody has reviewed that.

| Input | SHA-256 (start) |
|---|---|
| `spec.en.md` | `1f4a78c35b0c70a6` |
| `traceability.md` | `64815d253c8dfce7` |
| `requirement.md` | `647d46aca6f767c1` |
| `reports/user-questions.md` | `1447d22c74a5edb1` |
| `reports/README.md` | `81f2019d509470ca` |

## Where each finding went

"1-3" is axis 1, finding 3. *Run*: `reports/prototype/` shows the repair on Python 3.12, 3.13 and 3.14.

| Subject | Findings | Disposition |
|---|---|---|
| **An old guard in a hook lets the call through without a word** | 4-F1 | **The case was dropped:** hooks and `validate_args` go on receiving plain data; only the Tool and the check get objects. *Run*, all eight guards. What stays, a guard inside the Tool, is V15 and U9 |
| Copying broke live objects from an override | 4-F2 | Only dicts and lists of an action are copied (V12). *Run* |
| A replaced `generate`, a replaced `_build_prompt`, a copied `step`, `_parse_action` | 4-F3, 1-14, 4-F4, 1-3 | D3, M10, M11, S6. *Run* |
| Names of Tools and validators open a line; half a surrogate pair | 4-F5, 1-6, 3-F4, 1-7 | section 4, "on one line", row 7, fixtures. *Run* |
| The example pasted on 0.7.3 | 4-F6 | a first line that stops it there (spec, Examples; AC-14). *Run* |
| What the student approves without seeing it; asked again; misspelt; lost with `replace` | 4-F7, F8, F9, F14, F15, F18; 1-12 | C15, C18, C20, C21; seven points of "The check" |
| The sentence for the user was still not complete | 1-2, 3-F10 | the sentence names every way by which own code can hold the object; C14; a default that a hook leaves out is a fresh one. *Run* |
| `async def`: order, generators, `@validator`, `def` that returns a coroutine | 1-5, 4-F13 | A1, A2. *Run* |
| `@debug` hid the names of parameters | 1-4, 4-F16 | names come from the Tool's schema, not from the signature. *Run* |
| The same Tool over HTTP gets a dict | 1-1, 3-F3 | V14, B2, the example with `model_validate`. *Run* |
| `parse_tool_call` and the agent judge differently today | 2-6, 3-F2 | P10 speaks of the wrapping only |
| Unknown Tool in C9; overlapping rows | 2-7, 2-11, 1-13 | C6, C9, C10 say which holds |
| Introspection shows the new names | 1-8, 3-F19 | E1, B7, B15 |
| Stage-8 protocols claimed but not run; vacuity | 2-1, 2-2, 3-F6, 3-F7 | `surface.py` covers S1 to S7 and AC-14, *run* on both versions; AC-10 and AC-14 state their vacuity |
| `pip` and `dev` versions | 2-3 | K2 with a control |
| MLX judged by a stand-in only; L5 | 2-4, 2-5, 2-15, 2-16, 1-18, 3-F13 | AC-09 with the real `mlx-lm`; L1, L2, L3, L5; B14 |
| Ways that are not dispatch, MCP | 2-8 | C13 names those that are tried |
| Pages | 2-9, 1-23, 3-F11, F12, F14 | the list of pages |
| 0.7.4 against the published "no later repair"; tag before the gate | 3-F1, F18 | the spec's section on repairs; U8 |
| `allow_tool` is no seam | 3-F5 | "The check", last paragraph |
| An exception of an inner agent's check reaches the outer model; T6 printed a prompt | 3-F8, F9 | C22, the section on secrets; T6 |
| Texts, versions, limits without a frame | 2-10, 2-12, 2-13, 2-14, 2-17, 2-18, 2-19; 1-16, 1-17 | section 1, 2.1; K1; P9, P11, P12, V16, D8; AC-07, 10, 11, 13; marks *P* corrected |
| Rows that were missing | 1-9, 1-10, 1-15, 1-19, 1-21, 1-22, 3-F16 | V9, D4, D9, M8, N1b, the AC column |
| Vocabulary, N+, open questions, `_dispatch_skill` | 3-F15, F17, F20; 1-24, 1-25 | sections 1 and 3.2; K1, K9 |
| `prompt_assembler` in the class body | 4-F10 | T11, M6. *Run* |
| `max_retries` ends a guessing game; the old way to say no counts | 4-F12 | kept as decided on 2026-12-05; N1b, N7 and B6 say it |
| The end token in a page's text | 4-F19 | P5 |
| **Not taken** | | |
| Wrapping changes a mixin outside the agent too | 4-F11 | only for an answer that is no yes or no; named in C7. What it lets through: a mixin that other code uses for a third answer gets an error there |
| Positional-only parameters beside `**kwargs` of the same name | 1-11 | what it lets through: in `def t(path="/a", /, **kw)` the check sees the model's `path`, the Tool its own default. Nobody was found to write that |
| A parameter `self` of an imported Tool | 4-F17 | the check is asked, then the call fails; the Tool does not run |
| Shapes of section 2 without a criterion | 1-20 | K6 finds each name, AC-05 the fields; "frozen" goes to the ticket of the assembler |
