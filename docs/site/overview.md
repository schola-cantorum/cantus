# cantus Framework Overview

`cantus` is a small agent framework built for teaching and research. It borrows the EventStream core from OpenHands, the decorator-first experience from smolagents, and the observability ideas from LangGraph. The result is a minimal runtime that runs inside a single notebook or on a local machine, with nothing to host.

## Four-Layer Architecture

```
+-----------------------------------------------------+
|  User Code        @tool + Memory subclass + hook    |  <- decorator-first
|                   helpers (analyzer / validator)    |
+-----------------------------------------------------+
|  Protocols        tool | memory (two protocol       |  <- two kinds + hook
|                   kinds) + analyzer / validator     |     helpers + workflows
|                   hook helpers + cantus.workflows   |     building blocks
+-----------------------------------------------------+
|  Core Runtime     Agent / EventStream / Action /    |  <- bounded loop
|                   Observation / Registry / Result   |
+-----------------------------------------------------+
|  Substrate        ModelHandle / Drive / Inspector   |  <- notebook-native I/O
+-----------------------------------------------------+
```

You write the top layer: plain Python functions that `@tool` turns into tools, Memory subclasses, and hook helpers. The framework supplies the two middle layers, the actual runtime. Underneath sits the environment, a model handle, a Drive mount, and stdout.

## Two Protocol Kinds, Hook Helpers, and Workflow Building Blocks

| Category                  | Role                                                                              | Return type        |
| ------------------------- | --------------------------------------------------------------------------------- | ------------------ |
| `tool` (protocol kind)    | A single atomic capability, such as a table lookup or an API call                 | Any value          |
| `memory` (protocol kind)  | Conversation state and retrieval memory (ShortTermMemory, BM25Memory, EmbeddingMemory, MarkdownMemory, plus the AutoMemory wrapper) | The relevant memory interface |
| `analyzer` (hook helper)  | A tool's `pre_hook`: tidies or converts the tool's arguments before its body runs | dict, or one value |
| `validator` (hook helper) | A tool's `post_hook`: judges the tool's return value and can send feedback to the model | `Result(ok, ...)`  |
| `cantus.workflows`        | A namespace of building blocks for composing tools into a flow                    | Any value          |

cantus has exactly two protocol kinds: `tool` (callable) and `memory` (stateful, defined as a class). `analyzer` and `validator` are hook helpers rather than protocol kinds; they are attached to one tool and run around that tool's body when an agent calls it, rather than being dispatched on their own. Composition lives in the `cantus.workflows` building blocks, which ship five patterns: `PromptChain`, `Router`, `Parallel`, `OrchestratorWorker`, and `EvaluatorOptimizer`. The function-call schema the LLM sees comes from the `spec_for_llm()` of each Tool you pass to an agent with `tools=`.

## Model Providers

A model is selected with a `"<provider>/<model_id>"` spec, for example `"anthropic/claude-sonnet-4-6"`. cantus ships eight provider prefixes:

| Prefix      | Backend                                              |
| ----------- | ---------------------------------------------------- |
| `openai`    | OpenAI Chat Completions                              |
| `anthropic` | Anthropic Claude                                     |
| `google`    | Google Gemini                                        |
| `groq`      | Groq                                                 |
| `nvidia`    | NVIDIA NIM (OpenAI-compatible endpoint)              |
| `ollama`    | Local Ollama server                                  |
| `mlx`       | In-process MLX on Apple Silicon                      |
| `omlx`      | Local MLX server over an OpenAI-compatible HTTP API  |

## Channels

A channel brings the messages of a chat platform to your own code, which decides what to do with them; cantus never answers by itself. There are four:

- **LINE** and **Telegram** — webhook channels that receive inbound messages over HTTP.
- **Discord** — a realtime gateway connection, with Ed25519-verified interaction requests (it cannot reply to those yet).
- **Google Chat** — delivered over Pub/Sub. It receives messages; it cannot reply yet.

## Command-Line Tools

- **`cantus serve`** exposes a tool registry as a FastAPI app. The app factory supports three auth modes (`none`, `bearer`, `api-key`) and ships read-only introspection endpoints so you can inspect a running session.
- **`cantus tui`** is a Textual dashboard for watching sessions, tools, permissions, and the event stream from the terminal.

## Relationship to OpenHands, smolagents, and LangGraph

- **OpenHands**: we keep the `Action` / `Observation` / `EventStream` design wholesale, and wrap the errors of tools, hooks, arguments and model replies as observations, so they normally do not stop the loop. An exception from the model itself stops it.
- **smolagents**: the decorator-first ergonomics come from here, but we do not adopt the CodeAgent approach of executing LLM-written code directly. We use explicit dispatch instead.
- **LangGraph**: we skip the graph compilation step, but we keep the replay promise at the core. After a run, `Inspector(state.stream).replay()` prints its whole history, until your program ends; the [EventStream page](./core/event-stream.md#why-frozen) explains the limits.

The only runtime dependency of the core install is `pydantic`, so it drops straight into a notebook with a single `pip install`.

## Documentation Map

- `overview.md` (this page): the four-layer architecture, the two protocol kinds plus hook helpers and workflow building blocks, and the comparison to related projects.
- `quickstart-desktop.md`: from an empty folder to your first agent run on Windows, macOS or Linux, plus serving and tunnelling.
- `quickstart-providers.md`: the same agent against each of the eight model APIs.
- `quickstart-agent.md`: build an agent piece by piece — tools, identity, guardrail, memory.
- `quickstart.md`: the Colab quickstart. Colab support is paused; the page says what that means.
- `protocols/{tool,analyzer,validator,memory,debug}.md`: three entry-point examples and common pitfalls for the two protocol kinds (`tool` / `memory`) and the hook helpers (`analyzer` / `validator`); composition templates live in the `cantus.workflows` building blocks.
- `core/{agent,event-stream,inspector}.md`: the internal data structures of the runtime.
- `cookbook/{patterns,errors,tips}.md`: common combinations and troubleshooting.
- `llms.txt` (repository root): a priming document for external LLMs, explained in `docs/llms-txt.md` in the repository (not part of this site).
