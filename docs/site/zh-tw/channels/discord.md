# Cookbook：用 cantus 接 Discord（echo bot + slash command）

這份 walkthrough 帶你從零把一個 Discord application 接到 `cantus serve`，跑通 echo bot（成員在 server 講話 → bot 回訊息）跟一個 `/ping` slash command。Discord 比 LINE / Telegram 多一層複雜度：cantus 同時需要 **Gateway WebSocket**（持續連線收事件）和 **Interactions HTTP**（Ed25519 簽章驗證 slash command / 按鈕回呼）。所有指令都假設你已經跑過 [`docs/quickstart-desktop.md`](../quickstart-desktop.md) 的「Serve via CLI」與「Expose via Cloudflare Tunnel」兩段。

## 0. 你會用到的東西

- 一個 [Discord Developer Portal](https://discord.com/developers/applications) 帳號（你的一般 Discord 帳號就可以登入）。
- 你自己擁有管理員權限的 Discord 伺服器（測試用，新開一個也行）。
- 已安裝 `cantus-agent[serve]` 0.7.2 以上版本（`uv pip install "cantus-agent[serve]>=0.7.2"`）與 `cloudflared`。
- 一台筆電，OS 不重要 — `pynacl` 與 `websockets` 在 Linux x86_64 / macOS arm64+x86_64 / Windows AMD64 都有 prebuilt wheel。

## 1. 在 Discord Developer Portal 開一個 application

1. 進 [Discord Developer Portal](https://discord.com/developers/applications)，**New Application** → 取個名字（例如 `cantus-echo-bot`）。
2. 進到 application 詳細頁，記下三個值：
   - **Application ID**（**General Information** tab）── 這是 `CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID`。它是**公開值**，會出現在 OAuth invite URL 裡，不算 secret。
   - **Public Key**（同一頁稍下） ── 64 字元的 hex 字串。這是 `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY`；cantus 會用它驗證 Discord 送進 `/channels/discord/interactions` 的 Ed25519 簽章。
3. 切到 **Bot** tab：
   - 點 **Reset Token** 拿到 bot token（只會顯示一次，重整就消失） ── 這是 `CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN`。**真正的 secret，外洩等於別人可以用你的 bot 身分。**
   - 在 **Privileged Gateway Intents** 區開啟 **MESSAGE CONTENT INTENT**。cantus 預設會要求這個 intent；沒開的話，Discord 會拒絕連線（`4014`），bot 不會上線。`GUILDS` 與 `GUILD_MESSAGES` 是非 privileged，預設就開。
4. 切到 **OAuth2** → **URL Generator**：
   - **Scopes** 勾 `bot` 與 `applications.commands`。
   - **Bot Permissions** 勾 `Send Messages`、`Read Message History`、`Use Slash Commands`。
   - 複製下面生成的 URL，貼到瀏覽器執行，把 bot 加進你的測試伺服器。

## 2. 寫 `mytools/app.py`

```python
# mytools/app.py
from cantus import Registry, tool
from cantus.serve import DiscordRealtimeChannel

@tool
def echo(text: str) -> str:
    """Echo back whatever the user said."""
    return text

registry = Registry(tools=[echo])

# 三個 secret 都從 CANTUS_SERVE_CHANNEL_DISCORD_* env vars 拿
# （建構子也可以直接吃參數，但別把 secret 寫進原始碼）。
discord_channel = DiscordRealtimeChannel()
```

## 3. 把 secrets 放進 shell（**不要**寫進 source）

```bash
export CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN="<bot token from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY="<public key hex string from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID="<application id from step 1>"
```

cantus **不會**自動讀 `.env`。要嘛用 `direnv`、要嘛 `source` 自己的腳本。

## 4. 啟動 cantus serve

先把 bearer auth 打開，下一步的 tunnel 才不會把你的 tool 公開出去。如果要跑伺服器的 shell 已經照[桌面版 quickstart](../quickstart-desktop.md#serve-via-cli) 設好 `CANTUS_SERVE_BEARER_TOKEN`（設好了的話，`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` 會印出 `set`），下面那行產生 token 的指令就可以跳過；否則就在那個 shell 裡執行它。這行指令也會把 token 印出來，因為在其他 shell 跑 `cantus tui` 時要用同一組值。請把它當成密碼看待，別讓它出現在投影或分享的螢幕上。PowerShell 與 cmd 的寫法見 quickstart：

```bash
export CANTUS_SERVE_BEARER_TOKEN="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
echo "$CANTUS_SERVE_BEARER_TOKEN"
```

請在放著 `mytools/` 的資料夾裡啟動伺服器。和 quickstart 一樣，`PYTHONPATH=.` 讓 `--registry-import` 找得到這個資料夾，因為 `cantus` 指令不會自己把目前的資料夾加進 import 路徑：

```bash
export PYTHONPATH=.
cantus serve \
  --host 127.0.0.1 \
  --port 8765 \
  --auth-mode bearer \
  --registry-import mytools.app:registry \
  --channels mytools.app:discord_channel
```

啟動後，bot 在 Discord client 上會從 offline 變成 online。連線成功時 cantus 不會印任何訊息；bot token 或 intent 設定錯誤時，會印出關閉代碼（見[常見坑](#_9-常見坑)）。FastAPI lifespan 把 `discord_channel.connect()` 包成 `asyncio.create_task` 在背景跑；`Ctrl-C` 觸發 lifespan shutdown，cantus 呼叫 `discord_channel.disconnect()` 乾淨斷線（close code 1000），bot 切回 offline。

bearer auth 管不到 `POST /channels/discord/interactions`：這個路由掛載時沒有套用 auth dependency，而是自己檢查 Discord 的 Ed25519 簽章。`/tools`、`/introspection` 和 dashboard 路由則會受到保護。

## 5. 用 Cloudflare Tunnel 暴露 interactions 公網 URL

Slash command / 按鈕的事件是 Discord 用 HTTP push 給 cantus，所以也需要公網 URL：

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

你的 interactions 公網入口是 `https://<slug>.trycloudflare.com/channels/discord/interactions`。

**安全提醒：** tunnel 公開的是整個 port，不只是 webhook 路由。伺服器要維持 `--auth-mode bearer`：保護 tool 的是 bearer auth。有些已知問題 auth 擋不住：知道 URL 的人不用 token，可能也能讓伺服器停住，或佔用大量記憶體（經過 tunnel 的情況沒有實測），所以 tunnel 用完就關掉（見[說明](../protocols/serve.md#fail-fast-on-a-missing-token)）。`auth_mode=none`、又沒設 opt-out 時，伺服器確實會對經過 Cloudflare Tunnel 的請求回 `403`（見[本機與遠端請求](../protocols/serve.md#local-and-remote-requests)），但那只是多一層保險，不是可以不開 auth 的理由。channel 自己在 `/channels/` 底下的路由不論哪種情況都打得到，靠的是平台自己的簽章。`/docs`、`/openapi.json` 和 `/redoc` 會列出每一個 tool，開了 bearer auth 之後，讀它們也要帶 token：沒帶的請求會拿到 `401`，從本機或經過 tunnel 都一樣；用 `curl` 讀它們和關掉它們的方法，見 [`cantus.serve` 核心](../protocols/serve.md#documentation-routes)。

## 6. 回 Discord Developer Portal 設 Interactions Endpoint URL

在 application **General Information** tab：

1. **Interactions Endpoint URL** 貼上 `https://<slug>.trycloudflare.com/channels/discord/interactions`。
2. 點 **Save Changes**。Discord 會立刻送一個 type=1 的 Ping interaction 來驗 URL：
   - cantus 看到正確的 `X-Signature-Ed25519` + `X-Signature-Timestamp` 就回 `{"type":1}`（PONG），URL 通過。
   - 簽章對不上就回 401 `{"detail":"Authentication required"}`，Discord Console 顯示「validation failed」。這裡幾乎每一次驗證失敗，都是貼進去的 public key 跟 application 的對不上，而**不是** cantus 的 bug ── 在懷疑其他原因之前，先回 **General Information** 重新複製一次 Public Key。

## 7. 手動註冊一個 slash command（cantus 不代註冊）

cantus 故意**不**幫你自動呼叫 `PUT /applications/{id}/commands`（同 LINE / Telegram cookbook「不代註冊 webhook URL」的紀律：secret 永遠在你手上）。用 `curl` 自己註冊一個 `/ping`：

```bash
APP_ID="$CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID"
BOT="$CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN"

curl -X POST "https://discord.com/api/v10/applications/$APP_ID/commands" \
  -H "Authorization: Bot $BOT" \
  -H "Content-Type: application/json" \
  -d '{"name":"ping","description":"Reply with pong","type":1}'
```

在共用的電腦上，指令執行期間別人看得到 bot token。請改把整個 `Authorization` header（寫 token 本身，不是 `$BOT`）放進只有你能讀的檔案，用 `-H @file` 傳入。

幾秒後在 Discord 你的測試伺服器輸入 `/`，會看到 `/ping`。

## 8. 跑 echo + ping loop

cantus 收進來的 Discord event 會 push 到 `discord_channel` 的內部 queue。寫一個 worker loop：

```python
# scripts/worker.py
import asyncio
from mytools.app import discord_channel, registry

async def main():
    while True:
        try:
            event = discord_channel.receive()
        except IndexError:
            await asyncio.sleep(0.1)
            continue

        # 兩條入口：(a) Gateway 推進來的 MESSAGE_CREATE；(b) interactions HTTP 推進來的 slash command。
        # 用 dict shape 區分。
        if "interaction" in event:
            # Slash command callback。回 type=4 (CHANNEL_MESSAGE_WITH_SOURCE)
            cmd = event["interaction"].get("data", {}).get("name")
            if cmd == "ping":
                await discord_channel.send({
                    "interaction": event["interaction"],
                    "data": {"type": 4, "data": {"content": "pong"}},
                })
        elif event.get("t") == "MESSAGE_CREATE":
            # Gateway MESSAGE_CREATE。echo 回去（避開自己的訊息免得無限迴圈）。
            msg = event["d"]
            if msg.get("author", {}).get("bot"):
                continue
            await discord_channel.send({
                "channel_id": msg["channel_id"],
                "data": {"content": f"echo: {msg['content']}"},
            })

if __name__ == "__main__":
    asyncio.run(main())
```

第三個 shell 跑：

```bash
python scripts/worker.py
```

在 Discord 伺服器隨便講話 → 看到 `echo: <你打的字>` 回來。打 `/ping` → 看到 `pong`。

## 9. 常見坑

- **MESSAGE_CREATE event 的 `content` 是空字串**：只有附件的訊息本來就沒有文字。如果一般文字訊息也是空的，通常是你自己傳了 `intents`，但裡面沒有 `MESSAGE_CONTENT`。不要傳 `intents` 就會用預設值；另外要在 Developer Portal 的 **Bot** tab 開啟 MESSAGE CONTENT INTENT。
- **Discord Console 顯示「validation failed」**：先檢查 public key ── `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY` 通常是少了一個字元，或根本是貼到了 client secret。如果 key 沒問題，那大概是 Cloudflare Tunnel 還沒起來。
- **`ChannelSendError: discord send failed: HTTP 403 Missing Permissions`**：bot 在那個頻道沒有 `Send Messages` 權限，回去 OAuth 重新邀請或在頻道設定加權限。
- **`ChannelSendError: discord send failed: HTTP 401 Unauthorized`**：bot token 失效（你 reset 了卻沒更新 env var）。
- **bot 一直 offline，log 出現 `Discord bot stopped`**：cantus 已停止連線，其他功能照常運作。`4004` 代表 bot token 錯誤：Discord 只會顯示 token 一次，所以請到 **Bot** tab 按 **Reset Token**，改用新的 token；其他用到舊 token 的程式也要一起換。`4014` 代表 bot 要求的 intent 沒有在 **Bot** tab 開啟；用預設值時，就是 MESSAGE CONTENT INTENT 沒開。改正原因之後，重新啟動 cantus。如果這一行說 Discord 連續 10 次拒絕登入，請先確認沒有別的程式在用這個 bot token，等大約十分鐘，再重新啟動一次。不要反覆重新啟動：24 小時內 IDENTIFY（bot 連上 Discord 時的登入請求）達到 1000 次時，Discord 會重設 bot token，而 cantus 不知道先前幾次啟動時登入過幾次。
- **log 一直出現 `there is no session to continue, so the bot logs in again`**：偶爾出現是正常的，bot 可能會 offline 一到兩分鐘。如果一直出現，請檢查是不是有別的程式在用同一個 bot token，有的話停掉其中一個，因為兩邊的登入次數會一起算進那 1000 次。如果找不到這樣的程式，請當作 token 已經外洩：按 **Reset Token**，換上新的 token，再重新啟動 cantus。
- **你用的是 0.7.1（含）以前的版本，log 重複出現 `Discord Gateway unexpected error: received 4004` 或 `received 4014`**：原因和上面相同，但這些版本不會停下來。這兩種情況大約每分鐘重試一次，請自己停掉 cantus，並升級到 0.7.2；token 錯誤的登入算不算在 1000 次之內，Discord 的文件沒有寫。這些版本的計數也從啟動開始累計，中間連上過也不會歸零：第 10 次 `IDENTIFY rejected` 之後，或是斷線加上連不上累計 1025 次之後（這時不會印任何訊息），bot 會一直 offline，直到你重新啟動 cantus。遇到 `4004` 與 `4014` 就停止，以及上面兩點引用的 log 文字，都是從 0.7.2 起才有的。
- **log 一直出現 `Discord sent an event larger than 16 MiB`**：有一個事件太大，cantus 收不下。bot 會一直重新連線；只要這一行還在出現，bot 就會漏收事件。這不是你的程式寫錯，cantus 也沒有可以調整這個上限的設定。這行 log 是從 0.7.2 起才有的。0.7.1 與更早版本的上限比較低，超過時同樣會一直重新連線，log 則會重複出現 `Discord Gateway unexpected error: sent 1009`；請升級到 0.7.2 或更新的版本。如果同時也出現 `there is no session to continue`，原因可能就是這個；重設 token 之前請先確認。
- **token 不小心 commit 出去**：立刻去 Developer Portal **Bot** tab **Reset Token**，舊的會立即失效。public key 不能單獨 reset，application 重建。

## 下一步

- 把 worker loop 包進你的 Agent / Workflow，讓 LLM 決定要回什麼。
- 加更多 slash command：複製第 7 步的 curl、改 `name` / `description` / `options`。
- 加 component（按鈕、select menu）：你 `send` 回去的 `data` payload 加 `components` array；Discord 把使用者點擊事件用 type=3 interaction 推回，跟 slash command 走同一條路徑。
- 上線部署：把 Cloudflare Tunnel 換成有固定 hostname 的 named tunnel，或放在自己的 reverse proxy 後面。兩種做法都要維持 `--auth-mode bearer`：經過你自己的 proxy 的請求，伺服器不一定認得出是遠端（見[本機與遠端請求](../protocols/serve.md#local-and-remote-requests)）。長期對外開放之前，請先讀 [auth 擋不住的已知問題](../protocols/serve.md#fail-fast-on-a-missing-token)。bot token / public key 用平台的 secrets manager 管理。
