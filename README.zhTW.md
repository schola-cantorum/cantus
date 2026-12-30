<p align="center">
  <img src="assets/banner_hero.jpeg" alt="Cantus — 用於編排 LLM agent harness 的複音框架">
</p>

<p align="center">
  <a href="https://pypi.org/project/cantus-agent/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/cantus-agent.svg"></a>
  <a href="LICENSE"><img alt="license ECL-2.0" src="https://img.shields.io/badge/license-ECL--2.0-green"></a>
</p>

<div align="center">

[English](README.md)

</div>

# Cantus

> 為教學設計、用來編排 LLM agent harness 的複音（polyphonic）框架。

Cantus（拉丁文：*song*、*chant*）是一個以教學為核心的 LLM agent 框架。兩個 protocol kind（Tool ／ Memory）加上 hook helper（Analyzer ／ Validator）與 `cantus.workflows` building block，讓學員與 operator 能在自己的電腦上組合 agent，背後接雲端或本機的模型。

中文 LLM 社群把 prompt engineering 稱作「*詠唱*」。Cantus 把 agent 的組合視為一段複音聖詠 —— 每個協定是一條聲部，合起來就形成一個會回唱的 agent。

在 Cantus 裡，你寫的 code 就是詠唱本身——每一個 `Tool`、`Memory`、`Agent` 都是一段詠唱詞，駕馭著 LLM。套件名 `cantus-agent` 把這層意思點出來：你詠唱，agent 回應。

