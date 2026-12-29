---
id: T-0096
title: The memory tools tell the model what they really do
epic: 0001-tool-rename-phase-one
status: done
blocked_by: [T-0091]
---

## Context

`AutoMemory` gives a model four tools. The descriptions of two of them, which the model reads in every prompt, say what the
tools do not do (`main` at `68e8193`):

- `delete`: "Mark stored turns … as deleted" (`cantus/protocols/memory_auto.py:98-103`). It returns `len(recall(query))` and
  changes nothing. Run on 2026-12-29: "forget my phone", a scripted model calls `delete`, the result is `1`, and
  `recall("phone")` still returns the turn. So an agent on a chat platform can tell a person that their number is gone.
- `str_replace`: "replace every occurrence of `old` with `new` in those fields, and remember the modified turn(s)" (`:66-70`). It
  stores an edited copy; the original turn stays, the old text included.
- `cantus/adapters/anthropic_memory.py` says the same of both in its dict (`:94` for `delete`).

The number is not a number of matches either: `ShortTermMemory` ignores the query and returns every turn, BM25 and embeddings
return their best `top_k`. With two stored turns and the query `zzz`, `delete` answers `2`.

Decided by the committee on 2026-12-29, 5 to 0 (`.proj.specs/_reports/committee-2026-12-29-t-0091/`, Q2): in 0.7.3 only the
descriptions change; a real deletion is for the session epic.

It changes a text that a model receives, which is runtime behaviour, so `0000-maintenance` cannot hold it. It sits here because this
epic's spec is the last one that covered these tools. The user agreed on 2026-12-29 that it goes without a spec; the reviews stay (Comments).

## Deliverable

New descriptions of `delete` and `str_replace`, in `AutoMemory` and in the adapter's dict. The texts are in the test plan,
`.proj.specs/0001-tool-rename-phase-one/reports/T-0096/test-plan.md`. The adapter has texts of its own, because there a host program runs
the command.

Names, parameters, results and behaviour stay. An entry in the CHANGELOG's next section.

## Acceptance criteria

1. The prompt that an `Agent` sends holds the two new descriptions, and no text that says that a turn is or will be deleted.
2. The adapter's dict carries its two texts and claims no deletion that a cantus Memory does not make.
3. `delete` and `str_replace` remove no turn, as before. (A full `ShortTermMemory` pushes out its oldest turn when a copy is
   stored, as with every new turn.)
4. Names, argument schemas and return values of the four tools are unchanged.
5. The CHANGELOG says that the texts changed and does not promise what a bot will say.
6. Stage 7 runs, because the text enters every prompt of an agent with these tools.

## 給使用者（zh-TW）

`AutoMemory` 的 `delete` 對模型說「已標記為刪除」，其實什麼都沒刪；`str_replace` 說會取代文字，其實舊的那筆還在。學生的 bot 可能因此向別人保證「你的電話已經刪掉了」，但資料還在。這張票只改給模型看的說明，讓它說實話；功能、名稱和參數都不變。真的能刪除的功能，留給之後的 session epic。

這會改變模型收到的文字，屬於程式行為。你在 2026-12-29 同意不寫 spec，審查照做。

## Comments

- **Without a spec, by the user, 2026-12-29.** Question: 「要同意 T-0095 和 T-0096 不寫 spec，並核准合入 PR 143（`4fae00d`）嗎？」, below a
  table whose row for this ticket said: 「記憶工具的 `delete` 對模型說「已標記刪除」，其實什麼都沒刪；`str_replace` 說「已取代」，舊內容也還在。這次只把說明改成實情」.
  Answer: 「同意並核准合入」. Relayed by the coordinating session. Stages 5 to 9 run as usual.
- **Stage 5, coverage report** (2026-12-29, Python 3.13, macOS). Red runs before each text; 14 mutations and a control, all as expected.

  | Seam | Tests | Measured | Criterion | Uncovered, and why |
  |---|---|---|---|---|
  | the prompt of an agent | rows 1, 2 | R: failed on the old text, then passed; a lost sentence fails | 1 | what a model makes of it |
  | the adapter's dict | row 3 | R; mutation 3b fails at the second text | 2 | - |
  | `delete` | row 4 | mutations 4a, 4b fail at the comparison after the call | 3, 4 | BM25 and embeddings: read, not run (packages not installed) |
  | `str_replace` | rows 5, 6 | mutations 5a to 5f, 6, 6b fail; 5d at the call, because `Turn` refuses a blank turn | 3, 4 | as above |
  | argument schemas | row 7 | mutations 7a, 7b fail | 4 | `title` of a schema |
  | `memory_auto.py`, `anthropic_memory.py` | all | line coverage 100% and 100% | - | - |

- **Stage 8** (ADR-0018; surface: the Python API in a script, `python -I`, against the wheel built from `edd0104`, sha256
  `5f7b1d727d080627168eedd81e5d1f69f055db562faca8fa229f4e833f32354b`, fresh venv, Python 3.13, macOS; control: 0.7.2 from PyPI). One agent run each with
  `ShortTermMemory` and `MarkdownMemory`: the prompt holds the new texts, the control's the old one; `delete` answers `1` and the turn is still there; the
  file is byte for byte the same; `str_replace` leaves original and copy. Results equal in both builds. Later commits change a docstring, pages, tests and
  records, no text that a model reads. Not covered: a real model, BM25, embeddings, `cantus serve`.
- **Accepted, to be named when the merge is asked for:** a model can still say "deleted", because the result is a number beside the name `delete`;
  O15 (no comparison with a local model); the wording points S1 to S4 of `stage6.md`.
- **Stage 6 and 7:** `reports/T-0096/stage6.md`, `review/security-T-0096.md` (no finding at the threshold).
