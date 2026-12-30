# Cookbook：用 cantus 接 Discord（echo bot）

這份教學帶你從零開始，做出一個 Discord bot：成員在你的伺服器說什麼，它就照樣回什麼。bot 會自己連到 Discord（Gateway WebSocket），所以不需要 tunnel，也不需要公開網址。開始之前，請先做完[桌面版 quickstart](../quickstart-desktop.md)，並在終端機裡啟用它建立的環境。

::: warning 這是過渡的寫法
cantus 負責收訊息、把訊息放進 queue，再把你的回覆送出去。它不會決定要回什麼：處理訊息是你自己寫的程式，全部放在 `bot.py` 這一個檔案裡。這種啟動方式適用於 cantus 0.7.2 與 0.7.3。之後的版本可能會換一種做法，這一頁不對此做任何保證。

這個腳本在 macOS 與 Linux 上試過，對象是同一台電腦上的假 Discord，沒有連過真正的 Discord；也沒有在 Windows 上試過。
:::

## 0. 你會用到的東西

- 一個 [Discord Developer Portal](https://discord.com/developers/applications) 帳號（你的一般 Discord 帳號就可以登入）。
- 你自己擁有管理員權限的 Discord 伺服器（測試用，新開一個也行）。
- 已安裝 `cantus-agent[serve]` 0.7.2 以上版本（`uv pip install "cantus-agent[serve]>=0.7.2"`）。
- 一台電腦。這一頁的指令是給 macOS 與 Linux 用的，沒有在 Windows 上試過。

## 1. 在 Discord Developer Portal 開一個 application

1. 進 [Discord Developer Portal](https://discord.com/developers/applications)，**New Application** → 取個名字（例如 `cantus-echo-bot`）。
2. 進到 application 詳細頁，記下三個值：
   - **Application ID**（**General Information** tab）── 這是 `CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID`。它是**公開值**，bot 的 install link 裡就有，不是 secret。
   - **Public Key**（同一頁稍下） ── 64 字元的 hex 字串。這是 `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY`；cantus 啟動時一定要有它，不過這份教學用不到：它的用途是驗證走 HTTP 送來的 slash command（見[說明](#_6-slash-command-和按鈕)）。
3. 切到 **Bot** tab：
   - 點 **Reset Token** 拿到 bot token（只會顯示一次） ── 這是 `CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN`。**真正的 secret，外洩等於別人可以用你的 bot 身分。**
   - 在 **Privileged Gateway Intents** 區開啟 **MESSAGE CONTENT INTENT**。cantus 預設會要求這個 intent；沒開的話，Discord 會拒絕連線（`4014`），bot 不會上線。`GUILDS`、`GUILD_MESSAGES` 與 `DIRECT_MESSAGES` 是非 privileged，預設就開。
4. 切到 **Installation**：
   - 在 **Installation Contexts** 確認已經選了 **Guild Install**。
   - 在 **Install Link** 選 **Discord Provided Link**。
   - 在 **Default Install Settings** 的 **Guild Install** 加上 `bot` 這個 scope。這時會出現 **Permissions** 選單，請選 `View Channels`、`Send Messages`、`Read Message History`。
   - 複製 install link，貼到瀏覽器打開，選 **Add to server**，再選你的測試伺服器，照畫面做到最後。

在 portal 裡的操作順序是照 [Discord 的文件](https://docs.discord.com/developers/quick-start/getting-started)（英文）寫的，查閱日期是 2026-12-29。我們沒有實際點過，所以按鈕的名稱可能不一樣。

## 2. 把 secrets 放進 shell（**不要**寫進 source）

在要跑 bot 的終端機裡執行：

```bash
export CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN="<bot token from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY="<public key hex string from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID="<application id from step 1>"
```

cantus **不會**自動讀 `.env`。要嘛用 `direnv`、要嘛 `source` 自己的腳本。

## 3. 寫 `bot.py`

開一個空資料夾，在設好 secret 的那個終端機裡用 `cd` 進去，再把下面的內容存成這個資料夾裡的 `bot.py`。一開始只需要改 `answer()`：

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import DiscordRealtimeChannel, serve


def answer(text):
    """你自己的程式：收到的訊息進來，要回的話出去。"""
    return f"echo: {text}"


# ---- 以下照抄就好 ----

# secret 來自你在第 2 步設好的變數，絕對不要寫進這個檔案。
settings = Settings(auth_mode="bearer")
discord = DiscordRealtimeChannel()
app = serve(Registry(), channels=[discord], settings=settings)


async def handle(event):
    if event.get("t") != "MESSAGE_CREATE":
        return
    message = event["d"]
    # 絕對不要回覆 bot。你自己的 bot 也是 bot，會跟自己講個不停。
    if message["author"].get("bot") or not message["content"]:
        return
    # answer() 執行時，to_thread() 讓 server 可以繼續工作。
    reply = await asyncio.to_thread(answer, message["content"])
    await discord.send({"channel_id": message["channel_id"], "data": {"content": reply}})


async def worker():
    while True:
        try:
            event = discord.receive()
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
- `worker()` 把 event 從 queue 裡一個一個拿出來。Discord 會送來很多種 event，只有 `MESSAGE_CREATE` 是新訊息。某個 event 出錯時，它會印出錯誤的種類，然後繼續處理下一個。
- `main()` 讓 worker 和 server 在同一個 process 裡一起跑。這是必要的：queue 放在跑 server 的那個 process 的記憶體裡，所以在另一個終端機裡執行的 worker 永遠看不到訊息。
- registry 是故意留空的。這樣 server 就不會公開任何 tool，而你自己的程式可以直接呼叫自己的 tool。

## 4. 啟動 bot

bot 會同時開一個小型的 server，這個 server 會要求 token。如果這個終端機已經照[桌面版 quickstart](../quickstart-desktop.md#serve-via-cli) 設好 `CANTUS_SERVE_BEARER_TOKEN`（設好了的話，`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` 會印出 `set`），下面那行產生 token 的指令就可以跳過；否則就在要跑 bot 的終端機裡執行它。這行指令也會把 token 印出來，因為在其他終端機跑 `cantus tui` 時要用同一組值。請把它當成密碼看待，別讓它出現在投影或分享的螢幕上。PowerShell 與 cmd 的寫法見 quickstart：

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

啟動後，bot 在 Discord client 上會從 offline 變成 online。連線成功時 cantus 不會印任何訊息；bot token 或 intent 設定錯誤時，會印出關閉代碼（見[常見坑](#_7-常見坑)）。

token 保護的是 server 的路由，例如 `/introspection`、dashboard 和[文件路由](../protocols/serve.md#documentation-routes)。echo bot 不需要從外面連到這些路由，所以不要為它開 tunnel，不用的時候也請把 bot 停掉。

## 5. 跟你的 bot 說話

在 Discord 伺服器隨便講句話，幾秒內應該就會看到 `echo: <你打的字>`。bot 會回覆它讀得到的每一個頻道，也會回覆私訊。接著把 `answer()` 改成你自己的，每次改完都要重新啟動 bot。

## 6. Slash command 和按鈕

這份教學只用一般訊息。`/ping` 這類 slash command 和按鈕事件，Discord 有兩種送法，在 cantus 0.7.3 最多只有其中一種行得通：

- **走 HTTP，也就是 application 設了 Interactions Endpoint URL 的時候：** 這樣送來的指令，`send()` 沒辦法回覆。cantus 會馬上回 type 5，意思是「稍後再回覆」，然後把 Discord 送來的內容放進 queue，但裡面沒有 `send()` 要的 `interaction` 這個 key；而 `send()` 也沒有「稍後再回覆」的寫法。所以請把 Developer Portal 的這個欄位留空，這樣也就不需要 tunnel。
- **走 bot 自己的連線，也就是那個欄位空著的時候：** 照 Discord 的文件，指令會以 `INTERACTION_CREATE` 這種 event 送來，而 `send()` 有 Discord 要的那種回覆格式。這只對假的 Discord 試過，沒有驗證過真正的 Discord。上面的 `handle()` 會略過這種 event。

想要有指令又不想處理這些，可以讓 `answer()` 去找 `!ping` 這樣的文字。

## 7. 常見坑

- **MESSAGE_CREATE event 的 `content` 是空字串**：只有附件的訊息本來就沒有文字。如果一般文字訊息也是空的，通常是你自己傳了 `intents`，但裡面沒有 `MESSAGE_CONTENT`。不要傳 `intents` 就會用預設值；另外要在 Developer Portal 的 **Bot** tab 開啟 MESSAGE CONTENT INTENT。
- **`One message got no reply: ...`**：bot 會繼續跑，但不會再重試這則訊息。`ChannelSendError` 代表 Discord 對這個回覆回了錯誤，常見的原因：bot 在那個頻道沒有 `Send Messages` 權限（重新邀請 bot，或在頻道設定加權限）、bot token 已經失效，或是回覆是空的或太長。名稱裡有 `Connect` 或 `Timeout` 時，通常是連不到 Discord，或是連不到你的 `answer()` 呼叫的模型或服務，也可能是對方太久沒有回應。`ValueError` 可能代表 bot token 結尾有看不見的換行或空白，或含有非 ASCII 的字元：請重新設定。其他名稱多半是你自己的程式出錯：先停掉 bot，在同一個終端機裡照第 4 步單獨呼叫 `answer()`，並換成出錯的那句話。這一行只印出錯誤的種類，因為完整內容可能含有 secret。
- **bot 一直 offline，log 出現 `Discord bot stopped`**：cantus 已停止連線，其他功能照常運作。`4004` 代表 bot token 錯誤，或複製時多帶了換行或空白；如果是多帶了換行或空白，去掉之後重新設定 token 就好；如果不是，請到 **Bot** tab 按 **Reset Token**，改用新的 token，因為 Discord 只會顯示 token 一次；其他用到舊 token 的程式也要一起換。`4014` 代表 bot 要求的 intent 沒有在 **Bot** tab 開啟；用預設值時，就是 MESSAGE CONTENT INTENT 沒開。改正原因之後，重新啟動 cantus。如果這一行說 Discord 連續 10 次拒絕登入，請先確認沒有別的程式在用這個 bot token，等大約十分鐘，再重新啟動一次。不要反覆重新啟動：24 小時內 IDENTIFY（bot 連上 Discord 時的登入請求）達到 1000 次時，Discord 會重設 bot token，而 cantus 不知道先前幾次啟動時登入過幾次。
- **log 一直出現 `there is no session to continue, so the bot logs in again`**：偶爾出現是正常的，bot 可能會 offline 一到兩分鐘。如果一直出現，請檢查是不是有別的程式在用同一個 bot token，有的話停掉其中一個，因為兩邊的登入次數會一起算進那 1000 次。如果找不到這樣的程式，請當作 token 已經外洩：按 **Reset Token**，換上新的 token，再重新啟動 cantus。
- **你用的是 0.7.1（含）以前的版本，log 重複出現 `Discord Gateway unexpected error: received 4004` 或 `received 4014`**：原因和上面相同，但這些版本不會停下來。這兩種情況大約每分鐘重試一次，請自己停掉 cantus，並升級到最新版；token 錯誤的登入算不算在 1000 次之內，Discord 的文件沒有寫。這些版本的計數也從啟動開始累計，中間連上過也不會歸零：第 10 次 `IDENTIFY rejected` 之後，或是斷線加上連不上累計 1025 次之後（這時不會印任何訊息），bot 會一直 offline，直到你重新啟動 cantus。遇到 `4004` 與 `4014` 就停止，以及上面兩點引用的 log 文字，都是從 0.7.2 起才有的。
- **log 一直出現 `Discord sent an event larger than 16 MiB`**：有一個事件太大，cantus 收不下。bot 會一直重新連線；只要這一行還在出現，bot 就會漏收事件。這不是你的程式寫錯，cantus 也沒有可以調整這個上限的設定。這行 log 是從 0.7.2 起才有的。0.7.1 與更早版本的上限比較低，超過時同樣會一直重新連線，log 則會重複出現 `Discord Gateway unexpected error: sent 1009`；請升級到 0.7.2 或更新的版本。如果同時也出現 `there is no session to continue`，原因可能就是這個；重設 token 之前請先確認。
- **log 一直出現 `Discord Gateway: the proxy settings cannot be used; check WSS_PROXY, SOCKS_PROXY and HTTPS_PROXY, also in lower case, and the proxy settings of the system. The bot tries again.`**：設定改對之前，bot 會一直 offline。proxy 網址開頭要寫種類，多半是 `http://`；帳號與密碼要嘛都寫，要嘛都不寫。密碼後面要有 `@` 和主機；密碼裡的 `/`、`?`、`#` 要寫成 `%2F`、`%3F`、`%23`。SOCKS proxy（例如 `socks5://`）需要 `python-socks` 套件：`pip install "python-socks[asyncio]"`。如果不經過 proxy 也連得到 Discord，請把 `gateway.discord.gg` 加進 `NO_PROXY` 和 `no_proxy`，兩個都要，因為只有其中一個有效。改好之後重新啟動 cantus。0.7.2（含）以前的版本沒有這一行，log 可能寫出 proxy 網址，連同密碼。
- **log 偶爾出現 `Discord Gateway unexpected error: ...`**：連線失敗或中斷了，bot 會自己重新連線。從 0.7.3 起，這一行會寫錯誤的類型與代碼，例如 `ConnectionRefusedError (errno 61)` 或 `InvalidProxyStatus (HTTP 407)`；如果是憑證的問題，也會寫原因。其他內容會省略，因為可能含有 proxy 的密碼。`HTTP 407` 代表 proxy 要求帳號與密碼，或不接受你給的；`SSLCertVerificationError` 代表憑證沒有通過驗證，常見的原因是學校或公司的網路會檢查流量。如果這一行一直出現，請檢查網路。
- **token 不小心 commit 出去**：立刻去 Developer Portal **Bot** tab **Reset Token**，舊的會立即失效。public key 和 application ID 都不是 secret。

## 下一步

- 讓你自己的 agent 來寫回覆：在 `answer()` 裡呼叫它。怎麼做一個 agent，見[組 Agent](../quickstart-agent.md)；那一頁有一個函式也叫 `answer`，請把其中一個改名。bot 一次只處理一則訊息，所以 agent 慢的話，下一個人就要等。
- 不要直接照抄那一頁的 `chat()`。它讓所有人共用一份記憶，所以一個人傳給 bot 的話，會出現在下一個人的 prompt 裡。不用記憶時，寫 `state = agent.run(text)`，再回傳 `getattr(state.stream[-1], "answer", "我找不到答案。")`。或讓每個人各有一份記憶，用 dict 把每個人的 id 對應到一個 `ShortTermMemory`：讓 `handle()` 也把是誰傳的交給你的程式，也就是 `message["author"]["id"]`。
- 你不會交給陌生人使用的 Tool，就不要給這個 agent。能傳訊息給 bot 的人，決定了 agent 會讀到什麼，也可能用話術讓它使用手上的 Tool。所以，會讀你自己的檔案、會刪除東西或會花錢的 Tool，都不要放。每一則訊息都會讓 agent 呼叫模型，最多八次。用付費的模型時，請在供應商的帳號設定花費上限（[最多可能花多少](../model-providers.md#回答被截斷時)）。
- 接 LINE 或 Telegram：看 [LINE cookbook](./line.md) 與 [Telegram](./telegram.md)。
