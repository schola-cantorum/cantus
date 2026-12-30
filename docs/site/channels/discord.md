# Cookbook: connecting Discord with cantus (echo bot)

This walkthrough takes you from an empty Discord application to a bot that echoes what members write in your server. The bot opens a connection to Discord by itself (the Gateway WebSocket), so you need no tunnel and no public address. It assumes that you have worked through the [desktop quickstart](../quickstart-desktop.md) and that its environment is active in your terminal.

::: warning An interim way
cantus receives the messages, keeps them in a queue and sends your replies. It never decides what to say: handling the messages is your own code, in one file, `bot.py`. This way of starting it works with cantus 0.7.2 and 0.7.3. A later version may do it differently, and this page makes no promise about that.

The script was tried on macOS and Linux against a stand-in for Discord on the same computer, not against Discord itself. It was not tried on Windows.
:::

## 0. What you'll need

- A [Discord Developer Portal](https://discord.com/developers/applications) account (your regular Discord account can sign in).
- A Discord server where you have administrator rights (a fresh server for testing is fine).
- `cantus-agent[serve]` 0.7.2 or later (`uv pip install "cantus-agent[serve]>=0.7.2"`).
- A computer. The commands on this page are for macOS and Linux; Windows was not tried.

## 1. Create an application in the Discord Developer Portal

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), click **New Application**, and give it a name (for example `cantus-echo-bot`).
2. On the application's detail page, note three values:
   - **Application ID** (the **General Information** tab). This becomes `CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID`. It is a **public value**, part of the bot's install link, and not a secret.
   - **Public Key** (a little further down the same page). A 64-character hex string. This becomes `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY`; cantus needs it to start, and uses it to check requests that this walkthrough does not need ([slash commands over HTTP](#_6-slash-commands-and-buttons)).
3. Switch to the **Bot** tab:
   - Click **Reset Token** to obtain the bot token (shown only once). This becomes `CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN`. It is the **real secret** — leaking it lets someone else act as your bot.
   - Under **Privileged Gateway Intents**, enable **MESSAGE CONTENT INTENT**. cantus asks for this intent by default; without it, Discord refuses the connection (`4014`) and the bot never comes online. `GUILDS`, `GUILD_MESSAGES` and `DIRECT_MESSAGES` are non-privileged and enabled by default.
4. Switch to **Installation**:
   - Under **Installation Contexts**, make sure that **Guild Install** is selected.
   - Under **Install Link**, select **Discord Provided Link**.
   - Under **Default Install Settings**, for **Guild Install**, add the scope `bot`. A **Permissions** menu appears; select `View Channels`, `Send Messages` and `Read Message History`.
   - Copy the install link, open it in your browser, select **Add to server**, choose your test server and follow the prompt to its end.

The way through the portal follows [Discord's documentation](https://docs.discord.com/developers/quick-start/getting-started) as read on 2026-12-29. It was not clicked through, so a button may have another name.

## 2. Put the secrets in your shell (**not** in source)

Do this in the terminal that will run the bot:

```bash
export CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN="<bot token from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY="<public key hex string from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID="<application id from step 1>"
```

cantus does **not** read `.env` automatically. Either use `direnv` or `source` your own script.

## 3. Write `bot.py`

Make an empty folder and go into it (`cd`) in the terminal that has your secrets. Save this there as `bot.py`. To begin with, you only need to change `answer()`:

```python
# bot.py
import asyncio

import uvicorn
from cantus import Registry
from cantus.config import Settings
from cantus.serve import DiscordRealtimeChannel, serve


def answer(text):
    """Your own code: the message goes in, the reply comes out."""
    return f"echo: {text}"


# ---- Copy the rest as it is. ----

# Your secrets come from the variables you set in step 2. Never write them in this file.
settings = Settings(auth_mode="bearer")
discord = DiscordRealtimeChannel()
app = serve(Registry(), channels=[discord], settings=settings)


async def handle(event):
    if event.get("t") != "MESSAGE_CREATE":
        return
    message = event["d"]
    # Never answer a bot. Your own bot is one, and it would talk to itself.
    if message["author"].get("bot") or not message["content"]:
        return
    # to_thread() keeps the server going while answer() works.
    reply = await asyncio.to_thread(answer, message["content"])
    await discord.send({"channel_id": message["channel_id"], "data": {"content": reply}})


async def worker():
    while True:
        try:
            event = discord.receive()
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
- `worker()` takes the events from the queue, one after another. Discord sends many kinds of events; only `MESSAGE_CREATE` is a new message. When something goes wrong with one event, it prints the kind of error and goes on with the next.
- `main()` runs the worker and the server together, in one process. That is necessary: the queue is in the memory of the process that runs the server, so a worker in another terminal would never see a message.
- The registry is empty on purpose. The server then publishes no tool, and your own code can call its tools directly.

## 4. Start the bot

The bot brings a small server with it, and that server asks for a token. If this terminal already has `CANTUS_SERVE_BEARER_TOKEN` from the [desktop quickstart](../quickstart-desktop.md#serve-via-cli) (`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` prints `set` when it does), skip the token command below. Otherwise run it in the terminal that will run the bot. It also prints the token, because `cantus tui` in another terminal needs the same value; treat it like a password and keep it off a projector or a shared screen. The PowerShell and cmd forms are in the quickstart:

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

Once it starts, the bot flips from offline to online in your Discord client. cantus prints nothing when that works; if the bot token or the intent is wrong, it prints the close code (see [Common pitfalls](#_7-common-pitfalls)).

The token protects the server's routes, such as `/introspection`, the dashboard and the [documentation routes](../protocols/serve.md#documentation-routes). An echo bot does not need them from outside, so do not open a tunnel for it, and stop the bot when you are not using it.

## 5. Talk to your bot

Say anything in your Discord server. Within a few seconds you should see `echo: <what you typed>` come back. The bot answers in every channel that it can read, and also direct messages. Then make `answer()` your own, and start the bot again after each change.

## 6. Slash commands and buttons

This walkthrough uses ordinary messages only. Discord can send a slash command such as `/ping`, or a click on a button, in one of two ways, and with cantus 0.7.3 at most one of them works:

- **Over HTTP, when the application has an Interactions Endpoint URL:** `send()` cannot answer such a command. cantus at once answers with type 5, "the reply comes later", and puts what Discord sent on the queue without the key `interaction`, which `send()` wants. There is no form of `send()` for the later reply. So leave that field empty in the Developer Portal; you then need no tunnel either.
- **Over the bot's own connection, when that field is empty:** by Discord's documentation the command then arrives as an event of the kind `INTERACTION_CREATE`, and for such an event `send()` has the form that Discord asks for. This was tried against a stand-in for Discord only, and not verified with Discord itself. The `handle()` above skips these events.

If you want commands without all this, let `answer()` look for a text such as `!ping`.

## 7. Common pitfalls

- **The `content` of a MESSAGE_CREATE event is an empty string**: a message with only an attachment has no text. If ordinary text messages are empty too, you probably pass your own `intents` without `MESSAGE_CONTENT`. Leave `intents` out to use the default, and enable MESSAGE CONTENT INTENT on the **Bot** tab of the Developer Portal.
- **`One message got no reply: ...`**: the bot goes on, but it does not try this message again. `ChannelSendError` means that Discord answered the reply with an error: usually the bot lacks `Send Messages` in that channel (invite it again, or add the permission in the channel settings), the bot token is no longer valid, or the reply is empty or too long. A name with `Connect` or `Timeout` in it usually means that Discord, or the model or service that your `answer()` calls, could not be reached or took too long. `ValueError` can mean that the bot token has an invisible line break or space at its end, or a character that is not ASCII: set it again. Any other name is most likely an error in your own code: stop the bot, and in the same terminal call your `answer()` as in step 4, with the text that failed. The line names only the kind of error, because the full text can hold a secret.
- **The bot stays offline and the log says `Discord bot stopped`**: cantus stopped connecting; the rest of it keeps running. `4004` means that the bot token is wrong, or that a line break or a space was copied with it; if so, set the token again without that extra character. Discord shows a token only once, so if that is not the cause, press **Reset Token** on the **Bot** tab and use the new one, also in any other program that uses the old one. `4014` means that an intent your bot asks for is not enabled on that tab; by default that is MESSAGE CONTENT INTENT. Fix the cause, then restart cantus. If the line says that Discord refused the login 10 times in a row, make sure that no other program uses this bot token, wait about ten minutes, then restart cantus once. Do not restart over and over: Discord resets the bot token after 1000 IDENTIFY calls (the bot's login request) in 24 hours, and cantus does not know about logins from earlier starts.
- **The log keeps saying `there is no session to continue, so the bot logs in again`**: now and then this is normal, and the bot can be offline for one to two minutes. If it goes on, check whether another program uses the same bot token, and stop one of the two: their logins add up towards the 1000. If you cannot find one, treat the token as leaked: press **Reset Token**, put the new token in place and restart cantus.
- **You run cantus 0.7.1 or earlier, and the log repeats `Discord Gateway unexpected error: received 4004` or `received 4014`**: the causes are the ones above, but these versions do not stop. They retry both about once a minute, so stop cantus yourself and upgrade to the newest version; Discord's documentation does not say whether calls with a wrong token count towards the 1000. They also count from the start, whether or not the bot connected in between: after the 10th `IDENTIFY rejected`, or without any message after the 1025th lost or failed connection, the bot stays offline until you restart cantus. Stopping on `4004` and `4014`, and both lines quoted in the two points above, come with version 0.7.2.
- **The log keeps saying `Discord sent an event larger than 16 MiB`**: one event is too large for cantus to receive. The bot keeps reconnecting, and as long as the line keeps coming back it misses events. The cause is not in your code, and cantus has no setting for this limit. The line comes with version 0.7.2. cantus 0.7.1 and earlier versions have a lower limit. Above it they keep reconnecting in the same way, but their log repeats `Discord Gateway unexpected error: sent 1009`; upgrade to 0.7.2 or later. If the line about a missing session appears as well, this can be its cause; check this before you reset the token.
- **The log keeps saying `Discord Gateway: the proxy settings cannot be used; check WSS_PROXY, SOCKS_PROXY and HTTPS_PROXY, also in lower case, and the proxy settings of the system. The bot tries again.`**: the bot stays offline until the setting is right. The address of the proxy begins with its kind, mostly `http://`, and holds a user name and a password, or neither. After the password come an `@` and the host; a `/`, `?` or `#` in the password is written as `%2F`, `%3F` or `%23`. A SOCKS proxy, such as `socks5://`, needs the package `python-socks`: `pip install "python-socks[asyncio]"`. If Discord can be reached without the proxy, add `gateway.discord.gg` to `NO_PROXY` and to `no_proxy`, because only one of the two counts. Then restart cantus. Version 0.7.2 and earlier have no such line, and can log the address of the proxy with the password.
- **The log says `Discord Gateway unexpected error: ...` now and then**: a connection failed or broke, and the bot connects again by itself. From version 0.7.3 on, the line names the kind of error and its numbers, for example `ConnectionRefusedError (errno 61)` or `InvalidProxyStatus (HTTP 407)`, and for a certificate the reason. It leaves out the rest, because that can hold the password of a proxy. `HTTP 407` means that the proxy asks for a user name and a password, or refuses yours; `SSLCertVerificationError` means that a certificate was not accepted, often because a school or company network reads the traffic. If the line keeps coming back, check your network.
- **You accidentally committed the token**: go to the **Bot** tab of the Developer Portal and **Reset Token** right away; the old one is invalidated immediately. The public key and the application ID are no secrets.

## Next steps

- Let your own agent write the reply: call it in `answer()`. [Build an agent](../quickstart-agent.md) shows how to make one; that page has a function that is also called `answer`, so rename one of the two. The bot answers one message at a time, so a slow agent makes the next user wait.
- Do not take over the `chat()` of that page as it is. It keeps one memory for everybody, so what one person writes to your bot stands in the prompt for the next person. Without a memory, write `state = agent.run(text)` and return `getattr(state.stream[-1], "answer", "I found no answer.")`. Or keep a memory for each person, in a dict from the person's id to a `ShortTermMemory`: let `handle()` also hand over who wrote, `message["author"]["id"]`.
- Give that agent no Tool that you would not hand to a stranger. Whoever may write to the bot decides what the agent reads, and can try to talk it into using its Tools. So leave out a Tool that reads your own files, deletes something or costs money. Each message also makes your agent call the model, up to eight times. If you pay for the model, set a spending limit in your account at the provider ([how much it can be](../model-providers.md#when-an-answer-is-cut-off)).
- Connect LINE or Telegram: see the [LINE cookbook](./line.md) and [Telegram](./telegram.md).
