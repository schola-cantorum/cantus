# Cookbook：把 cantus 接上 LINE Messaging API（echo bot）

這份教學帶你從零開始，做出一個 LINE 官方帳號：你說什麼，它就照樣回什麼。開始之前，請先做完[桌面版 quickstart](../quickstart-desktop.md)，並在終端機裡啟用它建立的環境。

::: warning 這是過渡的寫法
cantus 負責收訊息、把訊息放進 queue，再把你的回覆送出去。它不會決定要回什麼：處理訊息是你自己寫的程式，全部放在 `bot.py` 這一個檔案裡。這種啟動方式適用於 cantus 0.7.2 與 0.7.3。之後的版本可能會換一種做法，這一頁不對此做任何保證。

這個腳本在 macOS 與 Linux 上試過，對象是同一台電腦上的假 LINE，沒有連過真正的 LINE；也沒有在 Windows 上試過。
:::

## 0. 你會用到的東西

- 一個 LINE 帳號，和一支裝了 LINE App 的手機。
- 已安裝 `cantus-agent[serve]` 0.7.2 以上版本（`uv pip install "cantus-agent[serve]>=0.7.2"`）與 `cloudflared`。
- 一台電腦。這一頁的指令是給 macOS 與 Linux 用的，沒有在 Windows 上試過。

## 1. 建立 LINE 官方帳號，並開啟 Messaging API

