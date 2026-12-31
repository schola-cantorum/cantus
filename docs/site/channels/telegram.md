# Cookbook: Connect a Telegram bot to cantus (echo bot)

This walkthrough takes you from zero to a Telegram bot that echoes what people write to it. The flow mirrors the [LINE cookbook](./line.md), with one difference: Telegram does not sign requests with HMAC. Instead, it sends back the `secret_token` you choose at `setWebhook` time, and cantus compares that header for equality. It assumes that you have worked through the [desktop quickstart](../quickstart-desktop.md) and that its environment is active in your terminal.

::: warning An interim way
cantus receives the messages, keeps them in a queue and sends your replies. It never decides what to say: handling the messages is your own code, in one file, `bot.py`. This way of starting it works with cantus 0.7.2 and 0.7.3. A later version may do it differently, and this page makes no promise about that.

The script was tried on macOS and Linux against a stand-in for Telegram on the same computer, not against Telegram itself. It was not tried on Windows.
:::

## 0. What you'll need

- A Telegram account (signed in through the app).
- `cantus-agent[serve]` 0.7.2 or later (`uv pip install "cantus-agent[serve]>=0.7.2"`) and `cloudflared`, both installed.
- A computer. The commands on this page are for macOS and Linux; Windows was not tried.

## 1. Register a bot with `@BotFather`

These steps and the call in step 7 follow Telegram's documentation as read on 2026-12-29. They were not tried with a real bot.

1. Search for `@BotFather` in Telegram and tap **Start**.
2. Send `/newbot` and follow the prompts to give your bot a display name and a unique `@username` (it must end in `bot`).
3. `@BotFather` replies with a **bot token** (it looks like `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ_aBC123-Def`). This is your `CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN`. Never share it.
4. Optional but handy: run `/setprivacy` against `@BotFather` and choose **Disable** so the bot receives every message in a group, not only `/command` messages. If the bot is already in a group, remove it and add it again; the change takes effect only then. You can skip this if you only chat one-on-one.

## 2. Make up your own secret_token

You pick this string yourself at `setWebhook` time. From then on, every POST Telegram sends carries it in the `X-Telegram-Bot-Api-Secret-Token` header, and cantus checks that header with a single `hmac.compare_digest` call before accepting the request.

Do this in the terminal that will run the bot:

```bash
export CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN="<bot token from BotFather>"
export CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN="$(openssl rand -hex 32)"
echo "$CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN"
```

`openssl rand -hex 32` gives you a 64-character hex string. Telegram requires the secret_token to be 1–256 characters drawn from `A-Z a-z 0-9 _ -`, so a hex string is perfectly valid.

The last line prints the secret_token. Keep it: steps 5 and 7 need the same value in other terminals, while the bot keeps this one busy. You can copy the bot token from BotFather again. Treat both like passwords and keep them off a projector or a shared screen.

## 3. Write `bot.py`

Make an empty folder and go into it (`cd`) in the terminal that has your secrets. Save this there as `bot.py`. To begin with, you only need to change `answer()`:

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import TelegramWebhookChannel, serve


def answer(text):
    """Your own code: the message goes in, the reply comes out."""
    return f"echo: {text}"


# ---- Copy the rest as it is. ----

# Your secrets come from the variables you set in step 2. Never write them in this file.
settings = Settings(auth_mode="bearer")
telegram = TelegramWebhookChannel()
app = serve(Registry(), channels=[telegram], settings=settings)


async def handle(event):
    message = event.get("message", {})
    if "text" not in message:
        return
    # to_thread() keeps the server going while answer() works.
    reply = await asyncio.to_thread(answer, message["text"])
    await telegram.send({"chat_id": message["chat"]["id"], "text": reply})


async def worker():
    while True:
        try:
            event = telegram.receive()
        except IndexError:  # no message is waiting
            await asyncio.sleep(0.1)
            continue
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
- `worker()` takes the events from the queue, one after another. Telegram sends one event per request. When something goes wrong with one event, it prints the kind of error and goes on with the next.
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

If `cantus tui` is open, press `q` there before you stop or restart the bot. While the bot is down, another program can take its port, and `cantus tui` would send the token to that program. If you forgot, press `q` now, stop the bot if it runs, set a new token with the command above, and start the bot again.

Bearer auth does not apply to `POST /channels/telegram`: that route checks the `X-Telegram-Bot-Api-Secret-Token` header itself. It does protect the server's other routes: `/introspection`, the dashboard and the [documentation routes](../protocols/serve.md#documentation-routes). If you add a route of your own to `app`, give it `dependencies=[Depends(require_auth)]` (`Depends` is from `fastapi`, `require_auth` from `cantus.serve`): the tunnel publishes that route too.

## 5. Self-test with `curl`

Check your side before you involve Telegram. Open a second terminal and set `CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN` there to the same value as in step 2; the bot keeps running in the first one. On a computer that you share, others can see the secret token while the command runs, so skip this step there.

```bash
curl -i -X POST http://127.0.0.1:8765/channels/telegram \
  -H "X-Telegram-Bot-Api-Secret-Token: $CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"update_id":1}'
```

You should get `HTTP/1.1 200 OK` with the body `{"ok":true}`. With a wrong secret token you get `HTTP/1.1 401 Unauthorized` and `{"detail":"Authentication required"}` instead.

The request carries no message on purpose. The bot is running, so it would answer a made-up message for real: it would send Telegram a reply for a chat that does not exist.

## 6. Open a Cloudflare Tunnel

