# 模型供應商（Model providers）

Cantus 用一個 `provider/model` 字串，透過 `load_chat_model` 載入聊天模型。目前支援八個供應商前綴。前綴決定用哪個 adapter，第一個斜線後面的部分則原封不動當成 model id 傳給後端。

想把每一家都實際跑一次，請從 [Quickstart（模型 API）](./quickstart-providers.md) 開始。這一頁是對照用的參考。

## 八個供應商

| 前綴 | 後端 | 要裝的 extra | API key 環境變數 | 預設端點 | Tool use |
| --- | --- | --- | --- | --- | --- |
| `openai` | OpenAI Chat Completions | `openai` | `OPENAI_API_KEY` | SDK 的預設值 | 支援 |
| `anthropic` | Anthropic Claude | `anthropic` | `ANTHROPIC_API_KEY` | SDK 的預設值 | 支援 |
| `google` | Google Gemini（`google-genai`） | `google` | `GOOGLE_API_KEY` | SDK 的預設值 | 支援 |
| `groq` | Groq | `groq` | `GROQ_API_KEY` | SDK 的預設值 | 支援 |
| `nvidia` | NVIDIA NIM（OpenAI 相容） | `openai` | `NVIDIA_API_KEY` | `https://integrate.api.nvidia.com/v1` | 支援 |
| `ollama` | 本機 Ollama daemon（OpenAI 相容） | `openai` | 不需要 | `http://localhost:11434/v1` | 支援，但要看模型本身 |
| `mlx` | Apple Silicon 上 in-process 的 `mlx-lm` | `mlx` | 不需要 | 無（跑在你的程序裡） | 不支援 |
| `omlx` | 本機 omlx 或 mlx-omni-server（OpenAI 相容） | `openai` | 不需要 | 無：`base_url` 必填 | 支援 |

用 `pip install "cantus-agent[<extra>]"` 安裝 extra。`cantus-agent[providers]` 會一次裝好 `openai`、`anthropic`、`google`、`groq` 四個 extra。`ollama` 與 `omlx` 這兩個 extra 是 `openai` 的別名。沒有 `nvidia` 這個 extra：要用 NVIDIA NIM，請裝 `openai`。`nvidia`、`ollama`、`omlx` 這三個 adapter 都跑在 OpenAI SDK 上。

「Tool use」指的是 adapter 的 `supports_tool_use` 屬性，也就是 `chat()` 收不收 `tools=` 引數。`MLXChatModel` 收到非空的 `tools` 會丟出 `NotImplementedError`。這不影響 `Agent`：agent loop 是用純文字向模型要 JSON，所以每一家（包含 `mlx`）都能驅動 agent。

## 載入模型

```python
from cantus import load_chat_model

chat = load_chat_model("openai/gpt-4o-mini")
# 換掉字串就能換後端，其餘程式碼不必動：
# load_chat_model("anthropic/claude-sonnet-5-5")
# load_chat_model("ollama/gemma3:4b")
# load_chat_model("omlx/qwen2.5-coder-7b", base_url="http://localhost:8000/v1")
```

關鍵字引數會傳給 adapter 的建構子：

- `api_key=` 會蓋過環境變數。兩者都沒有時，雲端的 adapter 會丟出 `MissingAPIKeyError`，訊息裡寫明它找的是哪個變數。`ollama` 與 `omlx` 不需要 key。
- `base_url=` 讓 OpenAI 相容的 adapter（`openai`、`nvidia`、`ollama`、`omlx`）改連另一個端點，例如另一台主機上的 Ollama daemon。

spec 沒有斜線、或前綴不認得時，會丟出 `ValueError`。SDK 沒裝時會怎樣，要看是哪個 provider。`ollama`、`omlx` 與 `mlx`：`load_chat_model` 會丟出 `ImportError`，訊息裡寫明要裝哪個 extra。`openai`、`anthropic`、`google`、`groq` 與 `nvidia`：設好 API key 時，`load_chat_model` 會照常回傳 model，等你第一次呼叫這個 model 時才失敗，丟出的是 Python 自己的匯入錯誤，不會寫要裝哪個 extra。請裝 `cantus-agent[openai]`（`nvidia` 也是）、`cantus-agent[anthropic]`、`cantus-agent[google]` 或 `cantus-agent[groq]`，不要照錯誤訊息猜套件名稱。

## 把模型交給 Agent

`Agent` 收的是 model handle，也就是有 `generate(prompt) -> str` 的物件。`ChatModel` 講的是 `chat(messages)`，所以要先用 `ChatModelAsHandle` 包起來：

```python
from cantus import Agent, ChatModelAsHandle, load_chat_model

chat = load_chat_model("anthropic/claude-sonnet-5-5")
agent = Agent(model=ChatModelAsHandle(chat, system="You are terse."))
```

選填的 `system=` 字串會在每次呼叫時當成 system message 送出。

## 直接呼叫模型

你也可以不透過 agent，直接跟 `ChatModel` 對話。`chat()` 收一串 `Message` 物件，回傳一個 `ChatResponse`：

```python
from cantus import Message, load_chat_model

chat = load_chat_model("groq/llama-3.3-70b-versatile")
response = chat.chat([
    Message(role="system", content="Answer in one sentence."),
    Message(role="user", content="What is an agent harness?"),
])
print(response.message.content)
```

`chat()` 與 `stream()` 的其他關鍵字引數會跟著請求送給供應商，例如 Claude 和 Gemini 的 `stop_sequences=["END"]`。模型接受哪些引數由供應商決定：較新的 Claude 模型幾乎不接受 `temperature`，請不要傳。給 Gemini 的這些引數會放進 `config`；你自己傳的 `config=` 會和它們合併。這次呼叫寫到的欄位，會整個取代 `config` 裡的同一個欄位。

model id 由供應商決定，而且會隨時間變動；這一頁出現的都只是範例。

## 回答被截斷時

回答到達輸出上限時，供應商會讓模型停下來。這時 `ChatResponse.stop_reason` 是 `max_tokens`，`ChatModelAsHandle` 會警告你，回答可能不完整或是空的。同一個警告，Python 在一個程式或 notebook 裡通常只顯示一次。只有 `ChatModelAsHandle` 會警告：自己呼叫 `chat()` 時請看 `stop_reason`；`stream()` 只給你文字；`mlx` 不會回報這個原因，所以用 `mlx` 時永遠不會警告。`Agent` 讀的是 JSON，所以被截斷的回答通常算是這一步失敗。把任務縮小，或要求回答短一點，會有幫助。

Claude 的每個請求都要有上限。你沒有給的時候，cantus 會把上限設為 16,000 個 token；模型回答前的思考也算在內。計費看的是模型實際寫出的 token，不是上限。最壞的情況是 `Agent` 的八個步驟都到達上限，共輸出 128,000 個 token；以每百萬 token 10 美元計算，大約是 1.28 美元，輸入另計。如果陌生人也能傳訊息給你的 bot，請在供應商的帳號設定花費上限。

直接呼叫模型時，你可以自己設定上限：Claude 在 `chat.chat(...)` 裡加上 `max_tokens=8000`，Gemini 加上 `max_output_tokens=8000`。記得替模型的思考留空間。`Agent` 沒有這個設定。
