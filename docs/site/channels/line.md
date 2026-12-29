# Cookbook: connect cantus to the LINE Messaging API (echo bot)

This walkthrough takes you from zero to a LINE official account that echoes what people write to it: a student sends a message, your bot sends one back. It assumes that you have worked through the [desktop quickstart](../quickstart-desktop.md) and that its environment is active in your terminal.

::: warning An interim way
cantus receives the messages, keeps them in a queue and sends your replies. It never decides what to say: handling the messages is your own code, in one file, `bot.py`. This way of starting it works with cantus 0.7.2. A later version may do it differently, and this page makes no promise about that.

The script was tried on macOS and Linux against a stand-in for LINE on the same computer, not against LINE itself. It was not tried on Windows.
:::

## 0. What you'll need

- A [LINE Developers Console](https://developers.line.biz/console/) account (sign in with the LINE app).
- `cantus-agent[serve]` 0.7.2 or later (`uv pip install "cantus-agent[serve]>=0.7.2"`) and `cloudflared`, both installed.
- A computer. The commands on this page are for macOS and Linux; Windows was not tried.

## 1. Create a Messaging API channel in the LINE Developers Console

1. Open the LINE Developers Console and create a new Provider (or reuse one you already have).
2. Under that Provider, choose **Create a new channel** and pick **Messaging API**.
3. Fill in the basics (channel name, icon, category) and submit. You'll land on the channel's detail page.
4. Open the **Messaging API** tab and note two values:
   - **Channel secret** (on the **Basic settings** tab) — this becomes `CANTUS_SERVE_CHANNEL_LINE_SECRET`.
   - **Channel access token (long-lived)** — issue one near the bottom of the **Messaging API** tab. This becomes `CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN`.

Both are secrets. Do **not** paste them into chat messages, commits, or issues.

## 2. Put the secrets in your shell (do **not** write them into source)

Do this in the terminal that will run the bot:

```bash
export CANTUS_SERVE_CHANNEL_LINE_SECRET="<channel secret from step 1>"
export CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN="<channel access token from step 1>"
```

If you prefer a `.env` file, add it to `.gitignore`. cantus itself does **not** read `.env` automatically, so you'll need `direnv` or a manual `source`.

## 3. Write `bot.py`

Make an empty folder and go into it (`cd`) in the terminal that has your secrets. Save this there as `bot.py`. To begin with, you only need to change `answer()`:

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import LineWebhookChannel, serve


def answer(text):
    """Your own code: the message goes in, the reply comes out."""
    return f"echo: {text}"


# ---- Copy the rest as it is. ----

# Your secrets come from the variables you set in step 2. Never write them in this file.
settings = Settings(auth_mode="bearer")
line = LineWebhookChannel()
app = serve(Registry(), channels=[line], settings=settings)


async def handle(event):
    if event["type"] != "message" or event["message"]["type"] != "text":
        return
    # to_thread() keeps the server going while answer() works.
    reply = await asyncio.to_thread(answer, event["message"]["text"])
    await line.send({
        "replyToken": event["replyToken"],
        "messages": [{"type": "text", "text": reply}],
    })


async def worker():
    while True:
        try:
            request = line.receive()
        except IndexError:  # no message is waiting
            await asyncio.sleep(0.1)
            continue
        for event in request.get("events", []):
            try:
                await handle(event)
            except Exception as error:
                print("One message got no reply:", type(error).__name__)


async def main():
    task = asyncio.create_task(worker())  # the name keeps the worker alive
    config = uvicorn.Config(app, host=settings.host, port=settings.port)
    await uvicorn.Server(config).serve()  # runs until you press Ctrl-C


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
```

What the rest does:

- `handle()` looks at one event. It skips everything that is not a text message, asks your `answer()` for the reply and sends it. This is your code as well: change it when your bot should react to more than text.
- `worker()` takes the events from the queue, one after another. One request from LINE can carry several events, so the worker walks through the list. When something goes wrong with one event, it prints the kind of error and goes on with the next.
- `main()` runs the worker and the server together, in one process. That is necessary: the queue is in the memory of the process that runs the server, so a worker in another terminal would never see a message.
- The registry is empty on purpose. The server then publishes no tool, and your own code can call its tools directly.

## 4. Start the bot

The server asks for a token, because the tunnel you open later publishes the whole server and not only the webhook. If this terminal already has `CANTUS_SERVE_BEARER_TOKEN` from the [desktop quickstart](../quickstart-desktop.md#serve-via-cli) (`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` prints `set` when it does), skip the token command below. Otherwise run it in the terminal that will run the bot. It also prints the token, because `cantus tui` in another terminal needs the same value; treat it like a password and keep it off a projector or a shared screen. The PowerShell and cmd forms are in the quickstart:

```bash
export CANTUS_SERVE_BEARER_TOKEN="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
echo "$CANTUS_SERVE_BEARER_TOKEN"
```

Try your `answer()` first, without the server. It prints `echo: hi`, and if your code has a mistake you see the full error message here:

```bash
python -c "import bot; print(bot.answer('hi'))"
```

Then start the bot:

```bash
python bot.py
```

It is ready when it prints `Uvicorn running on http://127.0.0.1:8765`. `bot.py` is the server, so do not run `cantus serve` as well: if one is still running from the quickstart, stop it first, or the bot ends with `address already in use`. Without a token the bot does not start either; the last line of the error then names `CANTUS_SERVE_BEARER_TOKEN`.

Press Ctrl-C once to stop the bot. If `answer()` is still at work, the bot waits for it to end, without saying so. That message gets no reply, and neither do the ones still in the queue.

Bearer auth does not apply to `POST /channels/line`: that route checks LINE's `X-Line-Signature` itself. It does protect the server's other routes: `/introspection`, the dashboard and the [documentation routes](../protocols/serve.md#documentation-routes). If you add a route of your own to `app`, give it `dependencies=[Depends(require_auth)]` (`Depends` is from `fastapi`, `require_auth` from `cantus.serve`): the tunnel publishes that route too.

## 5. Self-test with `curl`

Check your side before you involve LINE. Open a second terminal and set `CANTUS_SERVE_CHANNEL_LINE_SECRET` there to the same value as in step 2; the bot keeps running in the first one:

```bash
SECRET="$CANTUS_SERVE_CHANNEL_LINE_SECRET"
BODY='{"events":[],"destination":"U-test"}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" -binary | base64)

curl -i -X POST http://127.0.0.1:8765/channels/line \
  -H "X-Line-Signature: $SIG" \
  -H "Content-Type: application/json" \
  -d "$BODY"
```

You should get `HTTP/1.1 200 OK` with the body `{"ok":true}`. With a wrong signature you get `HTTP/1.1 401 Unauthorized` and `{"detail":"Authentication required"}` instead.

The request carries no message on purpose. The bot is running, so it would answer a made-up message for real: it would send a reply with a made-up reply token to LINE.

## 6. Open a Cloudflare Tunnel

**Read this first.** The tunnel publishes your whole server, and anyone who learns the URL can send requests to it. Known issue, still there in cantus 0.7.2: the server reads the whole request before it checks the signature, and there is no size limit. So anyone who knows the URL can make your computer hold a lot of memory, without your token or your channel secret. Someone who knows the URL may also be able to stall the server. Authentication does not stop this ([details](../protocols/serve.md#fail-fast-on-a-missing-token); not tested through a tunnel). So open the tunnel only while you use it, and close it with Ctrl-C after class.

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

Run it in a terminal of its own; it keeps running, like the bot. `cloudflared` prints a temporary URL like `https://<slug>.trycloudflare.com`. Your public webhook address is `https://<slug>.trycloudflare.com/channels/line`. The URL changes each time you open the tunnel, so repeat the next step then.

## 7. Set the webhook URL back in the LINE Developers Console

On the channel's **Messaging API** tab:

1. Paste `https://<slug>.trycloudflare.com/channels/line` into **Webhook URL**.
2. Click **Update**, then **Verify**. LINE sends an empty verification event.
   - When cantus sees a correct `X-Line-Signature` it returns 200; when the header is missing or doesn't match it returns 401 with `{"detail": "Authentication required"}`. A passing Verify means your secret is correct.
3. Toggle **Use webhook** to ON.
4. Further down the same page, turn off **Auto-reply messages** and **Greeting messages**. Otherwise LINE replies on your bot's behalf and gets in the way of your own.
5. Add the channel as a friend from your phone (the QR code is near the bottom of the **Messaging API** tab).

## 8. Talk to your bot

Message the bot from the LINE app on your phone. Within a few seconds you should see `echo: <whatever you typed>` come back. Then make `answer()` your own, and start the bot again after each change.

## 9. Common pitfalls

- **Verify fails in the LINE Console**: usually `CANTUS_SERVE_CHANNEL_LINE_SECRET` doesn't match the channel secret, or the bot or the tunnel isn't running yet.
- **The bot is friended but doesn't respond**: look at the terminal that runs `bot.py`. If no `POST /channels/line` line appears, the message did not arrive: check the webhook URL and **Use webhook**. If one appears and no reply follows, look for the next point, then check that Auto-reply and Greeting are both off in the LINE Console.
- **`One message got no reply: ...`**: the bot goes on, but it does not try this message again. `ChannelSendError` means that LINE answered the reply with an error: usually the reply token had expired (it is valid for a short time only, also while the message waits for an earlier one), the channel access token is wrong, or the reply is empty or too long. The self-test and Verify do not check the access token. A name with `Connect` or `Timeout` in it usually means that LINE, or the model or service that your `answer()` calls, could not be reached or took too long. Any other name is most likely an error in your own code: stop the bot, and in the same terminal call your `answer()` as in step 4, with the text that failed. The line names only the kind of error, because the full text can hold a secret.
- **You committed a token by accident**: go to the LINE Developers Console and **Issue a new channel access token** right away, which revokes the old one. A channel secret can't be reissued on its own; you have to rebuild the whole channel.

## Next steps

- Let your own agent write the reply: call it in `answer()`. [Build an agent](../quickstart-agent.md) shows how to make one; that page has a function that is also called `answer`, so rename one of the two. The bot answers one message at a time, so a slow agent makes the next user wait.
- Connect a Telegram bot: see [Telegram](./telegram.md).
