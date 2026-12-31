# Model providers

Cantus loads a chat model from a single `provider/model` string via `load_chat_model`. Eight provider prefixes are supported; the prefix selects the adapter, and everything after the first slash is passed through as the model id.

For a runnable walkthrough of every provider, start with [Quickstart (Model APIs)](./quickstart-providers.md). This page is the reference.

## The eight providers

| Prefix | Backend | Extra to install | API key variable | Default endpoint | Tool use |
| --- | --- | --- | --- | --- | --- |
| `openai` | OpenAI Chat Completions | `openai` | `OPENAI_API_KEY` | the SDK's default | yes |
| `anthropic` | Anthropic Claude | `anthropic` | `ANTHROPIC_API_KEY` | the SDK's default | yes |
| `google` | Google Gemini (`google-genai`) | `google` | `GOOGLE_API_KEY` | the SDK's default | yes |
| `groq` | Groq | `groq` | `GROQ_API_KEY` | the SDK's default | yes |
| `nvidia` | NVIDIA NIM (OpenAI-compatible) | `openai` | `NVIDIA_API_KEY` | `https://integrate.api.nvidia.com/v1` | yes |
| `ollama` | Local Ollama daemon (OpenAI-compatible) | `openai` | none | `http://localhost:11434/v1` | yes, if the model supports it |
| `mlx` | In-process `mlx-lm` on Apple Silicon | `mlx` | none | none (runs in your process) | no |
| `omlx` | Local omlx or mlx-omni-server (OpenAI-compatible) | `openai` | none | none: `base_url` is required | yes |

Install an extra with `pip install "cantus-agent[<extra>]"`. `cantus-agent[providers]` installs the `openai`, `anthropic`, `google` and `groq` extras together. The `ollama` and `omlx` extras are aliases of `openai`. There is no `nvidia` extra: for NVIDIA NIM, install `openai`. The `nvidia`, `ollama` and `omlx` adapters all run on the OpenAI SDK.

"Tool use" is the adapter's `supports_tool_use` attribute: whether `chat()` accepts a `tools=` argument. `MLXChatModel` raises `NotImplementedError` when given a non-empty `tools`. This does not limit `Agent`: the agent loop asks the model for JSON in plain text, so every provider, `mlx` included, can drive an agent.

## Loading a model

```python
from cantus import load_chat_model

chat = load_chat_model("openai/gpt-4o-mini")
# swap the string to change backends without touching the rest of your code:
# load_chat_model("anthropic/claude-sonnet-5-5")
# load_chat_model("ollama/gemma3:4b")
# load_chat_model("omlx/qwen2.5-coder-7b", base_url="http://localhost:8000/v1")
```

Keyword arguments go to the adapter's constructor:

- `api_key=` overrides the environment variable. Without either, the hosted adapters raise `MissingAPIKeyError` naming the variable they looked for. `ollama` and `omlx` need no key.
- `base_url=` points an OpenAI-compatible adapter (`openai`, `nvidia`, `ollama`, `omlx`) at another endpoint, for example an Ollama daemon on another host.

A spec without a slash, or with an unknown prefix, raises `ValueError`. What happens when an SDK is missing depends on the provider. For `ollama`, `omlx` and `mlx`, `load_chat_model` raises an `ImportError` that names the extra to install. For `openai`, `anthropic`, `google`, `groq` and `nvidia` it returns a model once the API key is set, and the first call then fails with Python's own import error, which does not name the extra: install `cantus-agent[openai]` (for `nvidia` too), `cantus-agent[anthropic]`, `cantus-agent[google]` or `cantus-agent[groq]`, not a package guessed from the error message.

## Using a model with an Agent

`Agent` takes a model handle, an object with `generate(prompt) -> str`. A `ChatModel` speaks `chat(messages)` instead, so wrap it in `ChatModelAsHandle`:

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("anthropic/claude-sonnet-5-5")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
```

The optional `system=` string is sent as the system message on every call.

## Calling a model directly

You can also talk to a `ChatModel` without an agent. `chat()` takes a list of `Message` objects and returns a `ChatResponse`:

```python
from cantus import Message, load_chat_model

chat = load_chat_model("groq/llama-3.3-70b-versatile")
response = chat.chat([
    Message(role="system", content="Answer in one sentence."),
    Message(role="user", content="What is an agent harness?"),
])
print(response.message.content)
```

Other keyword arguments of `chat()` and `stream()` go to the provider with the request, for example `stop_sequences=["END"]` for Claude and Gemini. Which arguments a model takes is up to the provider: newer Claude models refuse most values of `temperature`, so leave it out there. For Gemini, these arguments become part of `config`; a `config=` of your own is merged with them, and a field that you name in the call replaces the whole field in `config`.

Model ids belong to the provider and change over time; the ones on this page are examples.

## When an answer is cut off

A provider stops an answer at an output limit. `ChatResponse.stop_reason` is then `max_tokens`, and `ChatModelAsHandle` warns that the answer may be incomplete or empty. Python usually shows the same warning only once in a program or notebook session. The warning comes from `ChatModelAsHandle` only. When you call `chat()` yourself, look at `stop_reason`; `stream()` gives you text only, and `mlx` does not report this reason, so with `mlx` there is never a warning. An `Agent` reads JSON, so an answer that was cut off usually counts as a failed step. A smaller task or a shorter answer helps.

Claude needs a limit in every request. When you give none, cantus sets it to 16,000 tokens, and what the model thinks before it answers counts too. You pay for the tokens the model writes, not for the limit. In the worst case, an `Agent` that reaches the limit in all of its eight steps gets 128,000 output tokens; at $10 per million tokens that is about $1.28, plus the input. If strangers can write to your bot, set a spending limit in your provider account.

When you call a model directly, you can set the limit yourself: `max_tokens=8000` in `chat.chat(...)` for Claude, `max_output_tokens=8000` for Gemini. Leave room for thinking. `Agent` has no setting for it.
