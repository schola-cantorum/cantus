# Cookbook：把 cantus 接上 Google Chat（透過 Cloud Pub/Sub，不需要公開 HTTPS）

::: warning 在 cantus 0.7.2，這個 bot 收得到訊息，但不能回覆
- **程式上可以做的：** cantus 會從 Cloud Pub/Sub 拉訊息，放進 channel 的 queue；同一個 process 裡你自己的程式可以用 `receive()` 讀出來。
- **不能用的：** `send()` 一定會出錯停下來，所以 bot 沒辦法在 space 裡回話（見[說明](#_8-手動-smoke-test-在-chat-space-裡講一句話)）。如果你的 bot 需要回話，目前請改用 [LINE](./line.md)、[Telegram](./telegram.md) 或 [Discord](./discord.md)。
- **你要做的：** 處理訊息是你自己寫的程式，cantus 不會自己回答。這種程式要怎麼和 `cantus serve` 一起啟動，目前還沒有定案，這一頁不對此做任何保證。目前可以參考 [LINE 頁](./line.md)的 `bot.py`，那是把兩者放在同一個 process 裡的寫法。
- **沒有驗證過的：** 這一頁在 Google Cloud 與 Google Chat 裡的步驟，沒有對真正的 Google 服務跑過。
:::

這份教學帶你從零開始設定一個 Google Chat app，做到 `cantus serve` 收得到 space 裡成員說的話。Google Chat 要的 GCP 設定比 LINE、Telegram、Discord 都多一些。因為 cantus 是用 pull 的方式去 Cloud Pub/Sub 拿資料，你的筆電不需要對外的 HTTPS 端點，也就不必跑 Cloudflare Tunnel。只要有一個帶 Pub/Sub Subscriber 權限的 service account 就夠了。

> 設計取捨：Google Chat 其實也有一條走 HTTPS webhook、用 RS256 JWT 簽章的模式，但 cantus 並不支援那條路。原因是 RS256 加上 JWKS 公鑰輪替，會把 `pyjwt` 和 `cryptography` 拉進 `cantus-agent[serve]`，而且這樣還是得有一個公開端點。相對地，Pub/Sub pull 用 IAM service account 來認證，剛好能漂亮地對上學生的情境（一台躲在 NAT 後面的筆電）。

## 0. 你會用到的東西

- 一個 [Google Cloud](https://console.cloud.google.com/) 帳號（Google Workspace 或一般 Gmail 帳號都可以）。
- 一個你能管理的 [Google Chat space](https://chat.google.com/)，拿來當測試目標。
- 已安裝 `cantus-agent[serve]` 0.7.1 以上版本（`pip install "cantus-agent[serve]>=0.7.1"`，uv 建立的環境則是 `uv pip install "cantus-agent[serve]>=0.7.1"`）。
- 一台筆電，什麼作業系統都行。`google-cloud-pubsub` 和它連帶會裝進來的依賴 `grpcio`，在 Linux x86_64、macOS arm64 與 x86_64、Windows AMD64 上都有預先編好的 wheel。
- **不需要** `cloudflared`、`ngrok` 或任何 tunnel。

## 1. 在 Google Cloud Console 建立 GCP project 並啟用 API

1. 打開 [Google Cloud Console](https://console.cloud.google.com/)，按 **Select a project** -> **New Project**。取個名字，例如 `cantus-chatbot`。
2. 進到這個 project 的 **APIs & Services** -> **Library**，啟用下面這些 API：
   - **Google Chat API**
   - **Cloud Pub/Sub API**
   - **Google Workspace Events API**
3. 把 **Project ID** 記下來（要的是字串形式的 ID，不是 Project Number），例如 `cantus-chatbot-2026`。

## 2. 建立 service account 並下載它的 JSON 金鑰

1. 進 **IAM & Admin** -> **Service Accounts** -> **Create Service Account**。取個名字，例如 `cantus-chatbot-sa`。
2. 給它這個角色：
   - **Pub/Sub Subscriber**（用來讀取 Pub/Sub topic）
3. 在 service account 的詳細頁，打開 **Keys** 分頁 -> **Add Key** -> **Create new key** -> **JSON** -> 下載。
4. 把下載下來的 JSON 檔放到本機一個安全的位置（**不要 commit 進 git**），例如 `~/.cantus/sa.json`，然後執行 `chmod 600 ~/.cantus/sa.json`。
5. 到 [Google Chat admin / API console](https://developers.google.com/workspace/chat/configure-app)，把這個 service account 的 email 設成 Chat app 的 service account。

## 3. 建立 Pub/Sub topic 與 subscription

```bash
gcloud config set project YOUR_PROJECT_ID
gcloud pubsub topics create cantus-chat-events
gcloud pubsub subscriptions create cantus-chat-sub --topic=cantus-chat-events
```

有兩個字串等一下會用到：
- **Topic**：`projects/YOUR_PROJECT_ID/topics/cantus-chat-events`
- **Subscription**：`projects/YOUR_PROJECT_ID/subscriptions/cantus-chat-sub`

接著放行 Chat-events 的發布者（一個 Google 內部的 service account），讓它能發布訊息到你的 topic：

```bash
gcloud pubsub topics add-iam-policy-binding cantus-chat-events \
  --member='serviceAccount:chat-api-push@system.gserviceaccount.com' \
  --role='roles/pubsub.publisher'
```

## 4. 透過 Google Workspace Events API 訂閱 Chat 事件

```bash
curl -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  https://workspaceevents.googleapis.com/v1/subscriptions \
  -d '{
    "target_resource": "//chat.googleapis.com/spaces/YOUR_SPACE_ID",
    "event_types": ["google.workspace.chat.message.v1.created"],
    "notification_endpoint": {
      "pubsub_topic": "projects/YOUR_PROJECT_ID/topics/cantus-chat-events"
    },
    "payload_options": {"include_resource": true}
  }'
```

`YOUR_SPACE_ID` 來自你想讓 bot 監聽的那個 Chat space 的網址（例如 `https://chat.google.com/room/AAAA...` 裡的 `AAAA...` 這一段）。

## 5. 寫 `mytools/app.py`

```python
# mytools/app.py
from cantus import Registry, tool
from cantus.serve import GoogleChatPubSubChannel

@tool
def echo(text: str) -> str:
    """Echo back whatever the user said."""
    return text

registry = Registry(tools=[echo])

# 這三個值都從 CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_* 這組環境變數讀進來。
# （建構子其實也能直接吃這些參數，但把 SA 路徑留在原始碼之外，
#  不同的部署環境才不會互相搞混。）
google_chat_channel = GoogleChatPubSubChannel()
```

## 6. 把 SA 路徑與訂閱資訊放進 shell

```bash
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_CREDENTIALS_PATH=$HOME/.cantus/sa.json
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_SUBSCRIPTION=projects/YOUR_PROJECT_ID/subscriptions/cantus-chat-sub
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_SPACE=spaces/YOUR_SPACE_ID
```

> **這些都不是 secret**：`CREDENTIALS_PATH` 只是一個檔案路徑，`SUBSCRIPTION` 和 `SPACE` 則是 Google 的公開識別字串。**真正的 secret，是那個 SA JSON 檔的內容。** 把那個檔案擋在 git 之外，並用 `chmod 600` 鎖住讀取權限。

## 7. 執行 `cantus serve`

請在放著 `mytools/` 的資料夾裡啟動伺服器。和[桌面版 quickstart](../quickstart-desktop.md#serve-via-cli) 一樣，`PYTHONPATH=.` 讓 `--registry-import` 找得到這個資料夾，因為 `cantus` 指令不會自己把目前的資料夾加進 import 路徑：

```bash
export PYTHONPATH=.
cantus serve \
  --registry-import mytools.app:registry \
  --channels mytools.app:google_chat_channel
```

連上 Pub/Sub 時，cantus 不會另外印出訊息。

## 8. 手動 smoke test：在 Chat space 裡講一句話

到你的 Google Chat space，打一句 `hello`。這時 cantus 應該會：

1. 從 Pub/Sub pull 出一個 `google.workspace.chat.message.v1.created` 事件。
2. 把這個事件放進 channel 的 queue，也就是 `cantus serve` 那個 process 的記憶體裡。只有在同一個 process 裡的程式能用 `receive()` 拿到它，另一個終端機裡的 worker 永遠看不到。

不會有回覆。`send()` 會停在 `RuntimeError: GoogleChatPubSubChannel.send requires an app-scoped http_client`，就算在 server 自己的 process 裡呼叫也一樣，因為 `serve()` 沒有把這個 channel 接到它的 HTTP client。這要改 cantus 才能解決。

事件進來時 cantus 不會印出訊息，`cantus tui` 也看不到這個 channel 的 queue 有多長。想確認訊息到底有沒有送到 Pub/Sub，請先停掉 `cantus serve`，再用下面的第一個指令。

如果遲遲沒有事件進來，照這個順序檢查：
- 執行 `gcloud pubsub subscriptions pull cantus-chat-sub --auto-ack --limit=10`，看看這條 subscription 裡到底有沒有訊息在排隊。如果是空的，多半是 Workspace Events API 的訂閱沒設成功。
- 確認那個 SA 在這條 subscription 上有 `roles/pubsub.subscriber`。
- 檢查憑證與 subscription 是否正確；連線失敗時，cantus 不會印出訊息。channel 的 `last_error` 只保留最近一次的失敗；連續失敗 10 次之後，channel 就停止重連，但伺服器其他部分還是照常運作——這個 channel 是安靜地放棄，不會把整個 lifespan 拖垮。`last_error` 可能含有 proxy 網址裡的密碼，分享之前請先看過。
- 看看 log 裡有沒有 `Google Chat: the proxy settings cannot be used, so the connection is made without a proxy; check grpc_proxy, https_proxy and http_proxy: the address begins with http://`。接收事件的連線只讀這三個小寫的名稱，並採用第一個有設定的；`no_proxy` 列出要直接連線的主機。網址要以 `http://` 開頭，密碼後面要有 `@` 和主機，port 要是數字；密碼裡的 `/`、`?`、`#` 要寫成 `%2F`、`%3F`、`%23`，port 後面不要接 `?` 或 `#`；`https://` 或 `socks5://` 的 proxy 在這裡不能用。如果網路規定一定要經過 proxy，不經過 proxy 的連線就會失敗。這一行從 0.7.3 起才有；0.7.2 以前（含）的版本可能印出 proxy 網址，連同密碼。

## 9. 關閉

按 `Ctrl+C` 停掉 `cantus serve`。接著 lifespan 會：
1. 呼叫 `channel.disconnect()`，取消 Pub/Sub pull。
2. 關掉 app 層級的 `httpx.AsyncClient`。

清理 Pub/Sub 資源（這步是選用的）：

```bash
gcloud pubsub subscriptions delete cantus-chat-sub
gcloud pubsub topics delete cantus-chat-events
```

## 安全注意事項

- **絕對不要把 SA JSON 檔 commit 進去。** 在 `.gitignore` 裡加上 `*sa.json`、`*service-account*.json` 這類 pattern。
- 上正式環境時，把靜態的 SA key 換成 [Workload Identity Federation](https://cloud.google.com/iam/docs/workload-identity-federation)，這樣可以避開長期金鑰外洩的風險。
- 當 `CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_CREDENTIALS_PATH` 沒設定時，cantus 會回退去找 `GOOGLE_APPLICATION_CREDENTIALS`（Google 標準的 ADC 變數）。所以如果兩個都沒設，這個 channel 會在建構的當下就直接 fail-fast，丟出一個固定的錯誤字串，而且不會把你輸入的任何值回傳出來。
- `cantus serve --auth-mode bearer` 或 `--auth-mode api-key` 會替 tool 的 HTTP 端點（`/tools`）加上認證。Channel 的 inbound 流量是走 Pub/Sub pull，所以那邊沒有 HTTP route 需要保護。