**從這裡開始：**[模型 API Quickstart](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/quickstart-providers.md)，或[桌面版 Quickstart](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/quickstart-desktop.md)。Colab 目前暫停支援：0.7.1 之後的版本不支援在 Colab 上使用，Colab 使用者請固定使用 `cantus-agent==0.7.1`；就算用這一版，也不要期待本機的 Gemma 在那裡會回答（[說明](#google-colab暫停支援)）。

## Install

建議 Python 3.13，3.10 以上都可以用，但有些相依套件的安全修正不再支援 3.10。已經用 3.10 到 3.12 跑起來的專案目前不必重做。下面的指令使用 [`uv`](https://docs.astral.sh/uv/)（[安裝方式](https://docs.astral.sh/uv/getting-started/installation/)）；電腦上沒有 3.13 時，它會自動下載。先為你的專案建立一個空資料夾，在裡面開終端機，並建立虛擬環境：

```bash
uv venv --python 3.13
```

接著啟用它；每開一個新的終端機，都要再啟用一次（Windows 的兩行沒有實測；PowerShell 不肯執行這個 script 時，請改用 cmd）：

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

# Windows cmd
.venv\Scripts\activate.bat
```

然後安裝套件：

```bash
# PyPI（推薦 —— reproducible，不必 clone Git）。Distribution 名稱是 `cantus-agent`；Python import 名稱仍然是 `cantus`。
uv pip install cantus-agent==0.7.2

# Git 安裝路徑 —— 用於追蹤 main / feature branch / 特定 commit 的 escape hatch
uv pip install git+https://github.com/schola-cantorum/cantus@v0.7.2
uv pip install git+https://github.com/schola-cantorum/cantus@main
uv pip install git+https://github.com/schola-cantorum/cantus@<commit-sha>
```

Runtime extras（Gemma 4 + transformers + bitsandbytes）在 Python 3.15 上裝不起來，在 3.14 上只能用 `uv` 裝，用 `pip` 會失敗：它需要的 `outlines-core` 在那裡建置失敗（在 macOS 上試過）。請用上面建立的 3.13 環境安裝：

```bash
uv pip install "cantus-agent[runtime]==0.7.2"
```

Serve extras（v0.4.0 —— FastAPI app factory；會一併安裝 `fastapi`、`uvicorn`、`pydantic-settings`，以及 channel gateway 用的 `httpx`、`pynacl`、`websockets`、`google-cloud-pubsub`）：

```bash
uv pip install "cantus-agent[serve]==0.7.2"
```

## 桌面（Win / macOS / Linux）

桌面與筆電使用者請看[桌面版 Quickstart](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/quickstart-desktop.md)：五分鐘的 API key 流程，適用於 Windows、macOS 與 Linux（只在 macOS 上實測，沒有用真的 API key），不需要設定本機 LLM。

## Serve Quickstart（v0.4.0）

用一個新的 `Registry` 在 `127.0.0.1:8765` 啟動內建的 FastAPI app：

```python
from cantus.serve import serve
from cantus.core.registry import Registry
import uvicorn
app = serve(Registry())
uvicorn.run(app, host="127.0.0.1", port=8765)
```

這個 server 沒有開認證。加入 tool 之後，就算只綁 loopback 也請開 bearer auth：啟動之前，先設好環境變數 `CANTUS_SERVE_AUTH_MODE=bearer` 與 `CANTUS_SERVE_BEARER_TOKEN`（一個夠長的隨機值）。細節見 [`cantus.serve`](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/protocols/serve.md)。

打 health endpoint 確認 server 已就緒：

```bash
curl http://localhost:8765/health
# {"status":"ok","cantus_version":"0.7.2"}
```

開了 bearer auth 之後，要一起送出 token。請先在執行 `curl` 的那個終端機，把 `CANTUS_SERVE_BEARER_TOKEN` 設成同一個值。下面的寫法適用於 bash 與 zsh：`curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/health`。如果你的電腦有用 proxy，請先在那裡執行 `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`，否則 proxy 可能收到 token。

## 多 provider 快速上手（v0.2.1）

Tier 2 ChatModel adapter 讓同一個 Agent 改接 OpenAI、Anthropic、Google Gemini、Groq 或 NVIDIA NIM，不再侷限於本地 Gemma；另有三個本機後端（Ollama、in-process MLX，以及 omlx / mlx-omni-server 端點）也走同一個 `load_chat_model`。八家的完整步驟見 [`docs/site/zh-tw/quickstart-providers.md`](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/quickstart-providers.md)；不需要 API key、一塊一塊把 agent 組起來的版本見 [`docs/site/zh-tw/quickstart-agent.md`](https://github.com/schola-cantorum/cantus/blob/v0.7.2/docs/site/zh-tw/quickstart-agent.md)。**把 `ChatModel` 餵給 `Agent` 之前一定要先用 `ChatModelAsHandle` 包一層**——Agent 只認得 Tier 1 `.generate(prompt) -> str` 介面。

OpenAI（`uv pip install "cantus-agent[openai]"`，並設定 `OPENAI_API_KEY`）：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("openai/gpt-4o-mini")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

Anthropic（`uv pip install "cantus-agent[anthropic]"`，並設定 `ANTHROPIC_API_KEY`）：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("anthropic/claude-sonnet-4-6")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

cantus 用本機的模擬 server 測過這個範例，還沒有人用真的 key 試過。

Google Gemini（`uv pip install "cantus-agent[google]"`，並設定 `GOOGLE_API_KEY`；使用 `google-genai`，**非**舊版 `google-generativeai`）：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("google/gemini-3.6-flash")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

cantus 用本機的模擬 server 測過這個範例，還沒有人用真的 key 試過。

Groq（`uv pip install "cantus-agent[groq]"`，並設定 `GROQ_API_KEY`）：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("groq/llama-3.3-70b-versatile")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

NVIDIA NIM（`uv pip install "cantus-agent[openai]"` — NIM 走 OpenAI SDK，因此**不**另開 `cantus-agent[nvidia]` extras；設定 `NVIDIA_API_KEY`）：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("nvidia/meta/llama-3.3-70b-instruct")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
result = agent.run("What is 17 plus 25?")
final = result.stream[-1]  # FinalAnswerAction when the loop converged
print(getattr(final, "answer", final))
```

`cantus-agent[providers]` 可一次安裝四家主要 adapter（OpenAI / Anthropic / Google / Groq）。NVIDIA NIM 透過 `cantus-agent[openai]` 一併取得，因為 NIM endpoint 與 OpenAI 相容。cantus 在任何 layer **皆不**相依 LiteLLM；Google 的 extras 只裝 `google-genai`（新版統一 Gemini API SDK），**不裝** `google-generativeai`。

## Google Colab（暫停支援）

> **Colab 暫停支援。** 0.7.1 之後的 cantus 版本，目前不支援在 Colab 上使用。要用 Colab，請固定使用 `cantus-agent==0.7.1`；`task_template.ipynb` 安裝的、徽章開啟的都是這一版。它不會收到之後的修正，包括安全性修正。

> **已知限制（OQ-015）。** 就算固定用 0.7.1，也請不要期待下面的程式碼會印出答案。在 Colab 上，4-bit Gemma E2B 每一次有紀錄的執行，走這條預設 prompt 時都沒有輸出；下面用的 E4B 沒有驗證過。0.7.1 本身沒有在 Colab 上跑過，預期結果相同。詳見[常見錯誤第 8 節](https://github.com/schola-cantorum/cantus/blob/main/docs/site/zh-tw/cookbook/errors.md)。

| Notebook | 對象 | 一鍵啟動 |
| --- | --- | --- |
| `notebooks/task_template.ipynb` | 一般使用者 —— 建立你的第一個 agent | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.1/notebooks/task_template.ipynb) |
| `notebooks/admin_setup.ipynb` | 管理者 —— 把 Gemma 4 權重鏡像到 Drive（在下游使用者執行前先跑一次） | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/schola-cantorum/cantus/blob/v0.7.1/notebooks/admin_setup.ipynb) |

建議的執行順序與 tag pinning 慣例詳見 [`notebooks/README.md`](./notebooks/README.md)。

用本機 Gemma 走預設 prompt 路徑的寫法：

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
  <img src="assets/banner_protocols.jpeg" alt="Cantus 橫幅：框架的各個聲部如五線譜般交織在一起">
</p>

## 雙 protocol kind ＋ hook helper ＋ workflows building block

兩個 protocol kind：

- **Tool** —— agent 可以呼叫的函式（tool use）。以 `@tool` 裝飾（或繼承 `Tool` 類別），再用 `Agent(model, tools=[...])` 交給 agent。
- **Memory** —— 對話狀態與檢索記憶，由你自己的程式讀寫，agent loop 不會自動使用；內建 `ShortTermMemory`、`BM25Memory`、`EmbeddingMemory`、`MarkdownMemory`，以及把任一 backend 以四個 tool（`auto.tools`，用 `tools=` 交給 agent）開放給 LLM 操作的 `AutoMemory` 包裝。

Hook helper（掛在某個 tool 上，agent 呼叫那個 tool 時才執行；不屬於 protocol kind）：

- **Analyzer** —— tool 的 `pre_hook`：在 tool 執行之前，先整理或轉換引數。用 `@analyzer` 或繼承 `Analyzer`。
- **Validator** —— tool 的 `post_hook`：檢查 tool 的回傳值，並回傳一個 `Result`；沒通過時，模型看到的是你的 feedback，不是那個值。用 `@validator` 或繼承 `Validator`。

Workflows building block：

- **`cantus.workflows`** —— 串接 tools、analyzers、validators 的編排範本。v0.3.0 之後不再是 protocol kind，依場景挑選合適的 building block 即可。

## Documentation

文件以 **VitePress 站台**發布（原始檔在 [`docs/site/`](./docs/site/)，English + 繁體中文）——本機用 `npm run docs:build` 建置；`docs.yml` workflow 會在每次 push 與 pull request 建置兩種語系，發佈到 Cloudflare Pages 的設定不在本 repo 內（這裡沒有 deploy 步驟）。給 NotebookLM 的語料產生在 [`docs/api/`](./docs/api/)。

站台是 overview、quickstart、protocol 指南與 cookbook 的正本。另有兩份資源放在站台之外：

- [llms.txt](./llms.txt) —— 給外部 LLM 的單檔 priming 文件
- [開發者 LLM Wiki](./docs/llm_wiki/index.md) —— cantus 內部貢獻者知識庫（研究、coding style、架構、未來工作）

### 升版指南

相鄰版本之間有 breaking change 時，每一版都會附升版指南：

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

非 breaking 的所有變動（新增功能、內部變動、安全性 note）都記錄於 [`CHANGELOG.md`](./CHANGELOG.md)。

## License

ECL-2.0 —— Educational Community License, Version 2.0。詳見 [`LICENSE`](./LICENSE)。