**Read this first.** The tunnel publishes your whole server, and anyone who learns the URL can send requests to it. Telegram proves itself with your `secret_token` header. cantus checks that header before it reads the rest of the request, so it refuses a stranger's message without reading it. Known issue, still there in cantus 0.7.3: without any token, someone who knows the URL may be able to stall the server or make your computer hold a lot of memory. Authentication does not stop this ([details](../protocols/serve.md#fail-fast-on-a-missing-token); not tested through a tunnel). So open the tunnel only while you use it, and close it with Ctrl-C after class.

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

Run it in a terminal of its own; it keeps running, like the bot. `cloudflared` prints a temporary URL like `https://<slug>.trycloudflare.com`. Your public webhook address is `https://<slug>.trycloudflare.com/channels/telegram`. The URL changes each time you open the tunnel, so repeat the next step then.

## 7. Register the webhook URL with Telegram

Telegram has no web console, so call the Bot API directly. The bot and the tunnel keep their terminals busy, so open another one and set both variables of step 2 there to the same values. On a computer that you share, others can see the tokens while these commands run:

```bash
BOT_TOKEN="$CANTUS_SERVE_CHANNEL_TELEGRAM_BOT_TOKEN"
SECRET_TOKEN="$CANTUS_SERVE_CHANNEL_TELEGRAM_SECRET_TOKEN"
WEBHOOK_URL="https://<slug>.trycloudflare.com/channels/telegram"

curl -i -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"${WEBHOOK_URL}\",\"secret_token\":\"${SECRET_TOKEN}\"}"
```

Expect an answer that contains `"ok":true`.

If you run this twice to swap URLs but forget that `setWebhook` overwrites the previous one, you can clear it first with `deleteWebhook`:

```bash
curl "https://api.telegram.org/bot${BOT_TOKEN}/deleteWebhook"
```

## 8. Talk to your bot

Message your bot at `@<your_bot_username>` from the Telegram app. Within a few seconds you should get `echo: <whatever you typed>` back. Then make `answer()` your own, and start the bot again after each change.

The tunnel leads to the port, not to your bot. While the bot is down, another program that takes the port can be reached from the internet, and it gets the messages to your bot and your `secret_token`. So:

- **Other people use this computer too:** close the tunnel before each restart of the bot, and open it again when the bot is ready. The new tunnel has a new URL, so repeat step 7.
- **Only you use this computer:** you may leave the tunnel open if you start the bot again at once. The risk is smaller then, but not gone.
- **The bot does not start again:** close the tunnel. If another program has taken the port, also make a new `secret_token` as in step 2, in the terminal of the bot. When the port is free again, start the bot. Only when it is ready, open the tunnel again and repeat step 7.
- **You stop working:** close the tunnel first, then stop the bot.

To restart less often, let the bot run and open another terminal. Go to the folder of `bot.py` there, activate the same Python environment, and set the variables of steps 2 and 4 to the values they have in the terminal of the bot. Then try your new `answer()` alone, as in step 4.

## 9. Common pitfalls

- **`setWebhook` returns an error about HTTPS or SSL**: Telegram requires HTTPS for webhooks. Cloudflare Tunnel is HTTPS by default, so this usually means you accidentally filled in `http://...`.
- **The bot doesn't respond at all**: check `https://api.telegram.org/bot${BOT_TOKEN}/getWebhookInfo` for `last_error_date` / `last_error_message`. If `last_error_message` mentions `401`, the `secret_token` doesn't match.
- **`One message got no reply: ...`**: the bot goes on, but it does not try this message again. `ChannelSendError` means that Telegram answered the reply with an error: usually the bot token is wrong, the user blocked the bot, or the reply is empty or too long. The self-test does not check the bot token. A name with `Connect` or `Timeout` in it usually means that Telegram, or the model or service that your `answer()` calls, could not be reached or took too long. Any other name is most likely an error in your own code: stop the bot, and in the same terminal call your `answer()` as in step 4, with the text that failed. The line names only the kind of error, because the full text can hold a secret.
- **Your bot token shows up in the log**: Telegram's address contains the token. At log level `INFO` the HTTP library logs that address, and from version 0.7.3 on cantus puts `***` in place of the token. Version 0.7.2 and earlier show it as soon as you switch on `INFO` for the whole program, for example with `logging.basicConfig(level=logging.INFO)`: leave the level at `WARNING` there. Do not share a log at level `DEBUG` from any version. If you shared the token, get a new one from `@BotFather` with `/revoke`.

## Next steps

- Let your own agent write the reply: call it in `answer()`. [Build an agent](../quickstart-agent.md) shows how to make one; that page has a function that is also called `answer`, so rename one of the two. The bot answers one message at a time, so a slow agent makes the next user wait.
- Do not take over the `chat()` of that page as it is. It keeps one memory for everybody, so what one person writes to your bot stands in the prompt for the next person. Without a memory, write `state = agent.run(text)` and return `getattr(state.stream[-1], "answer", "I found no answer.")`. Or keep a memory for each person, in a dict from the person's id to a `ShortTermMemory`: let `handle()` also hand over who wrote, `message["from"]["id"]`.
- Give that agent no Tool that you would not hand to a stranger. Whoever may write to the bot decides what the agent reads, and can try to talk it into using its Tools. So leave out a Tool that reads your own files, deletes something or costs money. Each message also makes your agent call the model, up to eight times. If you pay for the model, set a spending limit in your account at the provider ([how much it can be](../model-providers.md#when-an-answer-is-cut-off)).
- Connect LINE: [LINE cookbook](./line.md).
