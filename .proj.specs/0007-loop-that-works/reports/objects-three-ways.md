# Shall a Tool receive a `Book` instead of a dict in v0.8.0? Three ways

> **Decided on 2026-12-31: C.** The committee voted 5:0 for it (`.proj.specs/_reports/committee-2026-12-31-epic-0007/`), the user answered 「維持 dict」 (`user-questions.md`). Two sentences below were corrected by the committee and then run (`prototype/dictline.py`): what the check shows is not "the same as the model sent", and the line runs the validation a second time.

Written on 2026-12-31 for the committee and the user. The question concerns only Tools with a parameter that is a Pydantic model, a dataclass, or a container of them. `str`, `int`, `list[str]` and the like are not affected.

**Who uses it (*run*, `prototype/count_params.py`, with a control that finds two):** no Tool of ours. 45 Tools on the English pages, 43 on the Chinese ones, 50 in the migration guides, 216 in the tests, 1 in the notebook, 1 in the package: none has such a parameter. The quickstarts teach `str`, `int` and defaults. The pages do teach a `Book` as the **result** of a Tool or of a `pre_hook` (`cookbook/patterns.md`, `cookbook/errors.md`, `protocols/validator.md`); that works today and does not change in A and C.
Not known: what students wrote on their own, and ludus.

| | A: objects without a hook, dicts with one | B: objects everywhere | C: as today, not in v0.8.0 |
|---|---|---|---|
| Breaks from 0.7.3, with an error | `book["title"]`, `Book(**book)` in a Tool without a hook | the same in every Tool and in its hooks | nothing |
| **Changes without an error** (*run*) | a guard for a dict inside a Tool without a hook: 6 of 8 usual ways; **later, any hook that is added disables 6 of 8 guards for objects, in the Tool and in `allow_tool`** (found by the attack); a field with `exclude=True` reaches the Tool, and the model through an f-string | a guard for a dict inside a Tool, and 6 of 8 such guards in a `pre_hook`; a `post_hook` that removes a field by looking for a dict | nothing |
| `allow_tool` shows | a `Book` or a dict, depending on the hook | a `Book` | a dict, always; the same as the model sent |
| The same Tool over HTTP | gets a dict, so it needs a line for both | the same | gets a dict there too: one way to write it |
| Odd to teach | adding a hook to a working Tool changes what it receives | nothing | the annotation says `Book` and a dict arrives, as today |
| On a page, in two sentences | "A Tool gets the `Book` that its annotation names. If the Tool has a `pre_hook` or `post_hook`, it gets a dict instead." | "A Tool and its hooks get the `Book` that the annotation names. If you wrote a check for a dict before 0.8.0, it may let calls through now: rewrite it." | "The model sends a dict, and your Tool receives one, checked against `Book`. Begin with `book = Book.model_validate(book)` to work with a `Book`." |
| Later | "with a hook" can still become objects, a second break for those Tools | done | objects can come as a choice of the student, for example `@tool(objects=True)`, and break nothing |
| Rows and tickets | 109 rows, six tickets | about 109, six tickets; more pages | about 15 rows fewer, B2, B3, U3 and U9 fall away; what is left of ticket D fits beside `allow_tool`, so five tickets |
| Reviewed | the attack after round 2: findings 1, 2 and 4 of its five P1 come from this rule | round 1 found its fault | it is 0.7.3 |

**The line for C.** Not `Book(**book)`: it works today and raises `TypeError` on the day a `Book` arrives. `Book.model_validate(book)` works with both (*run*). For a dataclass `P(**p)`, for a list `TypeAdapter(list[Book]).validate_python(books)`. One trap exists today and stays: a model with an alias. The dict has the field's name, so `Book(**book)` and `model_validate` both miss the value and fall back to its default without an error (*run*, `prototype/dictline.py`); `ConfigDict(populate_by_name=True)` on the model avoids it (*run*).

**For A or B.** The annotation tells the truth, and `book.title` is what a student expects to write. It was agreed on 2026-12-05 and again on 2026-12-31, before anybody had run what it does to old guards.

**Recommendation of the session that writes the spec: C.** Three times, in round 1, in round 2 and in the attack, this point produced the worst findings, each time a new one, and no lesson of ours uses it. What it costs: a student who writes `book.title` without the line gets an `AttributeError` in the stream, as today.
