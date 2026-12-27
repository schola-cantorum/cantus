# Cookbook: connecting Discord with cantus (echo bot + slash command)

This walkthrough takes you from an empty Discord application to a working `cantus serve` deployment that runs an echo bot (a member types in a server, the bot replies) plus a `/ping` slash command. Discord carries one extra layer of complexity compared with LINE or Telegram: cantus needs both a **Gateway WebSocket** (a long-lived connection that streams events in) and an **Interactions HTTP** endpoint (Ed25519-signature verification for slash-command and button callbacks). Every command below assumes you have already worked through the "Serve via CLI" and "Expose via Cloudflare Tunnel" sections of [`docs/quickstart-desktop.md`](../quickstart-desktop.md).

## 0. What you'll need

- A [Discord Developer Portal](https://discord.com/developers/applications) account (your regular Discord account can sign in).
- A Discord server where you have administrator rights (a fresh server for testing is fine).
- `cantus-agent[serve]` 0.7.2 or later (`uv pip install "cantus-agent[serve]>=0.7.2"`) and `cloudflared`, both installed.
- A laptop on any OS. Both `pynacl` and `websockets` ship prebuilt wheels for Linux x86_64, macOS arm64 + x86_64, and Windows AMD64.

## 1. Create an application in the Discord Developer Portal

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), click **New Application**, and give it a name (for example `cantus-echo-bot`).
2. On the application's detail page, note three values:
   - **Application ID** (the **General Information** tab). This becomes `CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID`. It is a **public value** that appears in the OAuth invite URL, so it is not a secret.
   - **Public Key** (a little further down the same page). A 64-character hex string. This becomes `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY`; cantus uses it to verify the Ed25519 signature that Discord attaches to requests sent to `/channels/discord/interactions`.
3. Switch to the **Bot** tab:
   - Click **Reset Token** to obtain the bot token (shown only once; it disappears on refresh). This becomes `CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN`. It is the **real secret** — leaking it lets someone else act as your bot.
   - Under **Privileged Gateway Intents**, enable **MESSAGE CONTENT INTENT**. cantus asks for this intent by default; without it, Discord refuses the connection (`4014`) and the bot never comes online. `GUILDS` and `GUILD_MESSAGES` are non-privileged and enabled by default.
4. Switch to **OAuth2** → **URL Generator**:
   - Under **Scopes**, check `bot` and `applications.commands`.
   - Under **Bot Permissions**, check `Send Messages`, `Read Message History`, and `Use Slash Commands`.
   - Copy the generated URL, paste it into your browser, and use it to add the bot to your test server.

## 2. Write `mytools/app.py`

```python
# mytools/app.py
from cantus import Registry, tool
from cantus.serve import DiscordRealtimeChannel

@tool
def echo(text: str) -> str:
    """Echo back whatever the user said."""
    return text

registry = Registry(tools=[echo])

# All three secrets come from the CANTUS_SERVE_CHANNEL_DISCORD_* env vars.
# (The constructor also accepts them as arguments, but never put secrets in source.)
discord_channel = DiscordRealtimeChannel()
```

## 3. Put the secrets in your shell (**not** in source)

```bash
export CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN="<bot token from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY="<public key hex string from step 1>"
export CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID="<application id from step 1>"
```

cantus does **not** read `.env` automatically. Either use `direnv` or `source` your own script.

## 4. Start cantus serve

