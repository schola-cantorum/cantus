# Cookbook: Common Errors and Fixes

Below are the mistakes students hit most often with cantus. Each entry shows the code that breaks, the error you get back, and the shortest fix.

## 1. Calling a tool that doesn't exist

When the LLM misspells a tool name, the agent loop does not raise. `step` returns a `ValidationErrorObservation` with `validator_name="action_parse"` whose feedback names the error type and lists the tools the agent has, and the loop feeds it back to the model. The examples on this page drive the agent with a *scripted model* so each mistake is reproducible:

```python
from cantus import Agent, ValidationErrorObservation, tool


class ScriptedModel:
    """Stands in for the LLM: replies come from a fixed list, in order."""

    def __init__(self, replies: list[str]) -> None:
        self.replies = list(replies)

    def generate(self, prompt: str, **kwargs) -> str:
        if len(self.replies) > 1:
            return self.replies.pop(0)
        return self.replies[0]  # keep repeating the last reply


@tool
def search_book(topic: str) -> str:
    """Search the catalog."""
    return f"books about {topic}"


# The LLM produced {"action": {"tool_name": "serch_book", ...}}  # typo
agent = Agent(model=ScriptedModel([
    '{"thought": "look it up", "action": {"tool_name": "serch_book", "args": {"topic": "sci-fi"}}}',
    '{"thought": "give up", "action": {"final_answer": "no books found"}}',
]), tools=[search_book])
state = agent.run("find a science fiction novel")

# Inspect the stream: the feedback's first two lines are the error type and the detail
for ev in state.stream:
    if isinstance(ev, ValidationErrorObservation):
        print(ev.validator_name)
        for line in ev.feedback.splitlines()[:2]:
            print(line)
# -> action_parse
# -> error_type: unknown_tool
# -> detail: tool_name 'serch_book' not in current tool registry; available: ['search_book']
```

Fix: often nothing. The LLM sees that list and can use the right name on its next turn. If it keeps getting the name wrong, give the tool a simpler name, or raise `max_iterations` so that it gets more turns.

## 2. Pydantic argument validation fails

A tool's argument schema is derived from its function signature. If the LLM passes a value of the wrong type, Pydantic rejects it:

```python
from cantus import tool

@tool
def search_book(topic: str, n: int = 5) -> str:
    """Search the catalog."""
    return f"{n} books about {topic}"

# Observed: passing n="abc"
# -> ToolErrorObservation(message="args validation failed: ValidationError: ...")
```

Fix: print `search_book.spec_for_llm()["args_schema"]` and check which field the LLM gave the wrong type for. You can loosen the constraint with `Optional[int]` or a default value.

```python
print(search_book.spec_for_llm()["args_schema"])
# -> {"properties": {"topic": {"title": "Topic", "type": "string"}, "n": {"default": 5, "title": "N", "type": "integer"}}, "required": ["topic"], ...}
```

## 3. Validator doesn't return a Result

A validator's contract is that it **must return a `Result`**. Otherwise `__call__` raises `TypeError` directly. (`validator` and `analyzer` are tool hook helpers, not protocol kinds — attach them to a tool so they run during dispatch.)

```python
from cantus.hooks import validator
from pydantic import BaseModel

class Book(BaseModel):
    isbn: str

def checksum_ok(isbn: str) -> bool:
    return len(isbn) == 13  # stand-in for the real checksum

@validator
def ensure_isbn(book: Book):
    """Wrong example: returns a bool."""
    return checksum_ok(book.isbn)  # TypeError!

try:
    ensure_isbn(Book(isbn="9780441013593"))
except TypeError as exc:
    print(exc)
# TypeError: Validator ensure_isbn must return Result, got bool
```

Fix:

```python
from cantus import Result

@validator
def ensure_isbn(book: Book) -> Result:
    """Verify the ISBN checksum."""
    if checksum_ok(book.isbn):
        return Result.success(book)
    return Result.failure("ISBN checksum is wrong, please recheck the digits.")
```

The string passed to `Result.failure` is fed back to the LLM as a `ValidationErrorObservation`, so write it as feedback the LLM can read and act on.

## 4. `@debug` and `@tool` in the wrong order

`@debug` must sit on the **outermost** layer, because it wraps a protocol instance that has already been built:

```python
from cantus import debug, tool

# Wrong
try:
    @tool
    @debug
    def f(x: int) -> int:
        """Double x."""
        return 2 * x
except TypeError as exc:
    print(type(exc).__name__)
# TypeError: @debug can only wrap a Tool or hook helper (Tool, Analyzer, Validator); got function. Make sure @debug is on top: `@debug` then `@tool`.

# Correct
@debug
@tool
def f(x: int) -> int:
    """Double x."""
    return 2 * x
```

Fix: always put `@debug` on top. Python applies decorators bottom-up, so `@tool` must first turn the function into a `Tool` instance before `@debug` can receive that instance. `@debug` also accepts the `Analyzer` and `Validator` hook helpers.

## 5. Using a decorator for Memory → ImportError

