# Cantus Desktop Quickstart (Windows / macOS / Linux)

Five minutes from an empty folder to your first `Agent.run(...)` reply, using an API-key-backed chat model. This is the recommended entry point for first-time cantus users running on a desktop or laptop (i.e. anywhere outside Google Colab).

Colab support is paused; the [Colab quickstart](./quickstart.md) says what that means.

## Requirements

- Python 3.13 is recommended; 3.10 or newer works, but some dependencies no longer publish security fixes for 3.10. You need not install 3.13 yourself: `uv`, the next item, downloads it when it is missing. A project that already runs with 3.10 to 3.12 can stay as it is for now
- [`uv`](https://docs.astral.sh/uv/) installed — `brew install uv` on macOS, `pipx install uv` on most systems, or the [official installer](https://docs.astral.sh/uv/getting-started/installation/)
- An API key from a model provider. This walkthrough uses OpenAI; [Quickstart (Model APIs)](./quickstart-providers.md) shows the same steps for every other provider, hosted and local.

## Five-minute walkthrough

### 1. Install cantus

Create an empty folder for your project and open a terminal in it. Create a virtual environment there; without one, `uv pip install` stops with `No virtual environment found`:

```bash
uv venv --python 3.13
```

Activate it, so that `python` and `cantus` in this terminal are the ones inside it. Do this again in every new terminal you open for this walkthrough (the Windows lines were not tested; if PowerShell refuses to run the script, use cmd):

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

# Windows cmd
.venv\Scripts\activate.bat
```

Then install the package. The `openai` extra adds the OpenAI SDK, which step 5 needs:

```bash
uv pip install "cantus-agent[openai]"
```

`cantus-agent` publishes wheels for Linux, macOS, and Windows. Without an extra, it pulls a single runtime dependency (`pydantic`). It does not pull `bitsandbytes` — that package is gated behind `sys_platform == 'linux'` because its 4-bit quantization kernels target CUDA and are non-functional outside Linux + CUDA.

### 2. Provide an API key

```bash
# macOS / Linux
export OPENAI_API_KEY="sk-..."

# Windows PowerShell
$env:OPENAI_API_KEY = "sk-..."

# Windows cmd
set OPENAI_API_KEY=sk-...
```

### 3. Define a tool

```python
from cantus import tool, Agent, ChatModelAsHandle, load_chat_model

@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b

print(add(17, 25))  # a tool is still callable by hand
```

### 4. Load a chat model

```python
model = ChatModelAsHandle(load_chat_model("openai/gpt-4o-mini"))  # under docs tests: cantus_docs_model()
agent = Agent(model=model, tools=[add])
```

`load_chat_model("openai/gpt-4o-mini")` reads `OPENAI_API_KEY` from the environment and routes through the OpenAI Chat Completions API. The same factory accepts `"anthropic/claude-..."`, `"google/gemini-..."`, and `"groq/..."` once you install the matching extras (`uv pip install "cantus-agent[anthropic,google,groq]"`). `Agent` only speaks the Tier 1 `.generate(prompt) -> str` protocol, so a `ChatModel` must be wrapped in `ChatModelAsHandle` before it is passed in.

### 5. Run the agent

```python
state = agent.run("What is 17 plus 25?")
final = state.stream[-1]
print(getattr(final, "answer", final))
```

You should see `42` from the direct call, followed by the agent's own reply (with a capable model, also `42`, after it invokes `add`):

```text
42
```

## Serve via CLI

Once your `Registry` is exposed as a top-level binding in a module, you can start the FastAPI server from the shell — no need to write `import uvicorn` yourself. Install the `serve` extra:

```bash
uv pip install "cantus-agent[serve]"
```

In your project folder, create a folder named `mytools` and in it a file `app.py` with the lines below. `registry` holds the tools the server offers:

```python
# mytools/app.py
from cantus import Registry, tool


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


registry = Registry(tools=[add])
```

Turn on bearer auth from the first start. Generate a random token with a command that works on all three operating systems, and keep the value to yourself:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

In the shell that will run the server, set the token and put the current directory on the import path. `--registry-import mytools.app:registry` imports `mytools` from the current directory, and the `cantus` command does not add that directory by itself. Replace `<token>`, angle brackets included, with the value the command above printed; a server started with the literal `<token>` would accept a token anyone can read on this page:

```bash
# macOS / Linux
export CANTUS_SERVE_BEARER_TOKEN="<token>"
export PYTHONPATH=.

# Windows PowerShell
$env:CANTUS_SERVE_BEARER_TOKEN = "<token>"
$env:PYTHONPATH = "."

# Windows cmd
set CANTUS_SERVE_BEARER_TOKEN=<token>
set PYTHONPATH=.
```

Then start the server on loopback:

```bash
cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry
```

If `CANTUS_SERVE_BEARER_TOKEN` is not set, `--auth-mode bearer` exits with status 1 instead of starting. Callers send the token as `Authorization: Bearer <token>`.

**Security note.** Binding `127.0.0.1` keeps other machines out. A web page open in your own browser can still send requests to a server on loopback; the server refuses a tool call that a page on another site or another port sends (`403 Origin not allowed`), and any tool call that is not `application/json` (`415`), and bearer auth stands behind those checks as well as in front of every other program on the machine. This walkthrough never needs `--host 0.0.0.0`, because the tunnel below connects to `127.0.0.1`. With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool's name, description and arguments, need the token too, so a browser cannot open them. [`cantus.serve` core](./protocols/serve.md#documentation-routes) shows how to read the schema with `curl` and how to switch the routes off.

The CLI accepts overrides for `--host`, `--port`, `--auth-mode {none,bearer,api-key}`, `--dashboard` / `--no-dashboard`, and one or more `--channels DOTTED_PATH`. `--allow-unauthenticated-remote` lets an open server start on any host and accept calls from other machines without a credential; [the opt-out](./protocols/serve.md#local-and-remote-requests) says what that opens. Unset flags fall through to `CANTUS_SERVE_*` env vars and finally to `Settings` defaults; press `Ctrl-C` for a graceful uvicorn shutdown.

## Expose via Cloudflare Tunnel

With `cantus serve` running on `127.0.0.1` as started above, a single `cloudflared` invocation gives you a public HTTPS URL without opening any inbound firewall port. The server started above has no webhook route; for a bot, follow the [LINE](./channels/line.md) or [Telegram](./channels/telegram.md) page, which start a server of their own. Install `cloudflared` from the [official Cloudflare downloads page](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/), then in a second shell:

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

`cloudflared` prints a randomly-assigned `https://<slug>.trycloudflare.com` URL. Press `Ctrl-C` to tear the tunnel down — the URL stops resolving immediately.

**Security note.** The quick tunnel itself is unauthenticated: anyone who learns the URL can reach your FastAPI app, so keep the server on `--auth-mode bearer` as started above, and rotate the token between sessions. Auth does not stop every known problem: without the token, someone who knows the URL may still be able to stall the server or make it hold a lot of memory (not tested through a tunnel), so close the tunnel when you are done with it ([details](./protocols/serve.md#fail-fast-on-a-missing-token)). Bearer auth covers `/docs`, `/openapi.json` and `/redoc` as well: a request without the token gets `401`, locally or through the tunnel. The `/channels/*` webhook routes are not behind bearer auth; each checks its platform's own signature or secret instead. The read-only `/introspection` endpoints are enabled by default. Over the tunnel, `--auth-mode bearer` protects them alongside the `/tools` routes; with `auth_mode=none` and no opt-out, the server answers every request through the tunnel with `403`, except those that a channel's own route under `/channels/` serves ([local and remote requests](./protocols/serve.md#local-and-remote-requests)). The quick-tunnel mode writes no token to disk. If you later upgrade to a named tunnel, do not commit the resulting `cert.pem` to version control — it is the long-lived credential for your tunnel namespace.

## Inspect with `cantus tui`

`cantus tui` is a read-only terminal dashboard over a running server's `/introspection` and `/health` endpoints. Install the `tui` extra and point it at the same server (local or tunnelled). The server and the tunnel already hold two shells, so open a third one in the same folder, with the same Python environment active, and set the same token there; without it, `/introspection` and `/health` answer `401`:

```bash
# macOS / Linux
export CANTUS_SERVE_BEARER_TOKEN="<token>"

# Windows PowerShell
$env:CANTUS_SERVE_BEARER_TOKEN = "<token>"

# Windows cmd
set CANTUS_SERVE_BEARER_TOKEN=<token>
```

If your computer uses a proxy and you have version 0.7.2 or older, set `NO_PROXY` first, as **To a proxy** on the [Terminal UI page](./tui.md#the-three-authentication-modes) says: there the proxy can receive the token, even when the server is on your own computer. From version 0.7.3 on that is not needed. Now install the extra and start the dashboard:

```bash
uv pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

It opens five tabs — **Dashboard**, **Tools**, **Permissions**, **Dataflow**, and **Inspector** — switchable with keys `1`–`5`. Press `Enter` on a row in the Sessions list to jump to that run's step trace in the Inspector. Match `--auth-mode` to the server. With `--auth-mode bearer` it reads `CANTUS_SERVE_BEARER_TOKEN` from the environment; with `--auth-mode api-key` it reads `CANTUS_SERVE_API_KEY`. Treat both as secrets and never log or share them. The workflow step trace shows only de-sensitized summaries (tool names, argument key names, and result type names, never their values) when the server is `cantus serve`. Another server can send your token back. From version 0.7.3 on the TUI shows `***` in its place, [with some exceptions](./tui.md#when-a-server-sends-your-token-back); in version 0.7.2 or older it shows the token. So connect only to a server you trust. In version 0.7.1 the token can also appear on the error screen after a crash. [Terminal UI](./tui.md#the-three-authentication-modes) lists the other ways a token can get out. When you are done, press `q` here first, then stop the tunnel and the server. Otherwise a program that takes the port later can get the token. See [Terminal UI](./tui.md) for the full pane reference.

## Local LLMs via Ollama

`load_chat_model("ollama/...")` runs against a local [Ollama](https://ollama.com/download) daemon and works on macOS, Linux, and Windows without CUDA or `bitsandbytes`. The Linux-only 4-bit Gemma path (`LocalEnvironment.prepare_model`) is still available where supported, but Ollama is the recommended cross-platform local-LLM option.

After installing the daemon from [https://ollama.com/download](https://ollama.com/download), pull a model:

```bash
ollama pull gemma3:4b
```

Then use it from Python exactly like any other provider:

<!-- vv:skip: needs a running Ollama daemon -->
```python
from cantus import Agent, Message, load_chat_model

chat = load_chat_model("ollama/gemma3:4b")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

Tool-use availability is model-dependent: `OllamaChatModel.supports_tool_use` is `True` (inherited from `OpenAIChatModel`), but whether a particular Ollama model actually supports OpenAI-style function calling depends on that model's training; check it with a small `chat.chat(..., tools=[...])` call, with a JSON tool spec in the list, before relying on it. An agent's `@tool` tools do not use provider function calling. An agent needs a model that answers in the JSON form that cantus reads, and a small model may not. To try yours, define [the agent you will reuse](./quickstart-providers.md#the-agent-you-will-reuse) and then follow the **Ollama** section on that page.

## Local LLMs via MLX (Apple Silicon)

`load_chat_model("mlx/...")` runs a model **in-process** through Apple's [`mlx-lm`](https://github.com/ml-explore/mlx-lm), the native inference framework for M-series chips — no separate daemon or server, faster load times, and lower memory use than the llama.cpp backend Ollama uses on a Mac. Unlike the Ollama path, `MLXChatModel` is not OpenAI-compatible; it loads weights with `mlx_lm.load` and generates with `mlx_lm.generate` / `mlx_lm.stream_generate`.

> **Apple Silicon only.** This provider is supported **only on Apple Silicon (macOS arm64)**. On any other platform the `mlx` extras group resolves to empty and importing the adapter raises an `ImportError` telling you MLX needs Apple Silicon. Install it with:

```bash
uv pip install "cantus-agent[mlx]"
```

Then point `load_chat_model` at any Hugging Face / MLX model id (you supply your own; cantus does not download weights for you):

<!-- vv:skip: needs Apple Silicon and the mlx extra -->
```python
from cantus import Message, load_chat_model

chat = load_chat_model("mlx/mlx-community/Mistral-7B-Instruct-v0.3-4bit")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

> **No native function calling in this release.** `MLXChatModel.supports_tool_use` is `False` — mlx-lm has no native structured tool-call output, so passing a non-empty `tools` argument to `chat()` / `stream()` raises `NotImplementedError` rather than silently ignoring it. Use the Ollama path (or a cloud provider) when you need function calling. This is only about the `tools=` of `chat()` and `stream()`, which takes JSON tool specs. An agent's `@tool` tools do not use function calling, so you can give an agent an MLX model. An agent needs a model that answers in the JSON form that cantus reads, and a small model may not. To try yours, define [the agent you will reuse](./quickstart-providers.md#the-agent-you-will-reuse) and then follow the **MLX (Apple Silicon)** section on that page.

## Local LLMs via omlx (MLX server)

`load_chat_model("omlx/...")` talks to a **local OpenAI-compatible MLX server** that runs as a separate process on Apple Silicon — either [`omlx`](https://omlx.ai) (default `http://localhost:8000/v1`) or [`mlx-omni-server`](https://github.com/madroidmaq/mlx-omni-server) (default `http://localhost:10240/v1`). Unlike the in-process MLX path above, `OmlxChatModel` is a thin `OpenAIChatModel` subclass, so it runs on the openai SDK with **no new dependency** — install (or reuse) the openai extras:

```bash
uv pip install "cantus-agent[openai]"
```

Start your server of choice, then point `load_chat_model` at its `/v1` endpoint. **`base_url` is required** — omlx and mlx-omni-server listen on different ports, so there is no single sensible default and you must say which one you mean:

<!-- vv:skip: needs a local MLX server listening on the base_url -->
```python
from cantus import Message, load_chat_model

# omlx defaults to :8000/v1; pass http://localhost:10240/v1 for mlx-omni-server
chat = load_chat_model("omlx/qwen2.5-coder-7b", base_url="http://localhost:8000/v1")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

> **Function calling works here.** Unlike the in-process MLX path, `OmlxChatModel.supports_tool_use` is `True` — these servers implement OpenAI-style function calling, so you can pass a `tools=` argument (JSON tool specs, not `@tool` tools) to `chat()` / `stream()`. An agent's `@tool` tools do not need function calling. An agent needs a model that answers in the JSON form that cantus reads, and a small model may not. To try yours, define [the agent you will reuse](./quickstart-providers.md#the-agent-you-will-reuse) and then follow the **omlx or mlx-omni-server** section on that page. If the server is not running, `chat()` / `stream()` raise a `ConnectionError` naming the `base_url` instead of a raw httpx stack trace.

## Where to go next

- [Quickstart (Model APIs)](./quickstart-providers.md) — the same agent on each of the eight providers.
- [Quickstart (Build an Agent)](./quickstart-agent.md) — add an identity, a guardrail and memory, one piece at a time.
- [Cookbook: patterns](./cookbook/patterns.md) — runnable recipes for composing tools, hooks, workflows and memory.
- `cantus-agent[serve]` — offer your tools over HTTP; `serve()` runs no agent (`from cantus.serve import serve`).
- `docs/llm_wiki/research/cloudflare_tunnel_vs_ngrok.md` in the repository — why this walkthrough picks `cloudflared` over `ngrok` (free random subdomain, no auth token persisted, clean `Ctrl-C` teardown).
