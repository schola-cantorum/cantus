# Agent: the core loop

`Agent` is where the framework's pieces meet: it drives the model's decisions, the registry's dispatch, and the EventStream's recording through a single bounded loop. The agent holds no conversation state of its own — everything lives in `AgentState.stream`, so every call to `run` starts from a clean slate.

## Class signature

<!-- vv:skip: class signature excerpt, method bodies omitted -->
```python
@dataclass(init=False)
class Agent:
    model: ModelHandle                    # any object with .generate(prompt) -> str
    soul: "Soul | None"                   # optional identity, put in front of the prompt

    def __init__(self, model, tools=None, *, soul=None): ...   # tools: a list of tools or a Registry

    @property
    def registry(self) -> Registry: ...   # the agent's tools, as a Registry
```

The constructor is `Agent(model, tools=None, *, soul=None)`. `tools=` takes a list of tools, which the agent copies into a new `Registry`, or a `Registry`, which it uses as it is, so a tool added to that `Registry` later reaches the agent too; `agent.registry` returns it. An agent created without `tools=` falls back to the global registry, which legacy code fills (possibly inside a library you use), and it also sees tools registered there later; see the Tool page's [migration notes](../protocols/tool.md#migrating-from-skill).

`ModelHandle` is a `Protocol`. Its minimal interface only requires `generate(prompt: str, **kwargs) -> str`. The object returned by the Gemma 4 loader satisfies it out of the box, and tests can pass in a `MockModel` that matches the same protocol.

## `step(state) -> Action | Observation`

`step` is the canonical single-step decision function. It takes an `AgentState`, builds a prompt, hands it to the model, and parses the model's reply into a `CallToolAction` or a `FinalAnswerAction`.

When the reply is not valid JSON — or when it parses but fails a check — `step` does **not** silently fall back to `FinalAnswerAction(answer=raw)`. Instead it returns a `ValidationErrorObservation`, so the loop never invents an answer out of unparseable text. The parse path enforces these cases:

- malformed JSON → `validator_name="action_parse"`, `error_type: json_syntax`
- the `action` object is missing both `tool_name` and `final_answer` → `validator_name="action_parse"`, `error_type: missing_field`
- a `tool_name` is present but not in the current (non-empty) registry → `validator_name="action_parse"`, `error_type: unknown_tool`
- a `final_answer` is present but empty after `str.strip()` → `validator_name="non_empty_final_answer"`

Because `step` can return either branch, callers must handle both an `Action` and an `Observation`. The run loop appends whichever one it gets straight onto the EventStream.

## `run(workflow_or_query, query=None, max_iterations=8, max_retries=3)`

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

model = ChatModelAsHandle(load_chat_model("openai/gpt-4o-mini"))  # under docs tests: cantus_docs_model()
agent = Agent(model=model)
state = agent.run("What's the weather in Taipei on 8/15?")
print(type(state.stream[-1]).__name__)
```

With no tools given, the model has nothing to call and answers directly, so the last event on the stream is the final answer. You should see:

```text
FinalAnswerAction
```

The first positional parameter is named `workflow_or_query` for forward compatibility, but the loop does not consult a workflow object: pass the query string directly (or as `query=`). `cantus.workflows` building blocks run on their own via `.run(input)` and do not go through `Agent.run`.

`run` returns an `AgentState`, which carries the `query` and the `stream`. The loop works like this:

1. Call `step()` to get an `Action` (or `Observation`) and append it to the stream.
2. If it is a `FinalAnswerAction` → return immediately.
3. If it is a `CallToolAction` → dispatch it through the registry, wrap the return value as an `Observation`, and append that to the stream.
4. If the result is a `ValidationErrorObservation` → nothing is re-run automatically; the observation stays on the stream, and the next round shows the LLM the feedback so it can correct itself.
5. If `max_iterations` is reached without a `FinalAnswerAction` → append a `MaxIterationsObservation` and return.

The default budgets are `max_iterations=8` and `max_retries=3`. Only `max_iterations` bounds the loop today: `max_retries` is accepted, but every validation failure simply uses up one iteration, so changing it does not change a run. A small model that does produce output can short-circuit to an empty `final_answer`; for such a model, callers may pass `max_iterations=12` to give the loop more room to converge. That is a caller-supplied override, not a framework default. It is not expected to help with the known limitation of 4-bit Gemma on Colab, where the default prompt path produced no output in every recorded E2B run (E4B not verified); see [Common errors → Known limitation (OQ-015)](../cookbook/errors.md#known-limitation-empty-output-on-the-default-prompt-path-oq-015).

## Three error-closing loops

| Observation                    | Triggered when                          | Message the LLM sees                                  |
| ------------------------------ | --------------------------------------- | ----------------------------------------------------- |
| `ToolErrorObservation`         | a tool or one of its hooks raises, the arguments fail validation, or the agent has no tools and the model names one | the exception type and message, or that the tool is not registered |
| `ValidationErrorObservation`   | a validator returns `Result(ok=False)`, or the model's reply fails to parse (including, when the agent has tools, a name that is not one of them) | the `feedback` string; the model decides what to do next round |
| `MaxIterationsObservation`     | `max_iterations` is reached             | `iterations`, `last_action_summary`, and a deep-copied `partial_state`; the loop ends |

An exception in a tool or a hook, arguments that fail validation, and a reply that does not parse go onto the stream, and the run goes on. In a few rare cases `agent.run` itself still raises an exception. Two examples: the model's reply holds a number that is thousands of digits long; or a tool returned an object that Python cannot copy, such as a `threading.Lock`, and the run then reaches `max_iterations`. An exception from the model itself stops the run: if `model.generate` raises, for example because the network is down or the API key is wrong, `agent.run` raises the same exception and you get no `AgentState`. If you want your program to go on after that, put `try` / `except` around `agent.run`. `run` also raises if you give it no query.