你的 bot 就是一個 LINE 官方帳號。替這個帳號開啟 Messaging API 時，LINE 會建立對應的 channel；從 2024 年 9 月起，Developers Console 已經不能直接建立這種 channel。以下步驟是照 LINE 的文件（[開始使用](https://developers.line.biz/en/docs/messaging-api/getting-started/)、[建立 bot](https://developers.line.biz/en/docs/messaging-api/building-bot/)，英文）寫的，查閱日期是 2026-12-29。我們沒有實際點過，所以按鈕的名稱可能不一樣。

1. 建立 LINE 官方帳號。上面連結的「開始使用」頁會帶你到入口：先用你的 LINE 帳號或電子郵件註冊 Business ID，再填寫新帳號的表單。
2. 登入 [LINE Official Account Manager](https://manager.line.biz/)，打開這個帳號，在設定裡啟用 **Messaging API**。第一次使用時，LINE 會請你填姓名和電子郵件，建立開發者帳號。
3. 過程中要選一個 **provider**，也就是提供這個 bot 的個人或團體。還沒有的話，就建立一個新的。請仔細選，因為帳號的 provider 之後不能更改。
4. 用同一個帳號登入 [LINE Developers Console](https://developers.line.biz/console/)，打開那個 provider，再打開新的 Messaging API channel，把兩個值記下來：
   - **Channel secret**（在 **Basic settings** 分頁）── 它對應到 `CANTUS_SERVE_CHANNEL_LINE_SECRET`。
   - **Channel access token (long-lived)** ── 在 **Messaging API** 分頁發一個出來，它對應到 `CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN`。

這兩個值都是 secret。**千萬不要**把它們貼進聊天訊息、commit 或 issue 裡。

## 2. 把 secrets 放進 shell（**不要**寫死在程式碼裡）

在要跑 bot 的終端機裡執行：

```bash
export CANTUS_SERVE_CHANNEL_LINE_SECRET="<channel secret from step 1>"
export CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN="<channel access token from step 1>"
```

如果你比較習慣用 `.env` 檔，記得把它加進 `.gitignore`。cantus 本身**不會**自動去讀 `.env`，所以你得搭配 `direnv`，或是自己手動 `source` 一下。

## 3. 寫 `bot.py`

開一個空資料夾，在設好 secret 的那個終端機裡用 `cd` 進去，再把下面的內容存成這個資料夾裡的 `bot.py`。一開始只需要改 `answer()`：

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import LineWebhookChannel, serve


def answer(text):
    """你自己的程式：收到的訊息進來，要回的話出去。"""
    return f"echo: {text}"


# ---- 以下照抄就好 ----

# secret 來自你在第 2 步設好的變數，絕對不要寫進這個檔案。
settings = Settings(auth_mode="bearer")
line = LineWebhookChannel()
app = serve(Registry(), channels=[line], settings=settings)


async def handle(event):
    if event["type"] != "message" or event["message"]["type"] != "text":
        return
    # answer() 執行時，to_thread() 讓 server 可以繼續工作。
    reply = await asyncio.to_thread(answer, event["message"]["text"])
    await line.send({
        "replyToken": event["replyToken"],
        "messages": [{"type": "text", "text": reply}],
    })


def report(error):
    print("One message got no reply:", type(error).__name__)


async def worker():
    while True:
        try:
            request = line.receive()
        except IndexError:  # 沒有訊息在等
            await asyncio.sleep(0.1)
            continue
        try:
            for event in request["events"]:
                try:
                    await handle(event)
                except Exception as error:
                    report(error)
        except Exception as error:  # 這個請求裡沒有 event 清單
            report(error)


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
- `worker()` 把 event 從 queue 裡一個一個拿出來。LINE 的一個請求可以裝好幾個 event，所以 worker 會把整個清單走過一遍。某個 event 出錯時，它會印出錯誤的種類，然後繼續處理下一個。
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

bearer auth 管不到 `POST /channels/line`：這個路由自己檢查 LINE 的 `X-Line-Signature`。server 的其他路由則會受到保護：`/introspection`、dashboard 和[文件路由](../protocols/serve.md#documentation-routes)。如果你在 `app` 上加了自己的路由，請加上 `dependencies=[Depends(require_auth)]`（`Depends` 來自 `fastapi`，`require_auth` 來自 `cantus.serve`），因為 tunnel 也會公開那個路由。

## 5. 用 `curl` 自我測試

先確認自己這一側沒問題，再接上 LINE。開第二個終端機，把 `CANTUS_SERVE_CHANNEL_LINE_SECRET` 設成和第 2 步相同的值；bot 繼續在第一個終端機裡跑。電腦和別人共用時，執行這些指令的當下，別人可能看得到 channel secret：請跳過這一步，改用第 7 步的 **Verify**。

```bash
SECRET="$CANTUS_SERVE_CHANNEL_LINE_SECRET"
BODY='{"events":[],"destination":"U-test"}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" -binary | base64)

curl -i -X POST http://127.0.0.1:8765/channels/line \
  -H "X-Line-Signature: $SIG" \
  -H "Content-Type: application/json" \
  -d "$BODY"
```

你應該會拿到 `HTTP/1.1 200 OK`，body 是 `{"ok":true}`。簽章不對的話，會拿到 `HTTP/1.1 401 Unauthorized` 和 `{"detail":"Authentication required"}`。

這個請求故意不帶訊息。bot 正在跑，如果你送一則假訊息，它會真的去回：把一則帶著假 reply token 的回覆送給 LINE。

## 6. 開 Cloudflare Tunnel

**開之前先讀這一段。** tunnel 公開的是整個 server，知道 URL 的人都能對它送出請求。已知問題，cantus 0.7.3 也還有：server 會先收完整個請求，才檢查簽章，而且沒有大小上限。所以知道 URL 的人不需要你的 token，也不需要 channel secret，就能讓你的電腦佔用大量記憶體；也可能讓 server 停住。這件事 auth 擋不住（見[說明](../protocols/serve.md#fail-fast-on-a-missing-token)；經過 tunnel 的情況沒有實測）。所以要用的時候才開 tunnel，下課之後就按 Ctrl-C 把它關掉。

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

請在另一個終端機裡執行它；它會和 bot 一樣一直跑著。`cloudflared` 會印出一個像 `https://<slug>.trycloudflare.com` 的臨時網址，你對外的 webhook 網址就是 `https://<slug>.trycloudflare.com/channels/line`。每次重開 tunnel，這個網址都會變，到時候要重做下一步。

## 7. 回 LINE Developers Console 設定 webhook URL

回到這個 channel 的 **Messaging API** 分頁（和第 1 步一樣是照 LINE 的文件寫的，沒有實際點過）：

1. 按 **Webhook URL** 底下的 **Edit**，貼上 `https://<slug>.trycloudflare.com/channels/line`。
2. 按 **Update**，再按 **Verify**。LINE 會丟一個空的 verification event 過來。
   - cantus 看到正確的 `X-Line-Signature` 就回 200；header 不見了或對不上，就回 401，body 是 `{"detail": "Authentication required"}`。Verify 過得了，就代表你的 secret 設對了。
3. 把 **Use webhook** 切到 ON。
4. 新的 channel 預設會開啟 **Auto-reply messages** 和 **Greeting messages**，LINE 會替你的 bot 自動回覆。在同一個分頁，按這兩項旁邊的 **Edit** 會打開 LINE Official Account Manager，請在那裡把兩個都關掉。
5. 用手機把這個帳號加為好友（QR code 在 **Messaging API** 分頁）。

## 8. 跟你的 bot 說話

用手機上的 LINE App 對這個 bot 說句話，幾秒之內應該就會看到 `echo: <你剛剛打的字>` 跳回來。接著把 `answer()` 改成你自己的，每次改完都要重新啟動 bot。

tunnel 連到的是那個 port，不是你的 bot。bot 沒有在跑的時候，如果別的程式佔用了那個 port，從網際網路就連得到它，它也會收到傳給 bot 的訊息。所以：

- **這台電腦也有別人在用：** 每次重新啟動 bot 之前，先關掉 tunnel，等 bot 準備好再打開。新的 tunnel 會有新的網址，所以要重做第 7 步。
- **這台電腦只有你在用：** 如果馬上就會重新啟動 bot，可以讓 tunnel 開著。這時風險比較小，但仍然存在。
- **bot 沒有順利啟動：** 關掉 tunnel。
- **你要停止工作了：** 先關掉 tunnel，再停掉 bot。

想少重啟幾次，可以讓 bot 繼續跑，另外開一個終端機：先用 `cd` 進到 `bot.py` 的資料夾，啟用同一個 Python 環境，把第 2 步和第 4 步的變數設成和執行 bot 的終端機一樣的值，再照第 4 步單獨試新的 `answer()`。

## 9. 常見的坑

- **在 LINE Console 按 Verify 失敗**：多半是 `CANTUS_SERVE_CHANNEL_LINE_SECRET` 跟 channel secret 對不起來，或是 bot、tunnel 還沒跑起來。
- **bot 加了好友卻不回話**：看跑 `bot.py` 的那個終端機。沒有出現 `POST /channels/line` 那一行，代表訊息沒有送到，請檢查 webhook URL 和 **Use webhook**。有出現卻沒有回覆，請先看下一點，再確認 Auto-reply 和 Greeting 都已經在 LINE Official Account Manager 關掉了。
- **`One message got no reply: ...`**：bot 會繼續跑，但不會再重試這則訊息。`ChannelSendError` 代表 LINE 對這個回覆回了錯誤，常見的原因：reply token 過期了（它的效期很短，訊息排隊等前一則處理完的時間也算在內）、channel access token 設錯，或是回覆是空的或太長。自我測試和 Verify 都不會檢查 access token。名稱裡有 `Connect` 或 `Timeout` 時，通常是連不到 LINE，或是連不到你的 `answer()` 呼叫的模型或服務，也可能是對方太久沒有回應。`ValueError` 可能代表 channel access token 結尾有看不見的換行或空白，或含有非 ASCII 的字元：請照第 2 步重新設定。其他名稱多半是你自己的程式出錯：先停掉 bot，在同一個終端機裡照第 4 步單獨呼叫 `answer()`，並換成出錯的那句話。這一行只印出錯誤的種類，因為完整內容可能含有 secret。
- **不小心把 secret commit 出去了**：馬上到 LINE Developers Console 換掉它。Access token：在 **Messaging API** 分頁發一個新的 long-lived token。LINE 可以讓舊的再有效最多 24 小時，請不要這樣選。Channel secret：在 **Basic settings** 分頁按 **Issue** 就會產生新的，舊的隨即失效；這需要這個 channel 的 Admin 權限。接著照第 2 步設好新的值，再重新啟動 bot。

## 下一步

- 讓你自己的 agent 來寫回覆：在 `answer()` 裡呼叫它。怎麼做一個 agent，見[組 Agent](../quickstart-agent.md)；那一頁有一個函式也叫 `answer`，請把其中一個改名。bot 一次只處理一則訊息，所以 agent 慢的話，下一個人就要等。
- 不要直接照抄那一頁的 `chat()`。它讓所有人共用一份記憶，所以一個人傳給 bot 的話，會出現在下一個人的 prompt 裡。不用記憶時，寫 `state = agent.run(text)`，再回傳 `getattr(state.stream[-1], "answer", "我找不到答案。")`。或讓每個人各有一份記憶，用 dict 把每個人的 id 對應到一個 `ShortTermMemory`：讓 `handle()` 也把是誰傳的交給你的程式，也就是 `event["source"]["userId"]`。
- 你不會交給陌生人使用的 Tool，就不要給這個 agent。能傳訊息給 bot 的人，決定了 agent 會讀到什麼，也可能用話術讓它使用手上的 Tool。所以，會讀你自己的檔案、會刪除東西或會花錢的 Tool，都不要放。每一則訊息都會讓 agent 呼叫模型，最多八次。用付費的模型時，請在供應商的帳號設定花費上限（[最多可能花多少](../model-providers.md#回答被截斷時)）。
- 接一個 Telegram bot：看 [Telegram](./telegram.md)。
