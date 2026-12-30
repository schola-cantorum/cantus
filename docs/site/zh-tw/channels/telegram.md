# Cookbook：把 Telegram bot 接上 cantus（echo bot）

這份教學帶你從零開始，做出一個 Telegram bot：你說什麼，它就照樣回什麼。整體流程跟 [LINE cookbook](./line.md) 幾乎一樣，只有一個差別：Telegram 不用 HMAC 簽章。它改用你在 `setWebhook` 時自己挑的 `secret_token`，把這個字串原封不動回傳給你，cantus 再拿來逐字比對 header。開始之前，請先做完[桌面版 quickstart](../quickstart-desktop.md)，並在終端機裡啟用它建立的環境。

::: warning 這是過渡的寫法
cantus 負責收訊息、把訊息放進 queue，再把你的回覆送出去。它不會決定要回什麼：處理訊息是你自己寫的程式，全部放在 `bot.py` 這一個檔案裡。這種啟動方式適用於 cantus 0.7.2 與 0.7.3。之後的版本可能會換一種做法，這一頁不對此做任何保證。

這個腳本在 macOS 與 Linux 上試過，對象是同一台電腦上的假 Telegram，沒有連過真正的 Telegram；也沒有在 Windows 上試過。
:::

## 0. 你會用到的東西

- 一個 Telegram 帳號（用 App 登入即可）。
- 已安裝 `cantus-agent[serve]` 0.7.2 以上版本（`uv pip install "cantus-agent[serve]>=0.7.2"`）與 `cloudflared`。
- 一台電腦。這一頁的指令是給 macOS 與 Linux 用的，沒有在 Windows 上試過。

## 1. 跟 `@BotFather` 申請一個 bot

以下步驟和第 7 步的呼叫，都是照 Telegram 的文件寫的，查閱日期是 2026-12-29。我們沒有用真正的 bot 試過。

1. 在 Telegram 搜尋 `@BotFather`，按 **Start**。
2. 傳 `/newbot`，照著提示給 bot 一個 display name，再給它一個唯一的 `@username`（結尾一定要是 `bot`）。
3. `@BotFather` 會回你一個 **bot token**（長得像 `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ_aBC123-Def`）。這就是你的 `CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN`，千萬別外流。
4. 可做可不做、但很方便的一步：對 `@BotFather` 跑 `/setprivacy`，選 **Disable**，這樣 bot 在群組裡就能收到每一則訊息，而不是只收 `/command`。如果 bot 已經在群組裡，要先移除再重新加入，改變才會生效。如果你只打算一對一聊天，這步可以跳過。

## 2. 自己想一個 secret_token

這個字串是你在 `setWebhook` 時自己挑的。從此之後，Telegram 每次送來的 POST 都會把它放在 `X-Telegram-Bot-Api-Secret-Token` header 裡，cantus 在接受請求前會用一次 `hmac.compare_digest` 把這個 header 比對掉。

在要跑 bot 的終端機裡執行：

```bash
export CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN="<bot token from BotFather>"
export CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN="$(openssl rand -hex 32)"
echo "$CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN"
```

`openssl rand -hex 32` 會給你一串 64 個字元的 hex string。Telegram 規定 secret_token 要落在 1–256 個字元、只能用 `A-Z a-z 0-9 _ -` 這些字元，所以 hex string 完全合法。

最後一行會把 secret_token 印出來，請先記下來：第 5、7 步要在別的終端機用同一個值，那時這個終端機正被 bot 佔用。bot token 可以再從 BotFather 複製。請把兩者都當成密碼看待，別讓它們出現在投影或分享的螢幕上。

## 3. 寫 `bot.py`

開一個空資料夾，在設好 secret 的那個終端機裡用 `cd` 進去，再把下面的內容存成這個資料夾裡的 `bot.py`。一開始只需要改 `answer()`：

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import TelegramWebhookChannel, serve


def answer(text):
    """你自己的程式：收到的訊息進來，要回的話出去。"""
    return f"echo: {text}"


# ---- 以下照抄就好 ----

