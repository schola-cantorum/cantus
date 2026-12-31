You are one of five members of a decision committee (Astra, Sol, Neon, Sonnet, Opus; five different AI models) for the open-source project cantus (PyPI `cantus-agent`), a teaching framework for LLM agents for senior-high-school students in Taiwan. You work ALONE; your answer is recorded word for word. You need no tools: do not call any. Everything that matters stands below.

Epic 0007 (v0.8.0) lets a local model use Tools. One of its parts was that a Tool with a Pydantic parameter receives the object, not the dict that it receives since 0.7. The user agreed to that part on 2026-12-31, before it was known what it does to students' old checks. Three rounds of review have changed exactly this part each time. Choose A, B or C from the comparison, or say in one sentence what else. Your vote is advice; the user decides.

Your vote with its strongest reason, the strongest reason against, and one sentence that has to stand on the page if your choice wins. Traditional Chinese as used in Taiwan, at most about 400 characters. End with one JSON code block and nothing after it:
{"choice":"","sentence":""}

##### The comparison, written by the author of the spec, who recommends C as the coordinating session does; look for what both overlook
# Shall a Tool receive a `Book` instead of a dict in v0.8.0? Three ways

Written on 2026-12-31 for the committee and the user. The question concerns only Tools with a parameter that is a Pydantic model, a dataclass, or a container of them. `str`, `int`, `list[str]` and the like are not affected.

**Who uses it (*run*, `prototype/count_params.py`, with a control that finds two):** no Tool of ours. 45 Tools on the English pages, 43 on the Chinese ones, 50 in the migration guides, 216 in the tests, 1 in the notebook, 1 in the package: none has such a parameter. The quickstarts teach `str`, `int` and defaults. The pages do teach a `Book` as the **result** of a Tool or of a `pre_hook` (`cookbook/patterns.md`, `cookbook/errors.md`, `protocols/validator.md`); that works today and does not change in A and C.
Not known: what students wrote on their own, and ludus.

| | A: objects without a hook, dicts with one | B: objects everywhere | C: as today, not in v0.8.0 |
|---|---|---|---|
| Breaks from 0.7.3, with an error | `book["title"]`, `Book(**book)` in a Tool without a hook | the same in every Tool and in its hooks | nothing |
| **Changes without an error** (*run*) | a guard for a dict inside a Tool without a hook: 6 of 8 usual ways; a field with `exclude=True` reaches the Tool, and the model through an f-string | the same, and 6 of 8 such guards in a `pre_hook`; a `post_hook` that removes a field by looking for a dict | nothing |
| `allow_tool` shows | a `Book` or a dict, depending on the hook | a `Book` | a dict, always; the same as the model sent |
| The same Tool over HTTP | gets a dict, so it needs a line for both | the same | gets a dict there too: one way to write it |
| Odd to teach | adding a hook to a working Tool breaks it (with an error) | nothing | the annotation says `Book` and a dict arrives, as today |
| On a page, in two sentences | "A Tool gets the `Book` that its annotation names. If the Tool has a `pre_hook` or `post_hook`, it gets a dict instead." | "A Tool and its hooks get the `Book` that the annotation names. If you wrote a check for a dict before 0.8.0, it may let calls through now: rewrite it." | "The model sends a dict, and your Tool receives one, checked against `Book`. Begin with `book = Book.model_validate(book)` to work with a `Book`." |
| Later | "with a hook" can still become objects, a second break for those Tools | done | objects can come as a choice of the student, for example `@tool(objects=True)`, and break nothing |
| Rows and tickets | 109 rows, six tickets | about 109, six tickets; more pages | about 15 rows fewer, B2, B3, U3 and U9 fall away; what is left of ticket D fits beside `allow_tool`, so five tickets |
| Reviewed | the rule only by the attack after round 2 | round 1 found its fault | it is 0.7.3 |

**The line for C.** Not `Book(**book)`: it works today and raises `TypeError` on the day a `Book` arrives. `Book.model_validate(book)` works with both (*run*). For a dataclass `P(**p)`, for a list `TypeAdapter(list[Book]).validate_python(books)`. One trap exists today and stays: a model with an alias. The dict has the field's name, so `Book(**book)` and `model_validate` both miss the value and fall back to its default without an error (*run*, `optC.py`); `ConfigDict(populate_by_name=True)` on the model avoids it (*run*).

**For A or B.** The annotation tells the truth, and `book.title` is what a student expects to write. It was agreed on 2026-12-05 and again on 2026-12-31, before anybody had run what it does to old guards.

**Recommendation of the session that writes the spec: C.** Three times this point produced the worst findings, each time a new one, and no lesson of ours uses it. What it costs: a student who writes `book.title` without the line gets an `AttributeError` in the stream, as today.
