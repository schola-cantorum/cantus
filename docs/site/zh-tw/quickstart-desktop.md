# Cantus 桌面版快速上手（Windows / macOS / Linux）

從一個空資料夾到你第一個 `Agent.run(...)` 回覆，只要五分鐘，過程中會用上一個以 API key 驗證的 chat model。如果你是第一次接觸 cantus，又是在桌機或筆電上跑（也就是 Google Colab 以外的任何地方），這份就是建議的入門起點。

Colab 目前暫停支援，說明見 [Colab 版 Quickstart](./quickstart.md)。

## 需求

- 建議 Python 3.13，3.10 以上都可以用，但有些相依套件的安全修正不再支援 3.10。不必自己先裝 3.13：電腦上沒有時，下一項的 `uv` 會自動下載。已經用 3.10 到 3.12 跑起來的專案目前不必重做
- 裝好 [`uv`](https://docs.astral.sh/uv/)：macOS 上用 `brew install uv`，多數系統用 `pipx install uv`，或是走[官方安裝程式](https://docs.astral.sh/uv/getting-started/installation/)
- 一把來自模型供應商的 API key。這份教學用 OpenAI；其他每一家（雲端與本機）的同一套步驟，請看 [Quickstart（模型 API）](./quickstart-providers.md)。

## 五分鐘走一遍

### 1. 安裝 cantus

先為你的專案建立一個空資料夾，在裡面開終端機，並建立虛擬環境；少了它，`uv pip install` 會停下來，顯示 `No virtual environment found`：

```bash
uv venv --python 3.13
```

接著啟用它，這個終端機裡的 `python` 和 `cantus` 才會是環境裡的那一份。這份教學裡每開一個新的終端機，都要再啟用一次（Windows 的兩行沒有實測；PowerShell 不肯執行這個 script 時，請改用 cmd）：

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate

# Windows cmd
.venv\Scripts\activate.bat
```

然後安裝套件。`openai` 這個 extra 會裝上 OpenAI SDK，第 5 步需要它：

```bash
uv pip install "cantus-agent[openai]"
```

`cantus-agent` 為 Linux、macOS、Windows 都發了 wheel。不加 extra 時只會拉進一個 runtime 相依套件（`pydantic`），不會拉 `bitsandbytes`——那個套件被 `sys_platform == 'linux'` 這個條件擋住，因為它的 4-bit 量化 kernel 是針對 CUDA 寫的，在 Linux + CUDA 以外的環境根本跑不動。

### 2. 提供 API key

```bash
# macOS / Linux
export OPENAI_API_KEY="sk-..."

# Windows PowerShell
$env:OPENAI_API_KEY = "sk-..."

# Windows cmd
set OPENAI_API_KEY=sk-...
```

### 3. 定義一個 tool

```python
from cantus import tool, Agent, ChatModelAsHandle, load_chat_model

@tool
def add(a: int, b: int) -> int:
    """把兩個整數相加。"""
    return a + b

print(add(17, 25))  # tool 仍然可以自己直接呼叫
```

### 4. 載入 chat model

```python
model = ChatModelAsHandle(load_chat_model("openai/gpt-4o-mini"))  # under docs tests: cantus_docs_model()
agent = Agent(model=model, tools=[add])
```

`load_chat_model("openai/gpt-4o-mini")` 會從環境變數讀取 `OPENAI_API_KEY`，再走 OpenAI Chat Completions API。同一個 factory 也吃 `"anthropic/claude-..."`、`"google/gemini-..."`、`"groq/..."`，前提是你裝好對應的 extras（`uv pip install "cantus-agent[anthropic,google,groq]"`）。`Agent` 只認 Tier 1 的 `.generate(prompt) -> str` 介面，所以 `ChatModel` 一定要先用 `ChatModelAsHandle` 包起來再交給它。

### 5. 跑這個 agent

```python
state = agent.run("What is 17 plus 25?")
final = state.stream[-1]
print(getattr(final, "answer", final))
```

你應該看到直接呼叫印出的 `42`，接著是 agent 自己的回答（換成夠強的模型，它會在呼叫 `add` 之後同樣回 `42`）：

```text
42
```

## 用 CLI 啟動服務 {#serve-via-cli}

只要你的 `Registry` 在某個 module 裡以頂層名稱（top-level binding）曝露出來，就能直接從 shell 啟動 FastAPI 伺服器——不必自己寫 `import uvicorn`。先裝 `serve` 這個 extra：

```bash
uv pip install "cantus-agent[serve]"
```

在專案資料夾裡建立 `mytools` 資料夾，並在裡面新增 `app.py`，內容如下。`registry` 裡放的就是這個伺服器提供的 tool：

```python
# mytools/app.py
from cantus import Registry, tool


@tool
def add(a: int, b: int) -> int:
    """把兩個整數相加。"""
    return a + b


registry = Registry(tools=[add])
```

第一次啟動就把 bearer auth 打開。用下面這行三個作業系統都能跑的指令產生一組隨機 token，這個值別讓別人知道：

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

在要跑伺服器的那個 shell 裡設定 token，並把目前的資料夾加進 import 路徑。`--registry-import mytools.app:registry` 會從目前的資料夾匯入 `mytools`，而 `cantus` 指令不會自己把這個資料夾加進去。請把 `<token>` 連同角括號一起換成上面那行指令印出來的值；如果伺服器用字面上的 `<token>` 啟動，任何讀過這一頁的人都知道這組 token：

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

接著在 loopback 上啟動伺服器：

```bash
cantus serve --host 127.0.0.1 --port 8765 --auth-mode bearer --registry-import mytools.app:registry
```

如果沒設 `CANTUS_SERVE_BEARER_TOKEN`，`--auth-mode bearer` 不會啟動伺服器，而是直接結束，結束代碼是 1。呼叫端要用 `Authorization: Bearer <token>` 帶上 token。

**安全提醒：** 綁 `127.0.0.1` 擋得住其他電腦。你自己瀏覽器裡開著的網頁仍然能對 loopback 上的伺服器送出請求；其他網站或別的 port 上的網頁送來的 tool 呼叫，伺服器會拒絕（`403 Origin not allowed`）；不是 `application/json` 的 tool 呼叫一律拒絕（`415`），bearer auth 則是這些檢查後面的另一道防線，也擋在這台機器上其他程式的前面。這份教學從頭到尾都不需要 `--host 0.0.0.0`，因為下面的 tunnel 連的就是 `127.0.0.1`。`/docs`、`/openapi.json` 和 `/redoc` 會列出每個 tool 的名稱、說明與參數，開了 bearer auth 之後，讀它們也要帶 token，所以用瀏覽器打不開。用 `curl` 讀 schema 和關掉這些路由的方法，見 [`cantus.serve` 核心](./protocols/serve.md#documentation-routes)。

這個 CLI 接受幾種覆寫參數：`--host`、`--port`、`--auth-mode {none,bearer,api-key}`、`--dashboard` / `--no-dashboard`，以及一個或多個 `--channels DOTTED_PATH`。`--allow-unauthenticated-remote` 會讓沒開 auth 的伺服器可以綁任何 host，並接受其他電腦不帶憑證的呼叫；這會開放哪些東西，見 [opt-out](./protocols/serve.md#local-and-remote-requests)。沒設定的旗標會往下退到 `CANTUS_SERVE_*` 環境變數，最後再退到 `Settings` 預設值；按 `Ctrl-C` 就能讓 uvicorn 優雅關機。

## 透過 Cloudflare Tunnel 對外曝露

照上面的方式讓 `cantus serve` 跑在 `127.0.0.1` 上之後，一行 `cloudflared` 指令就能給你一個公開的 HTTPS URL，完全不用開任何對內的防火牆 port。上面啟動的這個 server 沒有 webhook 的路由；要做 bot，請看 [LINE](./channels/line.md) 或 [Telegram](./channels/telegram.md) 頁，它們會自己啟動 server。先從 [Cloudflare 官方下載頁](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)裝好 `cloudflared`，然後另開一個 shell：

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

`cloudflared` 會印出一個隨機指派的 `https://<slug>.trycloudflare.com` URL。按 `Ctrl-C` 就能把 tunnel 收掉——那個 URL 會立刻失效、解析不到。

**安全提醒：** quick tunnel 本身沒有任何驗證，任何人只要拿到 URL，就能連到你的 FastAPI app，所以伺服器要照上面那樣維持 `--auth-mode bearer`，而且每次 session 之間都把 token 換掉。有些已知問題 auth 擋不住：知道 URL 的人不用 token，可能也能讓伺服器停住，或佔用大量記憶體（經過 tunnel 的情況沒有實測），所以 tunnel 用完就關掉（見[說明](./protocols/serve.md#fail-fast-on-a-missing-token)）。bearer auth 也管 `/docs`、`/openapi.json` 和 `/redoc`：沒帶 token 的請求會拿到 `401`，從本機或經過 tunnel 都一樣。`/channels/*` 的 webhook 路由不受 bearer auth 管，各自改用平台自己的簽章或 secret 檢查。唯讀的 `/introspection` 端點預設就開著。經過 tunnel 時，`--auth-mode bearer` 會跟 `/tools` 路由一起把它們保護起來；若是 `auth_mode=none`、又沒設 opt-out，伺服器對所有經過 tunnel 的請求都回 `403`，只有 channel 自己在 `/channels/` 底下的路由例外（見[本機與遠端請求](./protocols/serve.md#local-and-remote-requests)）。quick-tunnel 模式不會把任何 token 寫到硬碟上；之後如果你升級成 named tunnel，產生出來的 `cert.pem` 千萬不要 commit 進版控（它是你整個 tunnel namespace 的長期憑證）。

## 用 `cantus tui` 觀測

`cantus tui` 是一個唯讀的終端機儀表板，掛在某台執行中伺服器的 `/introspection` 與 `/health` 端點之上。裝好 `tui` 這個 extra，再把它指向同一台伺服器（本機或走 tunnel 的都行）。伺服器和 tunnel 已經各佔一個 shell，所以請在同一個資料夾再開第三個 shell，啟用同一個 Python 環境，並設定同一組 token；少了它，`/introspection` 和 `/health` 都會回 `401`：

```bash
# macOS / Linux
export CANTUS_SERVE_BEARER_TOKEN="<token>"

# Windows PowerShell
$env:CANTUS_SERVE_BEARER_TOKEN = "<token>"

# Windows cmd
set CANTUS_SERVE_BEARER_TOKEN=<token>
```

如果你的電腦有用 proxy，而且用的是 0.7.2 以前（含）的版本，請先照 [Terminal UI 頁](./tui.md#三種認證模式)的「送到 proxy」設定 `NO_PROXY`，因為在這些版本，proxy 可能收到 token，連自己電腦上的 server 也一樣。從 0.7.3 起不需要。接著裝好 extra，啟動儀表板：

```bash
uv pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

它會開出五個分頁——**Dashboard**、**Tools**、**Permissions**、**Dataflow**、**Inspector**——用按鍵 `1`–`5` 切換；在 Sessions 清單的某一列上按 `Enter`，就能跳到那次執行的 step trace（在 Inspector 裡看）。`--auth-mode` 要跟伺服器對上：用 `--auth-mode bearer` 時，它會從環境變數讀 `CANTUS_SERVE_BEARER_TOKEN`；用 `--auth-mode api-key` 時則讀 `CANTUS_SERVE_API_KEY`——兩者都當成機密看待，絕對別記進 log，也別分享出去。對方是 `cantus serve` 時，workflow 的 step trace 只會顯示去敏化後的摘要（tool 名稱、參數的 key 名稱，以及結果的型別名稱，不會是它們的值）。別的 server 可能把你的 token 送回來。從 0.7.3 起，TUI 會在那裡顯示 `***`，但[有些例外](./tui.md#when-a-server-sends-your-token-back)；0.7.2 以前（含）的版本會直接顯示 token。所以請只連到自己信任的 server。在 0.7.1，token 也可能出現在當掉之後的錯誤畫面。token 還可能怎麼外洩，見 [Terminal UI](./tui.md#三種認證模式)。用完時，請先在這裡按 `q` 離開，再停止 tunnel 與伺服器；否則之後佔用那個 port 的程式會收到 token。完整的 pane 說明請見 [Terminal UI](./tui.md)。

## 透過 Ollama 跑本機 LLM

`load_chat_model("ollama/...")` 會接上本機的 [Ollama](https://ollama.com/download) daemon，在 macOS、Linux、Windows 上都能跑，不需要 CUDA 也不需要 `bitsandbytes`。那條 Linux 限定的 4-bit Gemma 路徑（`LocalEnvironment.prepare_model`）在支援的環境下還是可以用，但 Ollama 才是我們建議的跨平台本機 LLM 選項。

從 [https://ollama.com/download](https://ollama.com/download) 裝好 daemon 之後，先 pull 一個模型：

```bash
ollama pull gemma3:4b
```

接著在 Python 裡用它，就跟其他任何供應商一模一樣：

<!-- vv:skip: needs a running Ollama daemon -->
```python
from cantus import Agent, Message, load_chat_model

chat = load_chat_model("ollama/gemma3:4b")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

能不能用 tool-use 要看模型本身：`OllamaChatModel.supports_tool_use` 是 `True`（從 `OpenAIChatModel` 繼承而來），但某個特定的 Ollama 模型究竟支不支援 OpenAI 風格的 function calling，得看那個模型怎麼訓練的。正式依賴它之前，先用一個小小的 `chat.chat(..., tools=[...])` 呼叫確認一下，list 裡放一份 JSON 格式的 tool 規格。用 `@tool` 做出來、交給 agent 的 tool 不會用到供應商的 function calling。agent 需要模型照 cantus 讀得懂的 JSON 格式回答，小模型不一定做得到。想試試你的模型，請先定義[會重複使用的 agent](./quickstart-providers.md#會重複使用的-agent)，再照那一頁的「**Ollama**」一節做。

## 透過 MLX 跑本機 LLM（Apple Silicon）

`load_chat_model("mlx/...")` 會透過 Apple 的 [`mlx-lm`](https://github.com/ml-explore/mlx-lm)——M 系列晶片的原生推論框架——**在 process 內（in-process）** 直接跑模型：不需要另外的 daemon 或伺服器，載入更快，在 Mac 上的記憶體用量也比 Ollama 採用的 llama.cpp 後端更省。和 Ollama 那條路徑不同，`MLXChatModel` 並非 OpenAI 相容；它用 `mlx_lm.load` 載入權重，再用 `mlx_lm.generate` / `mlx_lm.stream_generate` 生成。

> **只限 Apple Silicon：** 這個供應商只支援 Apple Silicon（macOS arm64）。在其他平台上，`mlx` 這個 extras 群組會解析成空的，import 這個 adapter 時就會丟出 `ImportError`，明白告訴你 MLX 需要 Apple Silicon。安裝方式：

```bash
uv pip install "cantus-agent[mlx]"
```

接著把 `load_chat_model` 指向任何一個 Hugging Face / MLX 的 model id（這得你自己提供；cantus 不會幫你下載權重）：

<!-- vv:skip: needs Apple Silicon and the mlx extra -->
```python
from cantus import Message, load_chat_model

chat = load_chat_model("mlx/mlx-community/Mistral-7B-Instruct-v0.3-4bit")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

> **這個版本不支援原生的 function calling：** `MLXChatModel.supports_tool_use` 是 `False`。mlx-lm 沒有原生的結構化 tool-call 輸出，所以你一旦把非空的 `tools` 參數傳給 `chat()` / `stream()`，它會直接丟出 `NotImplementedError`，而不是悄悄忽略掉。需要 function calling 時，請改走 Ollama 路徑，或乾脆用雲端供應商。這裡說的只是 `chat()` 和 `stream()` 的 `tools=`，它收的是 JSON 格式的 tool 規格。用 `@tool` 做出來、交給 agent 的 tool 不會用到 function calling，所以 agent 可以用 MLX 模型。agent 需要模型照 cantus 讀得懂的 JSON 格式回答，小模型不一定做得到。想試試你的模型，請先定義[會重複使用的 agent](./quickstart-providers.md#會重複使用的-agent)，再照那一頁的「**MLX（Apple Silicon）**」一節做。

## 透過 omlx 跑本機 LLM（MLX 伺服器）

`load_chat_model("omlx/...")` 會跟一台**本機、OpenAI 相容的 MLX 伺服器**對話，這台伺服器在 Apple Silicon 上以獨立 process 執行——可以是 [`omlx`](https://omlx.ai)（預設 `http://localhost:8000/v1`），也可以是 [`mlx-omni-server`](https://github.com/madroidmaq/mlx-omni-server)（預設 `http://localhost:10240/v1`）。和上面那條 in-process 的 MLX 路徑不同，`OmlxChatModel` 只是 `OpenAIChatModel` 的一層薄薄子類別，所以它直接跑在 openai SDK 上，**不需要任何新的相依套件**——裝（或沿用）openai 的 extras 就好：

```bash
uv pip install "cantus-agent[openai]"
```

啟動你選的那台伺服器，再把 `load_chat_model` 指向它的 `/v1` 端點。**`base_url` 是必填的**——omlx 和 mlx-omni-server 監聽的 port 不一樣，沒有哪個單一預設值說得通，所以你得明講是哪一台：

<!-- vv:skip: needs a local MLX server listening on the base_url -->
```python
from cantus import Message, load_chat_model

# omlx defaults to :8000/v1; pass http://localhost:10240/v1 for mlx-omni-server
chat = load_chat_model("omlx/qwen2.5-coder-7b", base_url="http://localhost:8000/v1")
response = chat.chat([Message(role="user", content="hi")])
print(response.message.content)
```

> **這裡 function calling 是能用的：** 和 in-process 的 MLX 路徑不同，`OmlxChatModel.supports_tool_use` 是 `True`。這些伺服器有實作 OpenAI 風格的 function calling，所以你可以把 `tools=` 參數（JSON 格式的 tool 規格，不是 `@tool` 做出來的 tool）傳給 `chat()` / `stream()`。用 `@tool` 做出來、交給 agent 的 tool 不需要 function calling。agent 需要模型照 cantus 讀得懂的 JSON 格式回答，小模型不一定做得到。想試試你的模型，請先定義[會重複使用的 agent](./quickstart-providers.md#會重複使用的-agent)，再照那一頁的「**omlx 或 mlx-omni-server**」一節做。萬一伺服器沒在跑，`chat()` / `stream()` 會丟出一個點名 `base_url` 的 `ConnectionError`，不會甩你一大串原始的 httpx stack trace。

## 接下來往哪走

- [Quickstart（模型 API）](./quickstart-providers.md) — 同一個 agent，換上八種 provider 各跑一次。
- [Quickstart（建置 Agent）](./quickstart-agent.md) — 一塊一塊加上身分、防護與記憶。
- [Cookbook：patterns](./cookbook/patterns.md) — 可直接跑的食譜，示範怎麼組合 tool、hook、workflow 與 memory。
- `cantus-agent[serve]` — 把你的 tool 用 HTTP 提供出去；`serve()` 不會執行 agent（`from cantus.serve import serve`）。
- repository 裡的 `docs/llm_wiki/research/cloudflare_tunnel_vs_ngrok.md` — 為什麼這份教學選了 `cloudflared` 而不是 `ngrok`（免費隨機子網域、不會留下 auth token、`Ctrl-C` 收得乾淨俐落）。
