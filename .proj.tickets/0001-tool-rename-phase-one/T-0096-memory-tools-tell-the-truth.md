---
id: T-0096
title: The memory tools tell the model what they really do
epic: 0001-tool-rename-phase-one
status: todo
blocked_by: []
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
epic's spec is the last one that covered these tools. **It starts only when the user has said that it may go without a spec.**

## Deliverable

New descriptions, in `AutoMemory` and in the adapter's dict, from one source:

- `delete`: "Returns how many stored turns the query finds. Nothing is removed: every turn stays stored and can be found again."
- `str_replace`: "Finds stored turns with the query and stores an edited copy of each, with every `old` replaced by `new`. The
  original turns are not removed, so the old text can still be found. Returns how many copies were stored."

Names, parameters, results and behaviour stay. An entry in the CHANGELOG's next section.

## Acceptance criteria

1. The prompt that an `Agent` sends holds the two new descriptions, and no text that says that a turn is or will be deleted.
2. The adapter's dict carries the same two texts.
3. `delete` and `str_replace` remove no turn, as before. (A full `ShortTermMemory` pushes out its oldest turn when a copy is
   stored, as with every new turn.)
4. Names, argument schemas and return values of the four tools are unchanged.
5. Stage 7 runs, because the text enters every prompt of an agent with these tools.

## 給使用者（zh-TW）

`AutoMemory` 的 `delete` 對模型說「已標記為刪除」，其實什麼都沒刪；`str_replace` 說會取代文字，其實舊的那筆還在。學生的 bot 可能因此向別人保證「你的電話已經刪掉了」，但資料還在。這張票只改給模型看的說明，讓它說實話；功能、名稱和參數都不變。真的能刪除的功能，留給之後的 session epic。

這會改變模型收到的文字，屬於程式行為，所以要你同意不寫 spec 才會開始。

## Comments