Memory is the only class-only protocol. It deliberately has no decorator entry point:

```python
try:
    from cantus import memory
except ImportError:
    print("no @memory decorator")

try:
    from cantus import register_memory
except ImportError:
    print("no register_memory either")
```

Fix: always subclass `Memory` and write a class:

```python
from cantus import Memory
from cantus.protocols.memory import Turn

class TopicMemory(Memory):
    def __init__(self):
        self.turns: list[Turn] = []
    def remember(self, turn): self.turns.append(turn)
    def recall(self, query): return [t for t in self.turns if query in t.user]
```

The reasoning: state can't be expressed with a single function call, and forcing it into a decorator would only mislead students.

## 6. The agent loop won't stop

If the LLM keeps returning `CallToolAction` and never returns `FinalAnswerAction`, the loop runs until it reaches `max_iterations`. The framework then appends a `MaxIterationsObservation` at the end:

```python
from cantus import MaxIterationsObservation

# A model that never returns final_answer:
agent = Agent(model=ScriptedModel([
    '{"thought": "search again", "action": {"tool_name": "search_book", "args": {"topic": "sci-fi"}}}',
]), tools=[search_book])
state = agent.run("query", max_iterations=8)
if isinstance(state.stream[-1], MaxIterationsObservation):
    print("Hit the cap after", state.stream[-1].iterations, "iterations")
    print("Last event:", state.stream[-1].last_action_summary)
```

Two ways to fix it:

1. Backstop: set `max_iterations` to a sensible range (usually 5–10).
2. Adjust the prompt: tell the model explicitly to "return final_answer once you have N books."

## 7. Tool-call grammar parse failure

When the LLM returns invalid JSON, or the thought/action structure is wrong, `parse_tool_call` raises `GrammarError`:

```python
from cantus.grammar.tool_call import parse_tool_call, GrammarError

raw = '{"thought": "ok"}'  # missing action
try:
    parse_tool_call(raw)
except GrammarError as e:
    print(e)  # -> missing required keys 'thought' or 'action'
```

Common causes:

- The LLM wrote `thought` as a list or dict (it must be a string).
- `tool_name` is not the name of a tool in the registry (or in the enum of `build_schema(registry)`).
- `args` was written as a string instead of an object.

Fix: constrain decoding with `outlines` / `xgrammar` using the schema from `build_schema(registry)`, or supply few-shot examples in the prompt.

You should see, across the runnable examples in sections 1 to 7:

```text
action_parse
error_type: unknown_tool
detail: tool_name 'serch_book' not in current tool registry; available: ['search_book']
Validator ensure_isbn must return Result, got bool
TypeError
no @memory decorator
no register_memory either
Hit the cap after 8 iterations
missing required keys 'thought' or 'action'
```

## 8. 空 FinalAnswer 與小模型 robustness (Empty FinalAnswer and small-model robustness)

### Known limitation: empty output on the default prompt path (OQ-015)

With 4-bit Gemma 4 E2B loaded through `mount_drive_and_load`, the default prompt path produced no output at all in every recorded run on Colab. Every model output was the empty string, every turn became an `action_parse` error of type `json_syntax`, and `agent.run` ended with `MaxIterationsObservation`, without a tool call or a final answer. This is a different failure from the empty `final_answer` that the safeguards below handle: here the model's whole output is empty, so nothing parses. cantus 0.6.0 and the Tool-rename builds tested have it. cantus 0.7.0 ships with it as a known limitation: the prompt assembly (`cantus/core/agent.py`, with the tool specs from `cantus/core/registry.py`), the grammar (`cantus/grammar/`) and the loader (`cantus/model/`) are unchanged since the build tested on the T4 (verified with `git diff fdf6359..0427e97`), so 0.7.0 behaves the same (inferred; 0.7.0 itself was not run on Colab). cantus 0.7.1 has it too (also inferred, not run on Colab): since 0.7.0 those files are unchanged, except for install hints, docstrings and one type annotation in `cantus/model/`.

- **Verified** on a Colab L4 and a Colab T4 (transformers 5.22.1, torch 2.14.1, greedy decoding, five queries with `max_iterations=12`): all 120 outputs of each run were empty, on `cantus-agent==0.6.0` and on the Tool-rename builds tested (`c7a4888` on the L4, `fdf6359` on the T4).
- **Verified on the L4, for one prompt:** the first generated token is the end-of-turn token with probability 0.94, so greedy decoding returns nothing, and five runs with the model's default sampling returned nothing either. Wrapped in the tokenizer's chat template, the same prompt got an answer in the model's own tool-call shape, which cantus's parser does not accept; with one instruction line appended and no chat template, it got a JSON object.
- **Verified on the T4:** the model and the loader work outside the agent loop; loading the model and generating from a bare prompt that states the output wanted returns text.
- **Not verified:** the notebook's default variant, E4B, which has never been run on this path; the cause on a T4, where no diagnostic was made; default sampling on a T4; other package versions (the student notebook installs `transformers` unpinned).
- **Verified in the code:** unless a `Soul` supplies one, `Agent` sends one bare JSON string with no chat template and no instruction about the output format, and `ModelHandle.generate` tokenizes it as it is, with no grammar constraint.
- **Inferred, not run:** the cause is not specific to the variant. So E4B is not expected to behave differently, and more retries or a larger `max_iterations` are not expected to help.
- The same loader serves the 4-bit path outside Colab, which was not run. Nothing here is a claim about models loaded with `load_chat_model` and wrapped in `ChatModelAsHandle`; they were not run for this question either.

