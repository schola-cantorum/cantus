# Cookbook: connect cantus to the LINE Messaging API (echo bot)

This walkthrough takes you from zero to a LINE official account wired into `cantus serve`, running an echo bot: a student sends a message, the bot sends one back. Every command assumes you have already worked through the "Serve via CLI" and "Expose via Cloudflare Tunnel" sections of [`docs/quickstart-desktop.md`](../quickstart-desktop.md).

## 0. What you'll need

- A [LINE Developers Console](https://developers.line.biz/console/) account (sign in with the LINE app).
- `cantus-agent[serve]` 0.7.1 or later (`uv pip install "cantus-agent[serve]>=0.7.1"`) and `cloudflared`, both installed.
- A laptop. The OS doesn't matter.

## 1. Create a Messaging API channel in the LINE Developers Console

1. Open the LINE Developers Console and create a new Provider (or reuse one you already have).
2. Under that Provider, choose **Create a new channel** and pick **Messaging API**.
3. Fill in the basics (channel name, icon, category) and submit. You'll land on the channel's detail page.
4. Open the **Messaging API** tab and note two tokens:
   - **Channel secret** (on the **Basic settings** tab) — this becomes `CANTUS_SERVE_CHANNEL_LINE_SECRET`.
   - **Channel access token (long-lived)** — issue one near the bottom of the **Messaging API** tab. This becomes `CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN`.

Both tokens are plain strings. Do **not** paste them into chat messages, commits, or issues.

## 2. Write `mytools/app.py`

Keep the channel object and the registry as module-level variables. The cantus CLI resolves the `--channels` argument by dotted path, so they have to be importable:

```python
# mytools/app.py
from cantus import Registry, tool
from cantus.serve import LineWebhookChannel

@tool
def echo(text: str) -> str:
    """Echo back whatever the user said."""
    return text

registry = Registry(tools=[echo])

# Channel secrets come from CANTUS_SERVE_CHANNEL_LINE_SECRET and
# CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN env vars (no constructor args).
line_channel = LineWebhookChannel()
```

## 3. Put the secrets in your shell (do **not** write them into source)

```bash
export CANTUS_SERVE_CHANNEL_LINE_SECRET="<channel secret from step 1>"
export CANTUS_SERVE_CHANNEL_LINE_ACCESS_TOKEN="<channel access token from step 1>"
```

If you prefer a `.env` file, add it to `.gitignore`. cantus itself does **not** read `.env` automatically, so you'll need `direnv` or a manual `source`.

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
  --channels mytools.app:line_channel
```

After the CLI parses your arguments, it pushes `line_channel` onto `app.state.channels`. `serve()` then calls `mount(app)` on it, which registers the `POST /channels/line` route. The FastAPI lifespan opens an app-scoped `httpx.AsyncClient` for outbound replies. `Ctrl-C` shuts everything down cleanly.

Bearer auth does not apply to `POST /channels/line`: that route is mounted without the auth dependency and checks LINE's `X-Line-Signature` itself. It does protect `/tools`, `/introspection` and the dashboard routes.

## 5. Expose a public URL with Cloudflare Tunnel

Open a second shell:

```bash
cloudflared tunnel --url http://127.0.0.1:8765
```

`cloudflared` prints a temporary URL like `https://<slug>.trycloudflare.com`. Copy it. Your public webhook entry point is `https://<slug>.trycloudflare.com/channels/line`.

**Security note.** The tunnel publishes the whole port, not only the webhook route. Keep `--auth-mode bearer` on the server: bearer auth is what protects your tools. Auth does not stop every known problem: without the token, someone who knows the URL may still be able to stall the server or make it hold a lot of memory (not tested through a tunnel), so close the tunnel when you are done with it ([details](../protocols/serve.md#fail-fast-on-a-missing-token)). With `auth_mode=none` and no opt-out, the server does answer requests that arrive through Cloudflare Tunnel with `403` ([local and remote requests](../protocols/serve.md#local-and-remote-requests)), but that is a safety net, not a reason to leave auth off. The channel's own route under `/channels/` stays reachable either way, guarded by the platform's own signature. With bearer auth on, `/docs`, `/openapi.json` and `/redoc`, which list every tool, need the token too: a request without it gets `401`, locally or through the tunnel; [`cantus.serve` core](../protocols/serve.md#documentation-routes) shows how to read them with `curl` and how to switch them off.

## 6. Set the webhook URL back in the LINE Developers Console

On the channel's **Messaging API** tab:

1. Paste `https://<slug>.trycloudflare.com/channels/line` into **Webhook URL**.
2. Click **Update**, then **Verify**. LINE sends an empty verification event.
   - When cantus sees a correct `X-Line-Signature` it returns 200; when the header is missing or doesn't match it returns 401 with `{"detail": "Authentication required"}`. A passing Verify means your secret is correct.
3. Toggle **Use webhook** to ON.
4. Further down the same page, turn off **Auto-reply messages** and **Greeting messages**. Otherwise LINE replies on your bot's behalf and overrides your echo logic.
5. Add the channel as a friend from your phone (the QR code is near the bottom of the **Messaging API** tab).

## 7. Run the echo loop

cantus pushes each incoming webhook payload onto `line_channel`'s internal queue. One payload can carry several events, so `receive()` hands you the whole envelope and your loop walks the `events` array. You supply the worker loop that drains the queue. Here's a minimal version:

```python
# scripts/worker.py
import asyncio
from mytools.app import line_channel, registry

async def main():
    while True:
        try:
            event_envelope = line_channel.receive()
        except IndexError:
            await asyncio.sleep(0.1)
            continue
        for ev in event_envelope.get("events", []):
            if ev.get("type") != "message" or ev["message"].get("type") != "text":
                continue
            reply_token = ev["replyToken"]
            user_text = ev["message"]["text"]
            await line_channel.send(
                {
                    "replyToken": reply_token,
                    "messages": [{"type": "text", "text": f"echo: {user_text}"}],
                }
            )

if __name__ == "__main__":
    asyncio.run(main())
```

Run it in a third shell:

```bash
python scripts/worker.py
```

Message the bot from the LINE app on your phone and within a few seconds you'll see `echo: <whatever you typed>` come back.

## 8. Self-test with curl (no phone needed)

To confirm the `cantus serve` side works without depending on LINE, poke the webhook directly with `curl`:

```bash
SECRET="$CANTUS_SERVE_CHANNEL_LINE_SECRET"
BODY='{"events":[{"type":"message","replyToken":"fake-token","message":{"type":"text","text":"hi"}}],"destination":"U-test"}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "$SECRET" -binary | base64)

curl -i -X POST http://127.0.0.1:8765/channels/line \
  -H "X-Line-Signature: $SIG" \
  -H "Content-Type: application/json" \
  -d "$BODY"
```

You should get `HTTP/1.1 200 OK` with the body `{"ok":true}`. Corrupt `SIG` and you'll get `HTTP/1.1 401 Unauthorized` with `{"detail":"Authentication required"}` instead.

## 9. Common pitfalls

- **Verify fails in the LINE Console**: 90% of the time `CANTUS_SERVE_CHANNEL_LINE_SECRET` doesn't match the channel secret. The other 10% is a Cloudflare Tunnel that hasn't come up yet.
- **The bot is friended but doesn't respond**: first check that the worker loop is running, then check that Auto-reply and Greeting are both off in the LINE Console.
- **`ChannelSendError: line send failed: HTTP 400 Invalid reply token`**: a reply token is valid for only about 30 seconds. If your loop sleeps too long it expires. Reply as soon as the event arrives.
- **You committed a token by accident**: go to the LINE Developers Console and **Issue a new channel access token** right away, which revokes the old one. A channel secret can't be reissued on its own; you have to rebuild the whole channel.

## Next steps

- Wrap the worker loop in an Agent or Workflow so the LLM decides how to reply.
- Connect a Telegram bot: see [Telegram](./telegram.md).
