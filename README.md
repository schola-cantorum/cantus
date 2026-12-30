<p align="center">
  <img src="assets/banner_hero.jpeg" alt="Cantus — a polyphonic framework for composing LLM agent harnesses">
</p>

<p align="center">
  <a href="https://pypi.org/project/cantus-agent/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/cantus-agent.svg"></a>
  <a href="LICENSE"><img alt="license ECL-2.0" src="https://img.shields.io/badge/license-ECL--2.0-green"></a>
</p>

<div align="center">

[繁體中文](README.zhTW.md)

</div>

# Cantus

> A polyphonic framework for composing LLM agent harnesses — designed for teaching.

Cantus (Latin: *song*, *chant*) is a teaching-oriented LLM agent framework. Two protocol kinds (Tool / Memory) plus hook helpers (Analyzer / Validator) and the `cantus.workflows` building blocks let learners and operators compose agents on their own computer, backed by a hosted or local model.

The Chinese-speaking LLM community refers to prompt engineering as *yǒng chàng* — literally "to chant" or "to incant". Cantus treats agent composition as a polyphonic chant — each protocol is a voice, and together they form an agent that sings back.

In Cantus, your code IS the chant — every `Tool`, `Memory`, and `Agent` is a verse that wields the LLM. The PyPI name `cantus-agent` makes the relationship explicit: you chant, the agent answers.