A fix is planned for a later release and tracked as OQ-015 in the repository's `.proj.specs/OPEN-QUESTIONS.md`.

### Safeguards for a model that does produce output

The rest of this section describes these safeguards. It is not evidence that E2B or E4B works on the default path.

With a small model that does produce output, for example Gemma 4 E2B (2B parameters) behind a prompt path that works, you can hit this: `agent.run` returns `FinalAnswerAction(answer="")` on the very first turn and ends the loop, without ever calling a tool. The agent looks finished, but it did nothing. One explanation is that sub-3B models cut corners under grammar-constrained decoding, when a caller has wired such a decoder in; the default prompt path does not (see the known limitation above). Since `final_answer` accepts any string, the empty string is the cheapest legal output in tokens, so that is what the model reaches for. Since v0.1.2, cantus closes this shortcut on four levels:

1. **Schema-level `minLength: 1` constraint**: `build_schema()` in `cantus/grammar/tool_call.py` adds `{"type": "string", "minLength": 1}` to the `final_answer` field, so a grammar-constrained decoder such as `outlines` / `xgrammar` won't emit an empty string during generation. The default `ModelHandle` does not use such a decoder; this level applies only when the caller wires one in.

2. **Runtime check `ValidationErrorObservation(validator_name="non_empty_final_answer", ...)`**: `agent.run` does not go through a grammar-constrained decoder by default, so this is the check that applies there (and when calling `agent.step()` directly or testing with a mock model): `_parse_action()` checks `final_answer.strip() != ""` after parsing. On failure it appends `ValidationErrorObservation(validator_name="non_empty_final_answer", feedback="FinalAnswerAction.answer must be non-empty after str.strip(); call a tool or write a substantive answer")` to `state.stream`, and the next iteration shows the model that feedback, until `max_iterations` is exhausted. `parse_tool_call` in `cantus/grammar/tool_call.py` rejects an empty `final_answer` (a length check, not `strip()`) with a `GrammarError`, without this `validator_name`.

3. **Suggested `max_iterations=12` for sub-3B models that do produce output**: `Agent.run` defaults to `max_iterations=8`, which is enough for 4B+ models. But sub-3B models (Gemma 4 E2B and other 2B-class instruct variants) can burn through 8 retries before producing a non-empty answer, so passing `max_iterations=12` explicitly gives them more headroom:

   ```python
   state = agent.run("Find a science fiction novel", max_iterations=12)
   ```

   Note that this is a caller-supplied override, not a framework default — keep `8` for 4B+ models. On the default prompt path on Colab it did not help 4-bit E2B: the runs behind the known limitation above used `max_iterations=12` and got no output (E4B not verified).

4. **Observe the retry sequence with EventStream replay**: before a non-empty answer appears, the stream picks up one or more `ValidationErrorObservation(validator_name="non_empty_final_answer", ...)` entries. Use `state.stream.replay()` to see the full retry trace. The replay below is illustrative, not a recorded run; on the default path, 4-bit Gemma on Colab is not expected to produce it today (see the known limitation above):

   <!-- vv:skip: needs Colab and Google Drive -->
   ```python
   from cantus import Agent, mount_drive_and_load

   handle = mount_drive_and_load(variant="E4B")
   agent = Agent(model=handle, tools=[search_book])
   state = agent.run("Find a poetry collection", max_iterations=12)
   print(state.stream.replay())
   # [0] Action :: CallToolAction :: CallToolAction(thought='...', tool_name='search_book', args={'topic': 'poetry'})
   # [1] Observation :: ToolObservation :: ToolObservation(tool_name='search_book', result='5 books about poetry')
   # [2] Observation :: ValidationErrorObservation :: ValidationErrorObservation(validator_name='non_empty_final_answer', feedback='FinalAnswerAction.answer must be non-empty ...')
   # [3] Action :: FinalAnswerAction :: FinalAnswerAction(thought='...', answer='There are 5 books about poetry.')
   ```

A single `ValidationErrorObservation(validator_name="non_empty_final_answer", ...)` in the EventStream means the next iteration shows the model the feedback; nothing is re-run automatically (see the Agent page). If every turn instead ends in `action_parse` with `json_syntax` and the raw output is empty, you are seeing the known limitation above, which neither E4B nor more retries is expected to fix (inferred). For a model that does produce output, if three or more `non_empty_final_answer` entries appear in a row within the same `agent.run`, switching to a larger model that does produce output is usually more practical than adding more retries. Until the known limitation is fixed, that does not include E4B through `mount_drive_and_load` (inferred).
