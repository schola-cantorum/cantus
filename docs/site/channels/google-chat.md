# Cookbook: Connect cantus to Google Chat (over Cloud Pub/Sub, no public HTTPS)

::: warning With cantus 0.7.2 this bot can listen, but it cannot reply
- **Works in the code:** cantus pulls messages from Cloud Pub/Sub and puts them in the channel's queue, where your own code in the same process can read them with `receive()`.
- **Does not work:** `send()` always stops with an error, so the bot cannot reply in the space ([details](#_8-manual-smoke-test-say-something-in-the-chat-space)). If your bot has to reply, use [LINE](./line.md), [Telegram](./telegram.md) or [Discord](./discord.md) for now.
- **Your part:** handling the messages is your own code; cantus never answers by itself. How you start such code next to `cantus serve` is not settled yet, and this page makes no promise about it. For now see `bot.py` on the [LINE page](./line.md) for a way that puts both in one process.
- **Not verified:** the steps on this page in Google Cloud and Google Chat were not run against Google itself.
:::

This walkthrough takes a Google Chat app from zero to the point where `cantus serve` receives what a member says in a space. Google Chat asks for more GCP setup than LINE, Telegram, or Discord. Because cantus pulls from Cloud Pub/Sub, your laptop never needs a public HTTPS endpoint, so there is no Cloudflare Tunnel to run. A service account with Pub/Sub Subscriber access is enough.

> Design tradeoff: Google Chat also offers an HTTPS webhook mode with RS256 JWT signing, but cantus does not support that path. RS256 plus JWKS public-key rotation would pull `pyjwt` and `cryptography` into `cantus-agent[serve]`, and it would still need a public endpoint. Pub/Sub pull authenticates with an IAM service account, which fits the student scenario (a laptop behind NAT) cleanly.

## 0. What you'll need

- A [Google Cloud](https://console.cloud.google.com/) account (Google Workspace or a regular Gmail account both work).
- A [Google Chat space](https://chat.google.com/) you can administer, to use as the test target.
- `cantus-agent[serve]` 0.7.1 or later installed (`pip install "cantus-agent[serve]>=0.7.1"`, or in a uv environment `uv pip install "cantus-agent[serve]>=0.7.1"`).
- A laptop on any OS. `google-cloud-pubsub` and its transitive dependency `grpcio` ship prebuilt wheels for Linux x86_64, macOS arm64 and x86_64, and Windows AMD64.
- **No** `cloudflared`, `ngrok`, or any tunnel.

## 1. Create a GCP project and enable APIs in the Google Cloud Console

1. Open the [Google Cloud Console](https://console.cloud.google.com/), then **Select a project** -> **New Project**. Give it a name, for example `cantus-chatbot`.
2. In that project, go to **APIs & Services** -> **Library** and enable these APIs:
   - **Google Chat API**
   - **Cloud Pub/Sub API**
   - **Google Workspace Events API**
3. Note the **Project ID** (the string-form ID, not the Project Number), for example `cantus-chatbot-2026`.

## 2. Create a service account and download its JSON key

1. Go to **IAM & Admin** -> **Service Accounts** -> **Create Service Account**. Give it a name, for example `cantus-chatbot-sa`.
2. Grant it the role:
   - **Pub/Sub Subscriber** (to read the Pub/Sub topic)
3. On the service account detail page, open the **Keys** tab -> **Add Key** -> **Create new key** -> **JSON** -> download.
4. Put the downloaded JSON file somewhere safe on your machine (**do not commit it to git**), for example `~/.cantus/sa.json`, and run `chmod 600 ~/.cantus/sa.json`.
5. In the [Google Chat admin / API console](https://developers.google.com/workspace/chat/configure-app), add this service account's email as the Chat app's service account.

## 3. Create a Pub/Sub topic and subscription

```bash
gcloud config set project YOUR_PROJECT_ID
gcloud pubsub topics create cantus-chat-events
gcloud pubsub subscriptions create cantus-chat-sub --topic=cantus-chat-events
```

Two strings you'll use later:
- **Topic**: `projects/YOUR_PROJECT_ID/topics/cantus-chat-events`
- **Subscription**: `projects/YOUR_PROJECT_ID/subscriptions/cantus-chat-sub`

Let the Chat-events publisher (an internal Google service account) publish to your topic:

```bash
gcloud pubsub topics add-iam-policy-binding cantus-chat-events \
  --member='serviceAccount:chat-api-push@system.gserviceaccount.com' \
  --role='roles/pubsub.publisher'
```

## 4. Subscribe to Chat events through the Google Workspace Events API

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

`YOUR_SPACE_ID` comes from the URL of the Chat space you want the bot to listen to (for example the `AAAA...` part in `https://chat.google.com/room/AAAA...`).

## 5. Write `mytools/app.py`

```python
# mytools/app.py
from cantus import Registry, tool
from cantus.serve import GoogleChatPubSubChannel

@tool
def echo(text: str) -> str:
    """Echo back whatever the user said."""
    return text

registry = Registry(tools=[echo])

# All three values come from CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_* env vars.
# (The constructor accepts them directly too, but keep the SA path out of
# source code so different deployments don't get crossed.)
google_chat_channel = GoogleChatPubSubChannel()
```

## 6. Put the SA path and subscription details in your shell

```bash
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_CREDENTIALS_PATH=$HOME/.cantus/sa.json
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_SUBSCRIPTION=projects/YOUR_PROJECT_ID/subscriptions/cantus-chat-sub
export CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_SPACE=spaces/YOUR_SPACE_ID
```

> **Not secrets**: `CREDENTIALS_PATH` is just a file path, and `SUBSCRIPTION` and `SPACE` are public Google identifiers. **The real secret is the contents of the SA JSON file.** Keep that file out of git and protect read access with `chmod 600`.

## 7. Run `cantus serve`

Start the server from the folder that holds `mytools/`. As in the [desktop quickstart](../quickstart-desktop.md#serve-via-cli), `PYTHONPATH=.` lets `--registry-import` find that folder, because the `cantus` command does not add the current directory by itself:

```bash
export PYTHONPATH=.
cantus serve \
  --registry-import mytools.app:registry \
  --channels mytools.app:google_chat_channel
```

cantus prints no line of its own when the connection to Pub/Sub works.

## 8. Manual smoke test: say something in the Chat space

Go to your Google Chat space and say `hello`. cantus should:

1. Pull a `google.workspace.chat.message.v1.created` event from Pub/Sub.
2. Put the event on the channel's queue, in the memory of the `cantus serve` process. Only code in that process can `receive()` it: a worker in another terminal never sees it.

There is no reply. `send()` stops with `RuntimeError: GoogleChatPubSubChannel.send requires an app-scoped http_client`, also in the server's own process, because `serve()` does not connect this channel to its HTTP client. This needs a change in cantus.

cantus prints nothing when an event arrives, and `cantus tui` cannot show the depth of this channel's queue. To see that messages reach Pub/Sub at all, stop `cantus serve` and use the first command below.

If no events arrive, check in order:
- `gcloud pubsub subscriptions pull cantus-chat-sub --auto-ack --limit=10` to see whether the Pub/Sub subscription actually has messages. If not, the Workspace Events API subscription may have failed.
- Whether the SA has `roles/pubsub.subscriber` on that subscription.
- Whether the credentials and the subscription are right: cantus prints no line for a failed connection. The channel's `last_error` holds the most recent failure; after 10 consecutive failures the channel stops reconnecting, but the rest of the server keeps running — the channel gives up without crashing the lifespan. `last_error` can hold the password from the address of a proxy, so read it before you share it.
- Whether the log says `Google Chat: the proxy settings cannot be used, so the connection is made without a proxy; check grpc_proxy, https_proxy and http_proxy: the address begins with http://`. The connection that receives events reads only these three names, in lower case, and takes the first one that is set; `no_proxy` lists what is reached directly. It needs an address that begins with `http://`, with an `@` and the host after the password and a port that is a number; a `/`, `?` or `#` in the password is written as `%2F`, `%3F` or `%23`, and no `?` or `#` may follow the port; a proxy with `https://` or `socks5://` cannot be used here. Without a proxy the connection fails where the network does not allow it. The line comes from version 0.7.3 on; version 0.7.2 and earlier can print the address of the proxy, with the password.

## 9. Shutdown

`Ctrl+C` stops `cantus serve`. The lifespan then:
1. Calls `channel.disconnect()` to cancel the Pub/Sub pull.
2. Closes the app-scoped `httpx.AsyncClient`.

Clean up the Pub/Sub resources (optional):

```bash
gcloud pubsub subscriptions delete cantus-chat-sub
gcloud pubsub topics delete cantus-chat-events
```

## Security notes

- **Never commit the SA JSON file.** Add patterns like `*sa.json` and `*service-account*.json` to `.gitignore`.
- For production, replace the static SA key with [Workload Identity Federation](https://cloud.google.com/iam/docs/workload-identity-federation) to avoid the risk of leaking long-lived keys.
- When `CANTUS_SERVE_CHANNEL_GOOGLE_CHAT_CREDENTIALS_PATH` is unset, cantus falls back to `GOOGLE_APPLICATION_CREDENTIALS` (Google's standard ADC variable). So if neither is set, the channel fails fast at construction time with a fixed error string that does not echo any input value.
- `cantus serve --auth-mode bearer` or `--auth-mode api-key` adds auth to the tool HTTP endpoints (`/tools`). Channel inbound traffic goes over Pub/Sub pull, so there is no HTTP route to protect there.