**Start here:** the [model API quickstart](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/site/quickstart-providers.md) or the [desktop quickstart](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/site/quickstart-desktop.md). Colab support is paused: versions after 0.7.1 are not supported there for now, so Colab users stay on `cantus-agent==0.7.1`, and should not expect local Gemma to answer there on that version either ([details](#google-colab-paused)).

## Install

Python 3.13 is recommended; 3.10 or newer works, but some dependencies no longer publish security fixes for 3.10. A project that already runs with 3.10 to 3.12 can stay as it is for now. The commands use [`uv`](https://docs.astral.sh/uv/) ([how to install it](https://docs.astral.sh/uv/getting-started/installation/)), which downloads 3.13 when your computer does not have it. Open a terminal in an empty folder for your project and create a virtual environment there:

```bash
uv venv --python 3.13
```

Activate it, and do this again in every new terminal you open (the Windows lines were not tested; if PowerShell refuses to run the script, use cmd):

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

# Windows cmd
.venv\Scripts\activate.bat
```

Then install the package:

```bash
# PyPI (recommended — reproducible, no Git clone). Distribution name is `cantus-agent`; import name remains `cantus`.
uv pip install cantus-agent==0.7.3

# Git source — escape hatch for tracking main, a feature branch, or a specific commit
uv pip install git+https://github.com/schola-cantorum/cantus@v0.7.3
uv pip install git+https://github.com/schola-cantorum/cantus@main
uv pip install git+https://github.com/schola-cantorum/cantus@<commit-sha>
```

The runtime extras (Gemma 4 + transformers + bitsandbytes) do not install on Python 3.15, and on 3.14 not with plain `pip`, only with `uv`: building `outlines-core`, a package they need, failed there (tried on macOS). Use the 3.13 environment from above:

```bash
uv pip install "cantus-agent[runtime]==0.7.3"
```

The serve extras (v0.4.0 — FastAPI app factory; pulls `fastapi`, `uvicorn`, `pydantic-settings`, plus `httpx`, `pynacl`, `websockets` and `google-cloud-pubsub` for the channel gateways):

```bash
uv pip install "cantus-agent[serve]==0.7.3"
```

## Desktop (Win / macOS / Linux)

Desktop and laptop users — see [`docs/quickstart-desktop.md`](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/quickstart-desktop.md) for a 5-minute API-key-backed walkthrough for Windows, macOS, and Linux (tried on macOS only, without a real API key).

## Serve Quickstart (v0.4.0)

Spin up the bundled FastAPI app on `127.0.0.1:8765` with a fresh `Registry`:

```python
from cantus.serve import serve
from cantus.core.registry import Registry
import uvicorn
app = serve(Registry())
uvicorn.run(app, host="127.0.0.1", port=8765)
```

This server has no authentication. Once it has tools, turn bearer auth on, even on loopback: before you start it, set the environment variables `CANTUS_SERVE_AUTH_MODE=bearer` and `CANTUS_SERVE_BEARER_TOKEN` (a long random value). Details: [`cantus.serve`](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/site/protocols/serve.md).

Hit the health endpoint to confirm the server is up:

```bash
curl http://localhost:8765/health
# {"status":"ok","cantus_version":"0.7.3"}
```

With bearer auth on, send the token as well. In the terminal where you run `curl`, set `CANTUS_SERVE_BEARER_TOKEN` to the same value first (bash or zsh): `curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/health`. If your computer uses a proxy, first run `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1` there; otherwise the proxy can receive the token.

## Multi-provider quickstart (v0.2.1)

Tier 2 ChatModel adapters let you point the same Agent at OpenAI, Anthropic, Google Gemini, Groq, or NVIDIA NIM instead of local Gemma; three local backends (Ollama, in-process MLX, and an omlx / mlx-omni-server endpoint) load through the same `load_chat_model` call. [`docs/site/quickstart-providers.md`](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/site/quickstart-providers.md) walks through all eight, and [`docs/site/quickstart-agent.md`](https://github.com/schola-cantorum/cantus/blob/v0.7.3/docs/site/quickstart-agent.md) builds an agent piece by piece with no API key. **You MUST wrap a `ChatModel` with `ChatModelAsHandle` before passing it to `Agent`** — the Agent only speaks the Tier 1 `.generate(prompt) -> str` protocol.

OpenAI (install `uv pip install "cantus-agent[openai]"`, set `OPENAI_API_KEY`):

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("openai/gpt-4o-mini")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

Anthropic (install `uv pip install "cantus-agent[anthropic]"`, set `ANTHROPIC_API_KEY`):

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("anthropic/claude-sonnet-4-6")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

cantus tests this against a stand-in for the API on one computer; nobody has tried it with a real key yet.

Google Gemini (install `uv pip install "cantus-agent[google]"`, set `GOOGLE_API_KEY`; uses `google-genai`, **not** the legacy `google-generativeai`):

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("google/gemini-3.6-flash")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

cantus tests this against a stand-in for the API on one computer; nobody has tried it with a real key yet.

Groq (install `uv pip install "cantus-agent[groq]"`, set `GROQ_API_KEY`):

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("groq/llama-3.3-70b-versatile")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

NVIDIA NIM (install `uv pip install "cantus-agent[openai]"` — NIM runs on the OpenAI SDK, so there is **no** `cantus-agent[nvidia]` extras; set `NVIDIA_API_KEY`):

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("nvidia/meta/llama-3.3-70b-instruct")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

`cantus-agent[providers]` installs the four primary adapters (OpenAI / Anthropic / Google / Groq) at once. NVIDIA NIM ships through `cantus-agent[openai]` since the NIM endpoint is OpenAI-compatible. cantus intentionally does **not** depend on LiteLLM at any layer, and the Google extras pulls only `google-genai` (the new unified Gemini API SDK), never `google-generativeai`.

## Google Colab (paused)

> **Colab support is paused.** Versions of cantus after 0.7.1 are not supported on Colab for now. If you use Colab, stay on `cantus-agent==0.7.1`; the notebook `task_template.ipynb` installs that version and the badges open it. It gets no later fixes, security fixes included.

> **Known limitation (OQ-015).** Do not expect the code below to print an answer, on 0.7.1 either. In every recorded run on Colab, 4-bit Gemma E2B produced no output on this default prompt; E4B, used below, has not been verified. Version 0.7.1 itself was not run on Colab; it is expected to behave the same. See [Common errors, section 8](https://github.com/schola-cantorum/cantus/blob/main/docs/site/cookbook/errors.md).

| Notebook | Audience | One-click launch |
| --- | --- | --- |
| `notebooks/task_template.ipynb` | End user — build your first agent | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.1/notebooks/task_template.ipynb) |
| `notebooks/admin_setup.ipynb` | Administrator — mirror Gemma 4 weights to Drive (run once before downstream users) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.1/notebooks/admin_setup.ipynb) |

See [`notebooks/README.md`](./notebooks/README.md) for the recommended order and tag-pinning conventions.

The default prompt path with local Gemma:

```python
from cantus import tool, Agent, mount_drive_and_load

@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b

model_handle = mount_drive_and_load(variant="E4B")
agent = Agent(model=model_handle, tools=[add])

result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

<p align="center">
  <img src="assets/banner_protocols.jpeg" alt="Cantus banner: the framework's voices woven together as musical staves">
</p>

## Two protocol kinds + hook helpers + workflows building blocks

Two protocol kinds:

- **Tool** — a function the agent can call (tool use). Decorate it with `@tool` (or subclass `Tool`) and give it to the agent with `Agent(model, tools=[...])`.
- **Memory** — conversation state and retrieval memory, read and written by your own code, not by the agent loop; ships `ShortTermMemory`, `BM25Memory`, `EmbeddingMemory`, `MarkdownMemory`, plus the `AutoMemory` wrapper that exposes any backend to the LLM as four tools (`auto.tools`, given to the agent with `tools=`).

Hook helpers (attached to one tool, not protocol kinds; they run when an agent calls that tool):

- **Analyzer** — a tool's `pre_hook`: tidies or converts the arguments before the tool runs. Use `@analyzer` or subclass `Analyzer`.
- **Validator** — a tool's `post_hook`: checks what the tool returned and gives back a `Result`; when it fails, the model sees your feedback instead of the value. Use `@validator` or subclass `Validator`.

Workflows building block:

- **`cantus.workflows`** — composition templates that chain tools, analyzers, and validators into a fixed flow. No longer a protocol kind in v0.3.0; pick the building block that fits your scenario.

## Documentation

The docs are published as a **VitePress site** in English and 繁體中文, with the source under [`docs/site/`](./docs/site/). Run `npm run docs:build` to build it locally. The `docs.yml` workflow builds both locales on every push and pull request; publishing to Cloudflare Pages is configured outside this repository, so no deploy step lives here. A NotebookLM-ready corpus is generated under [`docs/api/`](./docs/api/).

The site is the canonical home for the overview, quickstart, protocol guides, and cookbook. Two references live outside it:

- [llms.txt](./llms.txt) — single-file priming document for external LLMs
- [Developer LLM Wiki](./docs/llm_wiki/index.md) — internal contributor knowledge base (research, coding style, architecture, future work)

### Upgrade Guides

Per-version migration guides for breaking changes between adjacent releases:

- [v0.2 → v0.3](./docs/migrations/MIGRATION_v0.2_to_v0.3.md)
- [v0.3 → v0.3.1](./docs/migrations/MIGRATION_v0.3_to_v0.3.1.md)
- [v0.3 → v0.3.2](./docs/migrations/MIGRATION_v0.3_to_v0.3.2.md)
- [v0.3 → v0.3.3](./docs/migrations/MIGRATION_v0.3_to_v0.3.3.md)
- [v0.3.3 → v0.3.4](./docs/migrations/MIGRATION_v0.3.3_to_v0.3.4.md)
- [v0.3.4 → v0.3.5](./docs/migrations/MIGRATION_v0.3.4_to_v0.3.5.md)
- [v0.3.5 → v0.3.6](./docs/migrations/MIGRATION_v0.3.5_to_v0.3.6.md)
- [v0.3.6 → v0.4.0](./docs/migrations/MIGRATION_v0.3.6_to_v0.4.0.md)
- [v0.4.0 → v0.4.1](./docs/migrations/MIGRATION_v0.4.0_to_v0.4.1.md)
- [v0.4.1 → v0.4.2](./docs/migrations/MIGRATION_v0.4.1_to_v0.4.2.md)
- [v0.4.2 → v0.4.3](./docs/migrations/MIGRATION_v0.4.2_to_v0.4.3.md)
- [v0.4.3 → v0.4.4](./docs/migrations/MIGRATION_v0.4.3_to_v0.4.4.md)
- [v0.4.4 → v0.4.5](./docs/migrations/MIGRATION_v0.4.4_to_v0.4.5.md)
- [v0.4.5 → v0.4.6](./docs/migrations/MIGRATION_v0.4.5_to_v0.4.6.md)
- [v0.4.6 → v0.4.7](./docs/migrations/MIGRATION_v0.4.6_to_v0.4.7.md)
- [v0.4.7 → v0.5.0](./docs/migrations/MIGRATION_v0.4.7_to_v0.5.0.md)
- [v0.5.0 → v0.6.0](./docs/migrations/MIGRATION_v0.5.0_to_v0.6.0.md)
- [v0.6.0 → v0.7.0](./docs/migrations/MIGRATION_v0.6.0_to_v0.7.0.md)
- [v0.7.0 → v0.7.1](./docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md)
- [v0.7.1 → v0.7.2](./docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)
- [v0.7.2 → v0.7.3](./docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md)

The [`CHANGELOG.md`](./CHANGELOG.md) lists everything else (additive features, internal changes, security notes).

## License

ECL-2.0 — Educational Community License, Version 2.0. See [`LICENSE`](./LICENSE).