# secret 來自你在第 2 步設好的變數，絕對不要寫進這個檔案。
settings = Settings(auth_mode="bearer")
telegram = TelegramWebhookChannel()
app = serve(Registry(), channels=[telegram], settings=settings)


async def handle(event):
    message = event.get("message", {})
    if "text" not in message:
        return
    # answer() 執行時，to_thread() 讓 server 可以繼續工作。
    reply = await asyncio.to_thread(answer, message["text"])
    await telegram.send({"chat_id": message["chat"]["id"], "text": reply})


async def worker():
    while True:
        try:
            event = telegram.receive()
        except IndexError:  # 沒有訊息在等
            await asyncio.sleep(0.1)
            continue
        try:
            await handle(event)
        except Exception as error:
            print("One message got no reply:", type(error).__name__)


async def main():
    task = asyncio.create_task(worker())  # 有名字指著它，worker 才不會被回收
    config = uvicorn.Config(app, host=settings.host, port=settings.port)
    await uvicorn.Server(config).serve()  # 一直執行，直到你按下 Ctrl-C


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
```

其餘的部分在做什麼：

- `handle()` 處理一個 event。不是文字訊息就略過，是的話就向你的 `answer()` 要回覆，再送出去。這也是你的程式：想讓 bot 對文字以外的東西有反應時，就改這裡。
- `worker()` 把 event 從 queue 裡一個一個拿出來。Telegram 的一個請求只有一個 event。某個 event 出錯時，它會印出錯誤的種類，然後繼續處理下一個。
- `main()` 讓 worker 和 server 在同一個 process 裡一起跑。這是必要的：queue 放在跑 server 的那個 process 的記憶體裡，所以在另一個終端機裡執行的 worker 永遠看不到訊息。
- registry 是故意留空的。這樣 server 就不會公開任何 tool，而你自己的程式可以直接呼叫自己的 tool。

## 4. 啟動 bot

server 會要求 token，因為之後開的 tunnel 公開的是整個 server，不只是 webhook。如果這個終端機已經照[桌面版 quickstart](../quickstart-desktop.md#serve-via-cli) 設好 `CANTUS_SERVE_BEARER_TOKEN`（設好了的話，`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` 會印出 `set`），下面那行產生 token 的指令就可以跳過；否則就在要跑 bot 的終端機裡執行它。這行指令也會把 token 印出來，因為在其他終端機跑 `cantus tui` 時要用同一組值。請把它當成密碼看待，別讓它出現在投影或分享的螢幕上。PowerShell 與 cmd 的寫法見 quickstart：

```bash
export CANTUS_SERVE_BEARER_TOKEN="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
echo "$CANTUS_SERVE_BEARER_TOKEN"
```

先不開 server，單獨試你的 `answer()`。它會印出 `echo: hi`；如果程式寫錯了，完整的錯誤訊息會出現在這裡：

```bash
python -c "import bot; print(bot.answer('hi'))"
```

接著啟動 bot：

```bash
python bot.py
```

看到 `Uvicorn running on http://127.0.0.1:8765` 就代表準備好了。`bot.py` 本身就是 server，所以不要再執行 `cantus serve`：如果 quickstart 開的那個還在跑，請先停掉它，不然 bot 會印出 `address already in use` 然後結束。沒有設 token 時 bot 也不會啟動，錯誤訊息的最後一行會寫出 `CANTUS_SERVE_BEARER_TOKEN`。

按一次 Ctrl-C 就能停掉 bot。如果 `answer()` 還在執行，bot 會等它做完，等的時候不會印出任何訊息；那則訊息不會有回覆，還在 queue 裡的訊息也不會有。

如果 `cantus tui` 還開著，停掉或重新啟動 bot 之前，請先在那裡按 `q` 離開。bot 沒有在跑的時候，別的程式可能佔用它的 port，`cantus tui` 就會把 token 送給那個程式。如果忘了，請現在就按 `q` 離開；bot 在跑的話先停掉，用上面的指令換一個新的 token，再啟動 bot。