Turn on bearer auth so that the tunnel in the next step does not publish your tools. If the shell that will run the server already has `CANTUS_SERVE_BEARER_TOKEN` from the [desktop quickstart](../quickstart-desktop.md#serve-via-cli) (`echo "${CANTUS_SERVE_BEARER_TOKEN:+set}"` prints `set` when it does), skip the token command below. Otherwise run it in that shell. It also prints the token, because `cantus tui` in another shell needs the same value; treat it like a password and keep it off a projector or a shared screen. The PowerShell and cmd forms are in the quickstart:

```bash
export CANTUS_SERVE_BEARER_TOKEN="$(python -c "import secrets; print(secrets.token_urlsafe(32))")"
echo "$CANTUS_SERVE_BEARER_TOKEN"
```

Start the server from the folder that holds `mytools/`. As in the quickstart, `PYTHONPATH=.` lets `--registry-import` find that folder, because the `cantus` command does not add the current directory by itself:

```bash
export PYTHONPATH=.
cantus serve \
  --host 127.0.0.1 \
  --port 8765 \
  --auth-mode bearer \
  --registry-import mytools.app:registry \
  --channels mytools.app:discord_channel
```

Once it starts, the bot flips from offline to online in your Discord client. cantus prints nothing when that works; if the bot token or the intent is wrong, it prints the close code (see [Common pitfalls](#_9-common-pitfalls)). The FastAPI lifespan wraps `discord_channel.connect()` in an `asyncio.create_task` that runs in the background; `Ctrl-C` triggers the lifespan shutdown, cantus calls `discord_channel.disconnect()` to close cleanly (close code 1000), and the bot goes back to offline.

Bearer auth does not apply to `POST /channels/discord/interactions`: that route is mounted without the auth dependency and checks Discord's Ed25519 signature itself. It does protect `/tools`, `/introspection` and the dashboard routes.

## 5. Expose the interactions URL with Cloudflare Tunnel

Slash-command and button events are pushed to cantus by Discord over HTTP, so you also need a public URL:

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

Your public interactions entry point is `https://<slug>.trycloudflare.com/channels/discord/interactions`.

**Security note.** The tunnel publishes the whole port, not only the webhook route. Keep `--auth-mode bearer` on the server: bearer auth is what protects your tools. Auth does not stop every known problem: without the token, someone who knows the URL may still be able to stall the server or make it hold a lot of memory (not tested through a tunnel), so close the tunnel when you are done with it ([details](../protocols/serve.md#fail-fast-on-a-missing-token)). With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` ([local and remote requests](../protocols/serve.md#local-and-remote-requests)), but that is a safety net, not a reason to leave auth off. The channel's own route under `/channels/` stays reachable either way, guarded by the platform's own signature. With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off.

## 6. Set the Interactions Endpoint URL in the Developer Portal

On the application's **General Information** tab:

1. Paste `https://<slug>.trycloudflare.com/channels/discord/interactions` into **Interactions Endpoint URL**.
2. Click **Save Changes**. Discord immediately sends a type=1 Ping interaction to validate the URL:
   - With a correct `X-Signature-Ed25519` and `X-Signature-Timestamp`, cantus replies `{"type":1}` (PONG) and the URL passes.
   - On a signature mismatch, cantus returns `401 {"detail":"Authentication required"}` and the Discord Console shows "validation failed". Almost every validation failure here is a pasted public key that doesn't match the application's, not a cantus bug — re-copy the Public Key from **General Information** before you suspect anything else.

## 7. Register a slash command by hand (cantus does not register it for you)

cantus deliberately does **not** call `PUT /applications/{id}/commands` on your behalf (the same discipline as the "we don't register your webhook URL" note in the LINE and Telegram cookbooks: the secret always stays in your hands). Register a `/ping` command yourself with `curl`:

```bash
APP_ID="$CANTUS_SERVE_CHANNEL_DISCORD_APPLICATION_ID"
BOT="$CANTUS_SERVE_CHANNEL_DISCORD_BOT_TOKEN"

curl -X POST "https://discord.com/api/v10/applications/$APP_ID/commands" \
  -H "Authorization: Bot $BOT" \
  -H "Content-Type: application/json" \
  -d '{"name":"ping","description":"Reply with pong","type":1}'
```

On a computer that you share, others can see the bot token while this command runs. Put the whole `Authorization` header, with the token itself and not `$BOT`, in a file only you can read and pass it with `-H @file` instead.

A few seconds later, type `/` in your test server and you'll see `/ping`.

## 8. Run the echo + ping loop

The Discord events cantus receives are pushed onto an internal queue inside `discord_channel`. Write a worker loop:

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

        # Two inbound paths: (a) a MESSAGE_CREATE pushed in by the Gateway;
        # (b) a slash command pushed in over the interactions HTTP endpoint.
        # Tell them apart by dict shape.
        if "interaction" in event:
            # Slash-command callback. Reply with type=4 (CHANNEL_MESSAGE_WITH_SOURCE).
            cmd = event["interaction"].get("data", {}).get("name")
            if cmd == "ping":
                await discord_channel.send({
                    "interaction": event["interaction"],
                    "data": {"type": 4, "data": {"content": "pong"}},
                })
        elif event.get("t") == "MESSAGE_CREATE":
            # Gateway MESSAGE_CREATE. Echo it back (skip the bot's own
            # messages to avoid an infinite loop).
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

In a third shell, run:

```bash
python scripts/worker.py
```

Say anything in your Discord server and you'll see `echo: <what you typed>` come back. Type `/ping` and you'll see `pong`.

## 9. Common pitfalls

- **The `content` of a MESSAGE_CREATE event is an empty string**: a message with only an attachment has no text. If ordinary text messages are empty too, you probably pass your own `intents` without `MESSAGE_CONTENT`. Leave `intents` out to use the default, and enable MESSAGE CONTENT INTENT on the **Bot** tab of the Developer Portal.
- **The Discord Console shows "validation failed"**: check the public key first — `CANTUS_SERVE_CHANNEL_DISCORD_PUBLIC_KEY` is usually short a character or is actually the client secret. If the key is right, the Cloudflare Tunnel probably isn't up yet.
- **`ChannelSendError: discord send failed: HTTP 403 Missing Permissions`**: the bot lacks `Send Messages` in that channel. Re-invite via OAuth, or add the permission in the channel settings.
- **`ChannelSendError: discord send failed: HTTP 401 Unauthorized`**: the bot token is invalid (you reset it but didn't update the env var).
- **The bot stays offline and the log says `Discord bot stopped`**: cantus stopped connecting; the rest of it keeps running. `4004` means that the bot token is wrong: Discord shows a token only once, so press **Reset Token** on the **Bot** tab and use the new one, also in any other program that uses the old one. `4014` means that an intent your bot asks for is not enabled on that tab; by default that is MESSAGE CONTENT INTENT. Fix the cause, then restart cantus. If the line says that Discord refused the login 10 times in a row, make sure that no other program uses this bot token, wait about ten minutes, then restart cantus once. Do not restart over and over: Discord resets the bot token after 1000 IDENTIFY calls (the bot's login request) in 24 hours, and cantus does not know about logins from earlier starts.
- **The log keeps saying `there is no session to continue, so the bot logs in again`**: now and then this is normal, and the bot can be offline for one to two minutes. If it goes on, check whether another program uses the same bot token, and stop one of the two: their logins add up towards the 1000. If you cannot find one, treat the token as leaked: press **Reset Token**, put the new token in place and restart cantus.
- **You run cantus 0.7.1 or earlier, and the log repeats `Discord Gateway unexpected error: received 4004` or `received 4014`**: the causes are the ones above, but these versions do not stop. They retry both about once a minute, so stop cantus yourself and upgrade to 0.7.2; Discord's documentation does not say whether calls with a wrong token count towards the 1000. They also count from the start, whether or not the bot connected in between: after the 10th `IDENTIFY rejected`, or without any message after the 1025th lost or failed connection, the bot stays offline until you restart cantus. Stopping on `4004` and `4014`, and both lines quoted in the two points above, come with version 0.7.2.
- **The log keeps saying `Discord sent an event larger than 16 MiB`**: one event is too large for cantus to receive. The bot keeps reconnecting, and as long as the line keeps coming back it misses events. The cause is not in your code, and cantus has no setting for this limit. The line comes with version 0.7.2. cantus 0.7.1 and earlier versions have a lower limit. Above it they keep reconnecting in the same way, but their log repeats `Discord Gateway unexpected error: sent 1009`; upgrade to 0.7.2 or later. If the line about a missing session appears as well, this can be its cause; check this before you reset the token.
- **You accidentally committed the token**: go to the **Bot** tab of the Developer Portal and **Reset Token** right away; the old one is invalidated immediately. The public key can't be reset on its own — you'd have to recreate the application.

## Next steps

- Fold the worker loop into your Agent or Workflow so the LLM decides what to reply.
- Add more slash commands: copy the `curl` from step 7 and change `name` / `description` / `options`.
- Add components (buttons, select menus): add a `components` array to the `data` payload you `send` back. Discord pushes the user's click back as a type=3 interaction, which travels the same path as a slash command.
- Deploy for real: replace the Cloudflare Tunnel with a named tunnel that has a fixed hostname, or front cantus with your own reverse proxy. Keep `--auth-mode bearer` on either way: the server may not recognise requests through your own proxy as remote ([local and remote requests](../protocols/serve.md#local-and-remote-requests)). Before you leave it reachable for long, read about the [known problems that auth does not stop](../protocols/serve.md#fail-fast-on-a-missing-token). Manage the bot token and public key with your platform's secrets manager.