bearer auth 管不到 `POST /channels/telegram`：這個路由自己檢查 `X-Telegram-Bot-Api-Secret-Token` header。server 的其他路由則會受到保護：`/introspection`、dashboard 和[文件路由](../protocols/serve.md#documentation-routes)。如果你在 `app` 上加了自己的路由，請加上 `dependencies=[Depends(require_auth)]`（`Depends` 來自 `fastapi`，`require_auth` 來自 `cantus.serve`），因為 tunnel 也會公開那個路由。

## 5. 用 `curl` 自我測試

先確認自己這一側沒問題，再接上 Telegram。開第二個終端機，把 `CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN` 設成和第 2 步相同的值；bot 繼續在第一個終端機裡跑。電腦和別人共用時，執行指令的當下，別人可能看得到 secret token，請跳過這一步。

```bash
curl -i -X POST http://127.0.0.1:8765/channels/telegram \
  -H "X-Telegram-Bot-Api-Secret-Token: $CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"update_id":1}'
```

你應該會拿到 `HTTP/1.1 200 OK`，body 是 `{"ok":true}`。secret token 不對的話，會拿到 `HTTP/1.1 401 Unauthorized` 和 `{"detail":"Authentication required"}`。

這個請求故意不帶訊息。bot 正在跑，如果你送一則假訊息，它會真的去回：把一則回覆送到一個不存在的聊天室，也就是送給 Telegram。

## 6. 開 Cloudflare Tunnel

**開之前先讀這一段。** tunnel 公開的是整個 server，知道 URL 的人都能對它送出請求。Telegram 靠 `secret_token` header 證明自己的身分，cantus 會先比對這個 header，才讀請求的其餘部分，所以陌生人送來的訊息還沒讀就會被拒絕。已知問題，cantus 0.7.3 也還有：知道 URL 的人不用任何 token，可能也能讓 server 停住，或讓你的電腦佔用大量記憶體。這件事 auth 擋不住（見[說明](../protocols/serve.md#fail-fast-on-a-missing-token)；經過 tunnel 的情況沒有實測）。所以要用的時候才開 tunnel，下課之後就按 Ctrl-C 把它關掉。

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

請在另一個終端機裡執行它；它會和 bot 一樣一直跑著。`cloudflared` 會印出一個像 `https://<slug>.trycloudflare.com` 的臨時網址，你對外的 webhook 網址就是 `https://<slug>.trycloudflare.com/channels/telegram`。每次重開 tunnel，這個網址都會變，到時候要重做下一步。

## 7. 把 webhook URL 註冊給 Telegram

Telegram 沒有 web console，所以直接打 Bot API。bot 和 tunnel 各佔用一個終端機，請再開一個，把第 2 步那兩個變數設成相同的值。在共用的電腦上，指令執行期間別人看得到這兩個 token：

```bash
BOT_TOKEN="$CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN"
SECRET_TOKEN="$CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN"
WEBHOOK_URL="https://<slug>.trycloudflare.com/channels/telegram"

curl -i -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"${WEBHOOK_URL}\",\"secret_token\":\"${SECRET_TOKEN}\"}"
```

正常的話，回應裡會有 `"ok":true`。

如果你跑了兩次想換 URL，卻忘了 `setWebhook` 會直接蓋掉上一次的設定，可以先用 `deleteWebhook` 清掉：

```bash
curl "https://api.telegram.org/bot${BOT_TOKEN}/deleteWebhook"
```

## 8. 跟你的 bot 說話

打開 Telegram App，對 `@<your_bot_username>` 發一則訊息，幾秒內應該就會收到 `echo: <你剛剛打的字>`。接著把 `answer()` 改成你自己的，每次改完都要重新啟動 bot。

tunnel 連到的是那個 port，不是你的 bot。bot 沒有在跑的時候，如果別的程式佔用了那個 port，從網際網路就連得到它，它也會收到傳給 bot 的訊息和你的 `secret_token`。所以：

- **這台電腦也有別人在用：** 每次重新啟動 bot 之前，先關掉 tunnel，等 bot 準備好再打開。新的 tunnel 會有新的網址，所以要重做第 7 步。
- **這台電腦只有你在用：** 如果馬上就會重新啟動 bot，可以讓 tunnel 開著。這時風險比較小，但仍然存在。
- **bot 沒有順利啟動：** 關掉 tunnel。如果是別的程式佔用了 port，還要在執行 bot 的終端機照第 2 步換一個新的 `secret_token`。等 port 空出來再啟動 bot；bot 準備好之後，才重開 tunnel，並重做第 7 步。
- **你要停止工作了：** 先關掉 tunnel，再停掉 bot。

想少重啟幾次，可以讓 bot 繼續跑，另外開一個終端機：先用 `cd` 進到 `bot.py` 的資料夾，啟用同一個 Python 環境，把第 2 步和第 4 步的變數設成和執行 bot 的終端機一樣的值，再照第 4 步單獨試新的 `answer()`。

## 9. 常見地雷

- **`setWebhook` 回報和 HTTPS 或 SSL 有關的錯誤**：Telegram 規定 webhook 一定要走 HTTPS。Cloudflare Tunnel 預設就是 HTTPS，所以這通常代表你不小心把 URL 填成了 `http://...`。
- **bot 完全沒反應**：去 `https://api.telegram.org/bot${BOT_TOKEN}/getWebhookInfo` 看一下 `last_error_date` / `last_error_message`。`last_error_message` 裡如果有 `401`，就是 `secret_token` 對不上。
- **`One message got no reply: ...`**：bot 會繼續跑，但不會再重試這則訊息。`ChannelSendError` 代表 Telegram 對這個回覆回了錯誤，常見的原因：bot token 設錯、使用者封鎖了 bot，或是回覆是空的或太長。自我測試不會檢查 bot token。名稱裡有 `Connect` 或 `Timeout` 時，通常是連不到 Telegram，或是連不到你的 `answer()` 呼叫的模型或服務，也可能是對方太久沒有回應。其他名稱多半是你自己的程式出錯：先停掉 bot，在同一個終端機裡照第 4 步單獨呼叫 `answer()`，並換成出錯的那句話。這一行只印出錯誤的種類，因為完整內容可能含有 secret。
- **bot token 出現在 log 裡**：Telegram 的網址裡就有這個 token。log 等級是 `INFO` 時，HTTP 函式庫會記錄這個網址；從 0.7.3 起，cantus 會用 `***` 取代 token。0.7.2（含）以前的版本，只要把整個程式的等級開到 `INFO`，例如 `logging.basicConfig(level=logging.INFO)`，token 就會出現，所以請維持在 `WARNING`。不論哪個版本，都不要分享等級是 `DEBUG` 的 log。如果分享過 token，請用 `@BotFather` 的 `/revoke` 換一個新的。

## 下一步

- 讓你自己的 agent 來寫回覆：在 `answer()` 裡呼叫它。怎麼做一個 agent，見[組 Agent](../quickstart-agent.md)；那一頁有一個函式也叫 `answer`，請把其中一個改名。bot 一次只處理一則訊息，所以 agent 慢的話，下一個人就要等。
- 不要直接照抄那一頁的 `chat()`。它讓所有人共用一份記憶，所以一個人傳給 bot 的話，會出現在下一個人的 prompt 裡。不用記憶時，寫 `state = agent.run(text)`，再回傳 `getattr(state.stream[-1], "answer", "我找不到答案。")`。或讓每個人各有一份記憶，用 dict 把每個人的 id 對應到一個 `ShortTermMemory`：讓 `handle()` 也把是誰傳的交給你的程式，也就是 `message["from"]["id"]`。
- 你不會交給陌生人使用的 Tool，就不要給這個 agent。能傳訊息給 bot 的人，決定了 agent 會讀到什麼，也可能用話術讓它使用手上的 Tool。所以，會讀你自己的檔案、會刪除東西或會花錢的 Tool，都不要放。每一則訊息都會讓 agent 呼叫模型，最多八次。用付費的模型時，請在供應商的帳號設定花費上限（[最多可能花多少](../model-providers.md#回答被截斷時)）。
- 接 LINE：[LINE cookbook](./line.md)。
