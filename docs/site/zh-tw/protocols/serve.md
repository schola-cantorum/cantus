# `cantus.serve` core

`cantus.serve` 是 cantus 的 HTTP 入口。它接手你先前已經組好的 tool registry，把它原封不動地用 HTTP/JSON expose 出去。你只要呼叫 `serve(registry)`，就會拿回一個設定好的 FastAPI app，可以直接交給 uvicorn（或任何 ASGI server）跑起來。

本頁依序說明：

- [quick start](#quick-start) 與[設定](#configuration)；
- [Authentication](#authentication)，以及請求抵達路由之前的檢查：[本機或遠端](#local-and-remote-requests)、[`Host`](#host-check)、[`Origin`](#origin-check)，tool 呼叫還有[只收 JSON](#json-only)。宣告在 `/channels/` 底下的路由完全不做這些檢查；
- 不必啟動伺服器就能[測試你的伺服器](#testing-your-server)；
- 唯讀的 [dashboard](#dashboard-endpoints) 與 [introspection](#introspection-endpoints) endpoint；
- [Channel Protocol](#channel-protocol) 與它的 in-process stub `LocalMockReceiver`。

> 一個 opt-in 的 auth gate，以及 `SecretStr` token 載入機制，都寫在下方的 [Authentication](#authentication) 段落。真正的 channel 實作（LINE / Telegram / Discord / Google Chat）屬於 channel-gateway 的一部分，接線細節請看各自的 cookbook（[`../channels/line.md`](../channels/line.md)、[`../channels/telegram.md`](../channels/telegram.md)、[`../channels/discord.md`](../channels/discord.md)、[`../channels/google-chat.md`](../channels/google-chat.md)）。唯讀的執行期觀測層寫在 [Introspection endpoints](#introspection-endpoints)。HTTPS 終結這件事，仍然交給上游的 reverse proxy 或 tunnel 處理。

## Quick start

先裝 serve extras。FastAPI、uvicorn、pydantic-settings 都躲在 lazy import gate 後面，所以如果沒裝，`import cantus.serve` 會丟出 `ImportError`，提示你跑 `pip install "cantus-agent[serve]"`（uv 建立的環境則是 `uv pip install "cantus-agent[serve]"`）：

```bash
pip install "cantus-agent[serve]"
```

下面是一個最精簡的範例。把一個 tool 放進 `Registry`，連同設定一起交給 `serve()`：

```python
from cantus import tool
from cantus.config import Settings
from cantus.core.registry import Registry
from cantus.serve import serve

@tool
def my_tool(value: str) -> str:
    """原樣回傳收到的文字。"""
    return value

registry = Registry(tools=[my_tool])
settings = Settings()
app = serve(registry, settings=settings)
```

`serve()` 只建好 app，不會綁定任何位址。接著用 uvicorn 把它跑起來，host 與 port 要取自同一個 `settings`：`serve()` 檢查的是這個 host（見[本機與遠端請求](#local-and-remote-requests)），你只交給 uvicorn 的位址它看不到。

<!-- vv:skip: starts a server that keeps running -->
```python
import uvicorn

uvicorn.run(app, host=settings.host, port=settings.port)
```

跑起來之後，打 health endpoint 確認：

```bash
curl http://127.0.0.1:8765/health
```

預期會回：

```json
{"status":"ok","cantus_version":"0.7.3"}
```

registry 裡的每個 tool 都會自動掛在 `POST /tools/{spec_for_llm.name}`。引數放在 JSON body 裡，回傳的形狀是 `{"result": <jsonable>}`。Swagger UI 預設掛在 `/docs`、OpenAPI JSON 在 `/openapi.json`、ReDoc 在 `/redoc`。每個 tool 的 `args_schema` 會直接投影到該 endpoint 的 `requestBody.application/json.schema`，所以學生只要打開 Swagger UI，就能一眼看出每個 tool 該怎麼呼叫。`auth_mode` 是 `bearer` 或 `api-key` 時，這三個路由需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes)。

經由 HTTP 呼叫時，只會執行 tool 的本體。引數不會依 `args_schema` 檢查，tool 的 `pre_hook` 與 `post_hook` 也不會執行：這些步驟是 `Agent` 呼叫 tool 時才做的（見 [Tool 頁](./tool.md)）。型別不對的值會原樣傳進你的函式；少了必填的引數，或多了函式不收的引數，則回 `500`。不要指望 hook 檢查或擋下經由 HTTP 的呼叫，請把檢查寫在函式裡。

別名過渡期內，v0.6 的路由路徑仍然可以呼叫，並會帶上 deprecation header；請見 [Tool 頁的遷移一節](./tool.md#migrating-from-skill)。

## Configuration

`cantus.config.Settings` 是 `pydantic_settings.BaseSettings` 的子類別，env prefix 是 `CANTUS_SERVE_`。各欄位與預設值如下：

| 欄位 | 型別 | 預設值 | 用途 |
| --- | --- | --- | --- |
| `host` | `str` | `"127.0.0.1"` | uvicorn 綁定的 host；預設只開 localhost |
| `port` | `int` | `8765` | uvicorn 綁定的 port |
| `dashboard` | `bool` | `True` | 是否啟用 `/tools`、`/health`、`/events` 三個 dashboard endpoint |
| `docs_url` | `str \| None` | `"/docs"` | Swagger UI 的掛載路徑；設成 `None` 就關閉。必須是 `/channels/` 以外的固定路徑：見[文件路由](#documentation-routes) |
| `openapi_url` | `str \| None` | `"/openapi.json"` | OpenAPI JSON 的路徑；設成 `None` 就關閉。跟 `docs_url` 一樣，必須是 `/channels/` 以外的固定路徑 |
| `redoc_url` | `str \| None` | `"/redoc"` | ReDoc 的路徑；設成 `None` 就關閉。跟 `docs_url` 一樣，必須是 `/channels/` 以外的固定路徑 |
| `auth_mode` | `AuthMode` | `AuthMode.NONE` | 認證模式。共三個 enum value：`"none"` / `"bearer"` / `"api-key"`。預設的 `NONE` 維持原本不需 auth 的行為 |
| `api_key` | `SecretStr \| None` | `None` | api-key 模式用的 token（從 env 載入後以 `SecretStr` 包裝，所以 `repr`、JSON dump、OpenAPI schema 都不會洩漏它） |
| `bearer_token` | `SecretStr \| None` | `None` | bearer 模式用的 token；`SecretStr` 行為同上 |
| `introspection` | `bool` | `True` | 是否掛上唯讀的 `/introspection/*` endpoint |
| `introspection_requires_auth` | `bool` | `True` | 當 `auth_mode != NONE` 時，`/introspection/*` 是否也要套 auth |
| `dashboard_requires_auth` | `bool` | `True` | 當 `auth_mode != NONE` 時，`/tools`、`/health`、`/events` 三個 dashboard endpoint 是否也要套 auth。設成 `False` 可以讓 monitoring 系統匿名 poll 它們 |
| `allow_unauthenticated_remote` | `bool` | `False` | Opt-out：`auth_mode` 是 `none` 時，讓 `serve()` 可以為非 loopback 的 `host` 建立 app，也讓其他電腦送來的請求執行 tool。開了 auth 就沒有作用。見 [opt-out](#local-and-remote-requests) |
| `allowed_hosts` | `list[str]` | `[]` | 請求的 `Host` 還可以使用的名稱：主機名稱或 IP 位址，不帶 port，也不能用 `*`。見 [`Host` 檢查](#host-check) |
| `allowed_origins` | `list[str]` | `[]` | 瀏覽器網頁還可以從哪些 origin 送請求：`http://host[:port]` 或 `https://host[:port]`，不帶路徑，也不能用 `*` 或 `null`。見 [`Origin` 檢查](#origin-check) |

用環境變數設定時，這兩個清單要寫成 JSON：`CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`。欄位不接受的值（`allowed_hosts` 的項目帶了 port、清單不是 JSON、`bool` 欄位寫成 `maybe`）會讓 `Settings()` 丟出 `ValueError`；`cantus serve` 會印出 `cantus serve: error: invalid settings: …`，並以結束代碼 1 結束。

`Settings` 另外還有每個平台憑證各一個的 `channel_*` 欄位（LINE、Telegram、Discord、Google Chat）；各 channel 頁面會列出它讀哪幾個。

預設情況下，你完全不用傳任何參數：

```python
from cantus.config import Settings

settings = Settings()
assert settings.host == "127.0.0.1"
assert settings.port == 8765
assert settings.dashboard is True
```

想從環境變數 override 某個欄位，把欄位名大寫、加上 `CANTUS_SERVE_` prefix 就行。型別轉換（字串轉 int / bool）由 pydantic 自動處理：

```bash
export CANTUS_SERVE_PORT=9999
export CANTUS_SERVE_DASHBOARD=false
```

<!-- vv:skip: reads the variables exported in the shell block above -->
```python
from cantus.config import Settings

settings = Settings()
assert settings.port == 9999        # int, not "9999"
assert settings.dashboard is False  # bool, not "false"
```

也可以在程式裡設定欄位，再把這一個物件傳給 `serve()`：

```python
settings = Settings(port=9999)
app = serve(registry, settings=settings)
```

`serve()` 不會綁定任何位址，所以請把同一個 `settings` 物件的 `host` 與 `port` 交給 uvicorn，做法跟 [quick start](#quick-start) 一樣。如果其中一處另外建了一個 `Settings()`，兩者可能不一致，啟動檢查看的就不是伺服器實際使用的位址。

> `Settings` **不**會去讀 `.env` 檔（`env_file` 是刻意沒開的）。雖然那兩個 `SecretStr` token 欄位會在啟動時載入，但載入路徑仍然只走環境變數；`.env` 檔支援不在這裡的範圍內。

## Authentication

這個 auth gate 補上了第一版 serve 刻意延後的那一塊。它預設是 **opt-in** 的（`auth_mode = AuthMode.NONE`），所以在 auth gate 之前寫好的程式碼，在 loopback 上不用改就能啟動。不過它在 loopback 上接受的請求變少了，有沒有開 auth 都一樣：tool 呼叫必須是 [JSON](#json-only)，不認得的 [`Host`](#host-check) 和其他 [`Origin`](#origin-check) 的網頁會被拒絕。沒開 auth 時，非 loopback 的 `host` 和[遠端請求](#local-and-remote-requests)也會被拒絕，用[預設 base URL](#testing-your-server) 的 `TestClient` 送的就算遠端請求。這一頁開頭的 quick start 在 loopback 上沿用這個預設，Google Chat cookbook 也是，因為它從 Pub/Sub 拉訊息、不開 tunnel；桌面版 quickstart 與 LINE、Telegram、Discord cookbook 則照下表的建議，一開始就用 bearer auth。要打開 auth gate，設兩個環境變數即可。

### Three auth modes

| `CANTUS_SERVE_AUTH_MODE` | Header expected | Token 環境變數 | 適用情境 |
| --- | --- | --- | --- |
| `none`（預設） | （無） | — | 預設值，保留它是為了讓舊程式仍能啟動。就算只在 loopback 也不建議：你瀏覽器裡開著的網頁和你的 tool 之間，只隔著 [`Host`](#host-check) 與 [`Origin`](#origin-check) 檢查和[只收 JSON 的規則](#json-only)，而這些只管瀏覽器裡的網頁，管不到這台機器上的其他程式 |
| `bearer` | `Authorization: Bearer <token>` | `CANTUS_SERVE_BEARER_TOKEN` | 標準的 RFC 6750 Bearer。就算只在 loopback 也建議開啟。前面只要有任何中繼（tunnel、reverse proxy、container 或 Colab port proxy），都務必使用這個模式或 `api-key`。會標記轉送請求的中繼（Cloudflare Tunnel 會）沒開 auth 時會拿到 `403`，但不做標記的中繼（nginx 預設的 `proxy_pass`）看起來就跟本機請求一樣，而且只要它把 `Host` 改寫成 loopback 就會被處理 |
| `api-key` | `X-API-Key: <token>` | `CANTUS_SERVE_API_KEY` | 內部系統 / 監控腳本 / 不想用 Authorization header 的場合 |

### Quick start — 啟用 bearer

```bash
export CANTUS_SERVE_AUTH_MODE=bearer
export CANTUS_SERVE_BEARER_TOKEN=$(openssl rand -hex 32)
```

然後在同一個 shell 裡執行 [quick start](#quick-start) 的兩個 Python 區塊：`Settings()` 會讀到你剛才 export 的變數。

如果你的電腦有用 proxy，不管 cantus 是哪一版，都請先照[啟用 api-key](#enabling-api-key) 一節的最後一段做，否則 `curl` 可能把 token 送給 proxy。

呼叫它：

```bash
# 沒帶 token：401
curl http://127.0.0.1:8765/tools/my_tool \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
# {"detail":"Authentication required"}

# 帶對的 token：200
curl http://127.0.0.1:8765/tools/my_tool \
  -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
# {"result":"hi"}
```

### Quick start — 啟用 api-key {#enabling-api-key}

```bash
export CANTUS_SERVE_AUTH_MODE=api-key
export CANTUS_SERVE_API_KEY=$(openssl rand -hex 32)
```

呼叫時改帶 `X-API-Key` header：

```bash
curl http://127.0.0.1:8765/tools/my_tool \
  -H "X-API-Key: $CANTUS_SERVE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"value":"hi"}'
```

呼叫 tool 時必須標明 body 是 JSON；只寫 `curl -d` 會送出 form 型別，拿到 `415`（見 [Tool 呼叫只收 JSON](#json-only)）。

帶 token 的呼叫用 `127.0.0.1`，不用 `localhost`。`localhost` 也可能指 IPv6 位址 `::1`，macOS 上的 `curl` 就會先試它：這時電腦上別的程式只要在 `[::1]:8765` 上監聽，就會收到 token，還能把呼叫轉給你的伺服器，讓回應看起來一切正常。設了 `http_proxy`（只有小寫有效）、`ALL_PROXY` 或 `all_proxy` 時，`curl` 會把請求連同 token 送到那個 proxy，連 `127.0.0.1` 也一樣。要避免這種情況，請先在同一個終端機執行 `export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`（bash 或 zsh）；兩個名稱都要設，因為環境裡已有小寫的 `no_proxy` 時以它為準。這會取代原本的值，但只影響這個終端機；連別台電腦的伺服器時，兩個值都要再加上它的主機，IPv6 位址不加方括號，網址也請用 `https://`：用 `http://` 時，傳送途中的每個人都能讀到 token，拿到的人可以執行每一個 tool。`curl` 不會提醒你。

### dashboard 要不要套 auth

預設是 `dashboard_requires_auth = True`：當 `auth_mode != NONE` 時，`/tools`、`/health`、`/events` 這三個 dashboard endpoint 也會要求認證。理由是，dashboard 暴露出來的 tool 清單跟健康狀態，本身就是值得攻擊者偵察的資訊。

如果你想讓 Prometheus、Grafana 這類 monitoring 系統匿名 poll `/health`，就明確把它關掉：

```bash
export CANTUS_SERVE_DASHBOARD_REQUIRES_AUTH=false
```

關掉之後，`/tools`、`/health`、`/events` 對匿名請求會回 200，條件是請求的 `Host` 是允許的名稱（什麼時候會檢查，見 [`Host` 檢查](#host-check)）；但 `POST /tools/<name>` 仍然需要 token。

### token 漏設時 fail-fast {#fail-fast-on-a-missing-token}

如果你設了 `CANTUS_SERVE_AUTH_MODE=bearer` 卻忘了設 `CANTUS_SERVE_BEARER_TOKEN`（或是設了 api-key 模式卻忘了 `CANTUS_SERVE_API_KEY`），`serve()` 會在建構 app 的時候就丟出 `ValueError`。訊息裡會帶著字面的 `BEARER_TOKEN` / `API_KEY`，所以忘了設 token 時，你會看到錯誤，不會誤以為 auth 已經開了。這項檢查只管這個方向：只設了 token、沒設 `CANTUS_SERVE_AUTH_MODE` 或 `--auth-mode` 時，auth 是關著的，也沒有訊息會說這個 token 沒有用到。

> ⚠️ **生產環境警示**：`auth_mode` 預設成 `NONE` 是為了讓升級路徑向後相容，**並不是**因為這在生產環境是個合理的預設。一旦你把 cantus serve 暴露到 loopback 之外（綁 `0.0.0.0`、接上 tunnel、部署到 cloud VM），就**必須**把 `auth_mode` 改成 `bearer` 或 `api-key`，並設一個高熵的 token（至少 32 bytes 的隨機字串）。`cantus serve` 本身就是第二道防線：`auth_mode=NONE` 時它拒絕在非 loopback 的 host 上啟動，並且對來自其他電腦、或經過會做標記的中繼的請求回 `403`；詳見[本機與遠端請求](#local-and-remote-requests)。loopback 也擋不住你自己的瀏覽器：你開著的網頁一樣能對 `127.0.0.1` 送出請求。[`Origin` 檢查](#origin-check)和[只收 JSON 的規則](#json-only)會拒絕其中會執行 tool 的請求，但它們只是第二道防線：就算 server 只綁 loopback，也請把 bearer auth 打開。
>
> auth 仍然要開，但有些已知問題它擋不住。環境裡 `httptools` 與 `zttp` 都沒有時，uvicorn 用 `h11` 解析 HTTP；`serve` extra 不會安裝這兩個套件。連得到這個 port 的人只要送一個格式不正確的請求，就能讓整個 server 停住幾秒到十幾秒，重複送就會更久，而且發生在 cantus 做任何檢查之前。送出請求的人不需要 token，其他人的請求都要等。有人送出大量請求，而且每個請求的標頭都很長時，也可能讓 server 佔用大量記憶體，同樣不需要 token：在 macOS 上做過兩組實測，第一組約 600 MB，第二組的請求更多、標頭更長，達到 2 GB 以上。在 Linux 上只試過第一組，而且是在一個只跑 uvicorn 與 `h11`、沒有跑 `cantus serve` 本身的 container 裡，記憶體沒有明顯增加；Windows 沒有實測。安裝 `httptools` 或 `zttp` 能不能避開這兩個問題，沒有實測。不要把 port 開放給不信任的網路，tunnel 用完就關掉。掛了 LINE 或 Discord channel 時，很大的 webhook 請求也會讓 server 佔用大量記憶體，因為它會先收完整個請求（沒有大小上限）才檢查簽章。你開著的網頁也可能送得出這種請求（沒有在瀏覽器裡實測），所以只掛你用得到的 channel，不用 server 時就停掉它。細節見[變更紀錄](../changelog.md)裡 0.7.1 的已知問題；0.7.3 也還有這些問題。
>
> 在 0.7.2 以前（含）的版本，`cantus serve` 啟動失敗，或 Discord 連線出錯時，訊息可能含有 proxy 網址裡的密碼。如果分享過這種訊息，請換掉那個密碼。

### proxy 或憑證不能用時 {#proxy-or-certificates}

`cantus serve` 每次啟動都會讀取 proxy 設定與 `SSL_CERT_FILE`，沒有 channel 時也一樣，因為它會建立各個 channel 共用的 HTTP client。設定不能用時，從 0.7.3 起，它會印出一行說明，然後以結束代碼 1 退出。這一行不會重複你設定的內容，因為 proxy 網址裡可能有密碼。0.7.2 以前（含）的版本會印出一長串錯誤報告，結束代碼是 3。以上只適用於 cantus 自己建立的 client：如果你的 registry 或 channel 模組自己建立 HTTP 或模型的 client 而失敗，會顯示那個套件的錯誤訊息，裡面可能有 proxy 的密碼，分享之前請先看過。

| 訊息 | 常見原因 |
| --- | --- |
| `cantus serve: error: the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, also in lower case, and the proxy settings of the system` | 網址的密碼後面少了 `@` 和主機；密碼裡有 `/`、`?` 或 `#`，這三個字元在網址裡要寫成 `%2F`、`%3F`、`%23`；port 不是數字；SOCKS proxy（`socks5://`）少了需要的 Python 套件，用 `pip install socksio` 安裝；用了 `socks4://`；`NO_PROXY` 裡有 `fe80::/10` 或 `[::1]`。如果 server 不需要 proxy，請取消這個變數，大小寫兩種名稱都要 |
| `cantus serve: error: the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR` | `SSL_CERT_FILE` 的路徑不對（較舊的 `httpx` 套件會忽略這個問題），或那個檔案沒有憑證、沒有讀取權限。請改正或取消這個變數 |

如果你自己用 uvicorn 執行應用程式，uvicorn 的錯誤報告會以同一句話結尾，接在 `RuntimeError:` 後面。

從 0.7.3 起，cantus 與 channel 在 `INFO` 以上等級的 log，不含 proxy 的密碼與 channel 的 token。在 0.7.2 以前（含）的版本，`INFO` 等級的 log 可能含有 Telegram bot token 或 Discord interaction token，`send()` 的錯誤可能含有 LINE 或 Discord 的 token：請不要分享；已經分享過的話，請換掉 token。開到 `DEBUG` 時，套件會記錄它們送出的內容，包括 token，所以不要分享這種 log。channel 的 `last_error` 會保留套件原本的錯誤與完整訊息，分享之前請先看過。

### 本機與遠端請求 {#local-and-remote-requests}

伺服器在 routing 之前，會先把每個請求分成**本機**或**遠端**。請求如果是從非 loopback 的位址進來（例如其他電腦連到綁 `0.0.0.0` 的伺服器），或帶有中繼會加的標頭（`Forwarded`、`X-Forwarded-For`、`X-Real-IP`、`CF-Connecting-IP`、`Via`、`X-Forwarded-Host`、`X-Forwarded-Proto` 其中之一），就算遠端；其餘都算本機。`auth_mode=none` 時，遠端請求會拿到 `403 {"detail":"Remote access requires authentication"}`，任何 tool 都不會執行；只有宣告在 `/channels/` 底下的路由仍會回應（見下方）。開了 `bearer` 或 `api-key` 時，跟以前一樣，路由需要憑證就要帶。個別路由的旗標照樣有效：`dashboard_requires_auth=false` 時，`/tools`、`/health`、`/events` 不需要憑證；經過中繼打到這些路由的請求，`Host` 則必須是允許的名稱（見 [`Host` 檢查](#host-check)）。

- **中繼。** 伺服器前面只要有任何中繼，就要開 auth。Cloudflare Tunnel 會加 `CF-Connecting-IP` 和 `X-Forwarded-For`（2026-12 實測過），所以經過它的請求算遠端。經過其他中繼（包含 Colab 和 Codespaces 的 port proxy）的請求會不會被拒絕，還沒有對著 cantus 伺服器驗證過：不要指望它們會被擋下。nginx 預設的 `proxy_pass` 一個都不加，`ssh -R`、`socat`、`kubectl port-forward` 也一樣，它們轉來的請求看起來就是本機請求，改由 [`Host` 檢查](#host-check)把關：請開 auth，不要指望這兩道檢查替你擋。跑在 Unix socket 上的伺服器也是：它的請求算不算遠端，要看 ASGI server 回報什麼，所以請開 auth。回報的位址既不是 loopback、也不是遠端連線的 IP（例如 socket 路徑、名稱、`0.0.0.0` 或格式異常的值）時，請求算遠端，但照樣檢查 `Host`，規則和經過中繼的請求相同：只有在 app 建立時有開 auth，而且請求帶了憑證或它要去的路由要求憑證時才豁免。
- **共用的電腦。** 伺服器分不出自己這台機器上的使用者：送到 `127.0.0.1` 的請求，不管是誰送的都算本機。在實驗室伺服器、代管的 notebook 或任何跟別人共用的機器上，登入的人都能呼叫你的 tool：即使伺服器只綁 loopback，也要開 auth。別人也可能看得到執行中的 `curl` 的命令列，包括裡面的 token；請把標頭寫進只有你能讀的檔案，再用 `-H @file` 帶入。這種指令請寫 `127.0.0.1`，不要寫 `localhost`，否則[別的程式可能收到 token](#enabling-api-key)。伺服器停止之後，別的程式佔用它的 port 時也一樣：`curl` 或還開著的 `cantus tui` 會把 token 送給那個程式。請先結束 `cantus tui`，再停止伺服器；重新啟動伺服器時換一個 token。
- **拒絕啟動。** `host` 不是 loopback 位址、而 `auth_mode` 是 `none` 時，`serve()`（以及 `cantus serve`）會丟出 `ValueError`，訊息會先請你開 auth，再說明 opt-out。
- **Opt-out。** 如果你是刻意要在信任的網路（例如教室網路）上跑一個開放的伺服器，可以設定 `allow_unauthenticated_remote`：`cantus serve --allow-unauthenticated-remote`，或 `CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true`。這時伺服器可以綁任何 host，遠端請求也不需要 auth 就能通過；經過會標記請求的中繼進來的請求，`Host` 仍然必須是允許的名稱（見 [`Host` 檢查](#host-check)），帶了 `Origin` 的話還必須是允許的 origin（見 [`Origin` 檢查](#origin-check)）。`serve()` 會發出一個 `UserWarning`，並在 `cantus.serve` logger 寫一筆 `WARNING`；`cantus serve` 則改成把同樣的文字在 stderr 印一次（走 CLI 時不會寫進 log）：其他電腦，以及透過 DNS rebinding 的網頁，都能執行每一個 tool。`serve()` 建立 app 時如果有開 auth，opt-out 就不起作用。這個旗標只能把 opt-out 打開；如果 shell 繼承了這個變數、你想關掉它，請執行 `unset CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE`。`serve()` 回傳之後才在 `app.state.settings` 關掉 auth 或設定 opt-out，都不會讓遠端請求通過。
- **宣告在 `/channels/` 底下的路由**不做這些檢查，WebSocket 也一樣：這些路由屬於 channel，每個 channel 自己驗證平台的簽章或 secret。看的是實際回應的路由，不是只看路徑。catch-all、掛在 `/` 的應用程式，或你自己的 `/{agent}/run` 這類路由，在 `/channels/` 底下也會回應，這時檢查跟在其他路徑一樣。`/channels/` 底下沒有任何路由回應的路徑也會檢查：向平台登記時，請填 channel 路由實際回應的完整網址，因為要靠轉址才到得了的網址（結尾少了或多了斜線）可能會被拒絕。不要把你自己的路由宣告在 `/channels/` 底下：這些檢查不會套用到那些路由。你自己寫的 channel 如果掛在別的路徑（例如 `/hooks/x`），就跟其他路由一樣要受檢查。
- **你自己寫的 channel** 把路由宣告在 `/channels/` 底下：可以用 `add_api_route`、`include_router`，或放在掛載於那裡的應用程式裡。你放在那裡的東西，連得到伺服器的人都碰得到，包括掛載的應用程式自己的 `/docs` 與 `/openapi.json`，所以每個請求都要驗證，檔案也只放可以公開的。有些路由雖然在那裡回應，還是會受檢查，例如放在掛載於 `/` 的應用程式裡的路由、用 `app.frontend` 提供的檔案，以及在 FastAPI 0.137.0 到 0.143.0 上用 `include_router` 加入的部分或全部路由。瀏覽器的 preflight（`OPTIONS`）也可能受檢查：channel 的路由不接受 `OPTIONS`，而同一個路徑也符合掛載於 `/` 的應用程式（不論它接受哪些方法），或符合一條宣告在 `/channels/` 之外的路由，而那條路由接受 `OPTIONS` 或比 channel 的路由更早加入時，就會這樣。請把那個掛載點移到別處；如果是路由，就寫明它接受的方法、不要包含 `OPTIONS`，並加在 channel 的路由之後。做不到的話，把網頁的 origin 放進 [`allowed_origins`](#origin-check)；如果網頁還經過 tunnel 呼叫，就要開 auth（除非設了 opt-out），並把公開名稱放進 `allowed_hosts`，這樣一來，知道這個名稱的人就能呼叫每一條沒有 `require_auth` 的路由。
- **你自己加的路由。** 有開 auth 時，遠端請求由各路由自己的 auth dependency 擋下；經過中繼、打到沒有這個 dependency 的路由的請求，`Host` 還必須是允許的名稱。`serve()` 回傳之後才加的路由，或掛在 `/channels/` 之外的 channel，都沒有 auth dependency：請在路由上加 `dependencies=[Depends(require_auth)]`（`require_auth` 從 `cantus.serve` 匯入），或自行驗證請求。在 HTTP 路由上這樣寫的話，經過中繼而沒帶憑證的請求也會拿到 `401`（`require_auth` 不能用在 WebSocket 路由上）；用其他方式掛（寫成參數，或在目前的 FastAPI 版本上掛在 `include_router`）的路由一樣會檢查憑證，但經過中繼又沒帶憑證的請求可能會先拿到 `400 Host not allowed`。
- **用 `app.add_middleware` 加的 middleware** 在這些檢查之後才執行，所以看不到被拒絕的請求。因此，`CORSMiddleware` 沒辦法替伺服器拒絕的 origin 回應，preflight 也一樣：在那裡允許的每個 origin，也要放進 [`allowed_origins`](#origin-check)，而且絕對不要允許 `*`。從外面把整個 app 包起來的 middleware（例如 `CORSMiddleware(app, ...)`）則會在檢查之前執行。檢查看的是請求送達時的路徑、方法與標頭：如果你的 middleware 之後改寫了它們，請求最後可能由另一條路由回應，而檢查原本會在那裡拒絕它。這種 middleware 請包在應用程式外面；自己啟動 uvicorn 時才做得到。對 `/channels/` 底下的請求，覆寫 `matches()` 的路由類別或 router 類別也可能讓請求到達沒有檢查的路由：在用 `include_router` 加入的 router 裡，以目前的 FastAPI 版本來說，檢查在判斷是 router 裡的哪一條路由時，不會問這個方法，所以實際回應的路由可能不是檢查所判斷的那一條。channel 的路由不要用這種類別，放 channel 路由的 router（包括巢狀的 router）裡也不要有這種類別。
- **你自己的 app。** 這些檢查屬於 `serve()` 回傳的 app。如果在你自己建的 FastAPI app 上呼叫 `register_dashboard_routes`（在 `cantus.serve.dashboard`）或 `register_introspection_routes`（在 `cantus.serve`），加進去的路由完全沒有這些檢查，也沒有認證。傳入 `dependencies=[Depends(require_auth)]` 只會加上憑證檢查，而且你要先把 `Settings` 放進 `app.state.settings`；多數 introspection 路由還會讀 `app.state.session_tracker` 或 `app.state.channels`。沒有特別理由的話，請用 `serve()`。不要把 `serve()` 回傳的 app 的 router 傳給另一個 app 的 `include_router`：這些檢查不會跟著過去。這樣做時伺服器常常無法啟動；但外層 app 設了 `app.state.channels`，或 uvicorn 用了 `--lifespan off` 時就會啟動，而 `auth_mode` 是 `none` 時，別的網站上的網頁能執行每個 tool。如果把它回傳的 app 掛載（mount）到另一個 app 底下，它自己的路由仍然受檢查，外層 app 的路由則不受檢查。另外，被掛載的 app 在啟動時要做的事（realtime channel、channel 用的 HTTP client）不會執行。
- **Log。** 每次拒絕都會在 `cantus.serve` logger 寫一筆 `WARNING`，例如 `refused remote: POST "/tools/add" address="192.168.1.5:8765" forwarding="none"`。被拒絕的 WebSocket 握手拿到的回應跟 HTTP 請求一樣（`403`，或 `Host` 檢查的 `400`）；ASGI server 如果不支援 WebSocket denial response 擴充，則改用 1008 關閉連線。各項檢查的順序固定，只有第一個沒過的檢查會回應並寫紀錄：遠端閘門（`403`）、[`Host` 檢查](#host-check)（`400`）、[`Origin` 檢查](#origin-check)（`403`）、[只收 JSON 的規則](#json-only)（`415`），之後才是路由自己的認證（`401`）。

### `Host` 檢查 {#host-check}

**本機**請求的 `Host` 必須是 `localhost`、loopback IP 位址（`127.0.0.1`、`[::1]`）或 `allowed_hosts` 裡的名稱；不比 port，也不分大小寫。其他名稱、沒有 `Host` 標頭，或 `Host` 標頭超過一個，都會拿到 `400 {"detail":"Host not allowed"}`，任何 tool 都不會執行。擋下 DNS rebinding 的就是這項檢查：把自己的網域名稱指向 `127.0.0.1` 的網頁，送出的 `Host` 會是那個網域名稱。不論哪個路徑都會檢查，包含沒有註冊的路徑和 WebSocket 握手；只有由宣告在 `/channels/` 底下的路由回應的請求例外。這項檢查跟 `auth_mode` 無關。

- **`allowed_hosts`。** 這台機器額外可以用的名稱清單，例如 `Settings(allowed_hosts=["dev.local"])` 或 `CANTUS_SERVE_ALLOWED_HOSTS='["dev.local"]'`（JSON list）。每一項是不帶 port 的主機名稱或 IP；IPv6 可以加方括號也可以不加，名稱只能用 ASCII，所以國際化網域名稱要寫成 `xn--` 的形式。`*`、結尾的點、port 和 zone identifier 在建立 `Settings` 時就會被拒絕；建立之後才指定的值如果不是合法項目組成的 list，`serve()` 會丟 `ValueError`。請在呼叫 `serve()` 之前設定：之後才加進 `app.state.settings` 的項目不會生效。只加你自己設定的名稱，因為拒絕紀錄裡的 `host` 可能是攻擊網頁的網域。最好用你寫在自己 hosts 檔裡的名稱：同一個網路上的任何人都能回應 `.local` 名稱（例如上面的 `dev.local`）的查詢。它不是瀏覽器的 origin（用這些名稱開的頁面，origin 還要另外放進 [`allowed_origins`](#origin-check)），也不是用來開放 tunnel 的方法：`auth_mode=none` 時把中繼的公開名稱加進去，只要中繼不標記請求，或設了 opt-out，所有用這個名稱的請求都進得來。
- **`0.0.0.0`。** `http://0.0.0.0:8765`（用 `--host 0.0.0.0` 時 uvicorn 印出的位址）跟其他名稱一樣會被拒絕。在執行伺服器的那台機器上，請開 `http://127.0.0.1:8765`；`cantus serve` 綁 `0.0.0.0` 或 `::` 時會在 stderr 印出該開的位址（綁 `::` 時是 `http://[::1]:8765`），除非你把綁定的位址放進了 `allowed_hosts`。
- **經過中繼的請求。** 只因為中繼加的標頭才算遠端的請求（它是從 loopback 進來的），帶了有效憑證時不檢查 `Host`；它要去的路由在自己的 `dependencies` 裡列了 `require_auth` 時也不檢查，這時沒帶憑證會拿到該路由的 `401`。其他情況照樣檢查，`Host` 是外部名稱就回 `400`。所以經過 Cloudflare Tunnel 時，不需要憑證的路由（用 `dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 開放的路由、設了 opt-out 時的所有路由、對不到任何路由的路徑、對不到的方法（例如瀏覽器的 `OPTIONS` preflight）、WebSocket 路由）會回 `400`，除非請求帶了憑證，或 tunnel 的主機名稱在 `allowed_hosts` 裡（設了 opt-out 時沒有憑證可帶，只剩 `allowed_hosts` 這條路）。在 Colab 上，port proxy 送來的 `Host` 是每個 runtime 都不同的內部名稱（2026-12 實測過），所以在那裡請帶憑證。這條規則的原因：使用 DNS rebinding 的網頁可以在自己的請求加上 `X-Forwarded-For`，所以不能單靠這個標頭就關掉檢查。
- **它擋不到的情況。** 從這台機器的其他 IP 位址（不是 loopback）進來的請求不檢查 `Host`，所以綁 `0.0.0.0` 的伺服器上，不需要憑證的路由仍然可能被指向這台機器 LAN 位址的 rebinding 網頁讀到：在這種伺服器上請開 auth，個別路由的旗標也維持預設值。把 `Host` 改寫成 loopback 的中繼（nginx 預設的 `proxy_pass`）會通過檢查，保留公開名稱又不標記請求的中繼會拿到 `400`：兩種都請先開 auth，第二種有需要時，開了 auth 之後才把公開名稱加進 `allowed_hosts`。從 container 或 VM 發佈出來的伺服器（例如 `docker run -p 127.0.0.1:8765:8765`）看到的是 container 的位址，不是 loopback。它的請求算遠端：沒開 auth、又沒設 opt-out 時會拿到 `403`，同樣也不檢查 `Host`。這項檢查擋的是網頁經由 DNS rebinding 讀到回應；網頁從它自己的網站送出的請求，由 [`Origin` 檢查](#origin-check)處理。
- **它不是存取控制。** 這項檢查管的是瀏覽器網頁能做什麼。能自己決定 `Host` 的 client（經過會原樣轉送 `Host` 的 reverse proxy 或 TCP tunnel 連進來的任何人）可以送 `Host: localhost` 通過檢查，所以中繼後面仍然要開 auth。另外，開了 auth 時，網頁還是可以把請求標成經過中繼來試 token，每猜錯一次拿到一個 `401`：請用夠長的隨機 token，quickstart 產生的就是。
- **Log。** `refused host: POST "/tools/add" host="attacker.example:8765" forwarding="none" advice="open http://localhost:8765 or http://127.0.0.1:8765; a name of your own for this machine can go in allowed_hosts"`。沒有標頭時寫成 `<missing>`，重複時寫成 `<duplicate:2>` 加上第一個值；值本身以 `<` 開頭時，開頭會寫成 `\x3c`。帶有中繼標頭的請求則是 `advice="this request came through a relay: send a credential, turning authentication on first if it is off; add the relay's host name to allowed_hosts only with authentication on"`。

app 建立時有開 auth、這台機器上的中繼標記了請求（請求從 loopback 進來）、而 `Host` 不是允許的名稱時，請求會拿到什麼。`auth_mode=none` 時是 `403`，設了 opt-out 則是 `400`；中繼沒有標記的請求算本機請求，不管帶什麼都是 `400`；從這台機器其他 IP 位址進來的請求則完全不檢查。這張表只講 `Host` 檢查：在路由回應之前，帶了 `Origin` 的請求還要通過 [`Origin` 檢查](#origin-check)（`403`），tool 呼叫還必須是 JSON（`415`）：

| 路由 | 沒帶憑證 | 帶有效憑證 |
|---|---|---|
| 在自己的 `dependencies` 裡列了 `require_auth`（每個 tool 路由、文件路由，以及旗標開著時的 dashboard 與 introspection 路由） | 路由回的 `401` | 正常處理 |
| 用其他方式掛 `require_auth`、不需要憑證、是 WebSocket 路由，或根本不存在 | `400 Host not allowed` | 交給 app 處理 |

`require_auth` 被 `app.dependency_overrides` 換掉時，第一列不適用。

### `Origin` 檢查 {#origin-check}

網頁送出的每一個 `POST` 與每一次 WebSocket 握手，瀏覽器都會加上 `Origin` 標頭；對其他網站、而且要讀回應的 `fetch`（CORS 模式，也就是預設模式）也一樣。帶了這個標頭的請求，必須來自伺服器**自己的 origin**，或 `allowed_origins` 裡的項目；其他一律拿到 `403 {"detail":"Origin not allowed"}`，任何 tool 都不會執行。擋下其他網站的網頁呼叫你機器上伺服器的，就是這項檢查。這一頁說的「其他網站」指的是不同的 origin：scheme、host 或 port 有一項不同就算，所以這台機器上別的 port 的頁面也算。沒有 `Origin` 標頭的請求（`curl`、Python client、channel 平台）不受影響；單純的跨站 `GET` 或 `HEAD`（圖片標籤、連結、`no-cors` 的 fetch）也不受影響，它不帶這個標頭：它讀不到回應，但看得出有沒有回應；cantus 沒有任何 `GET` 路由會執行 tool。每個 HTTP 方法、每個路徑都會檢查，包含 WebSocket 握手，只有由宣告在 `/channels/` 底下的路由回應的請求例外；從這台機器其他 IP 位址進來的請求則不做這項檢查（見下方）。這項檢查跟 `auth_mode` 無關，帶了有效憑證也不會豁免。

- **自己的 origin。** `http://localhost:<port>` 與 `http://<loopback IP>:<port>`（`http://127.0.0.1:8765`、`http://[::1]:8765`），其中 `<port>` 是請求進來的那個 port。`/docs` 的 Swagger UI 按「Try it out」時送的就是這種 origin。它們來自連線，不是來自請求的 `Host`，所以你放進 `allowed_hosts` 的名稱不算自己的 origin。凡是能在自己的 origin 的頁面裡執行 script 的東西，都會被完全信任，所以有三種情況共用這份信任：另一個程式在別的 loopback 位址的同一個 port 上提供的網頁；另一個程式先前在這個 port 上提供、現在還開著的頁面，或它註冊的 service worker（請用沒有其他程式在用的 port）；以及 `/docs` 與 `/redoc` 頁面本身，它們從 CDN 載入 script，並顯示每個 tool 的說明。你自己在這個伺服器上寫的 HTML 頁面也一樣：如果它把收到的內容不經跳脫就寫進頁面，別的網站上的網頁就能開啟它，並在輸入裡夾帶 script，用伺服器自己頁面的身分呼叫你的 tool。請用 Python 的 `html.escape` 把輸入跳脫，並開啟 auth：在 headless Chromium 實測時，`auth_mode=none` 會執行 tool，`bearer` 不會。也不要把 token 寫進頁面，因為頁面裡的 script 讀得到它。如果你註冊的 tool 說明來自你不信任的來源，請把 `redoc_url` 設成 `None`（`/redoc` 可能會把說明裡的 HTML 顯示出來）；連 CDN 的 script 也不想用的話，把 `docs_url` 也設成 `None`。
- **`allowed_origins`。** 額外允許的 origin 清單，例如 `Settings(allowed_origins=["http://localhost:5173"])` 或 `CANTUS_SERVE_ALLOWED_ORIGINS='["http://localhost:5173"]'`（JSON list）。每一項是 `http://host[:port]` 或 `https://host[:port]`：不能有路徑或結尾的 `/`，不能有 `*`，不能是 `null`，名稱只能用 ASCII（國際化網域名稱寫成 `xn--` 的形式），IPv6 要加方括號。比對時比的是 origin，所以不分大小寫，`:80`（`http`）或 `:443`（`https`）可以省略。不合法的項目在建立 `Settings` 時就會被拒絕；建立之後才指定的值如果不是合法項目組成的 list，`serve()` 會丟 `ValueError`。請在呼叫 `serve()` 之前設定：之後才加進 `app.state.settings` 的項目不會生效。只加你自己寫、自己提供的頁面的 origin。絕對不要加共用的網域，例如 `https://<name>.github.io`、notebook 主機或 port proxy 的網域：那個網域上任何人提供的每一個頁面都會被放行。不是 loopback 的明文 `http` origin，同一個網路上的人可以冒充；`.local` 名稱的查詢，那裡的任何人都能回應：跟 `allowed_hosts` 一樣，最好用你寫在自己 hosts 檔裡的名稱；頁面由另一台機器提供時，最好用 `https`。
- **它不會加 CORS 標頭。** 清單裡的項目只讓請求通過這項檢查，沒有別的作用。別的 origin 上的頁面仍然送不出 JSON、也讀不到回應，除非你自己加 CORS middleware（瀏覽器會先用 `OPTIONS` preflight 詢問，伺服器回 `405`）。真的要加的話，絕對不要允許所有 origin：對不經過這項檢查的請求（見下一點）來說，把其他頁面擋在外面的正是沒有 CORS 標頭這件事。
- **哪些請求要檢查。** 本機請求，以及不是從這台機器其他 IP 位址進來的遠端請求：只因為中繼加的標頭才算遠端的請求，還有回報的位址是 socket 路徑、名稱、`0.0.0.0`、`::` 或格式異常的值的請求。所以 rebinding 網頁就算把自己的請求標成經過中繼、又猜中你的 token，還是執行不了 tool：它的 `POST` 帶的是它自己的 origin。你經由 tunnel 開的瀏覽器頁面送的是 tunnel 的 origin：請把那個 origin 放進 `allowed_origins`（設了 opt-out 時，主機名稱還要放進 `allowed_hosts`）。從這台機器其他 IP 位址進來的請求不做這項檢查，靠的是 auth：綁 `0.0.0.0` 的伺服器、從 container 或 VM 發佈出來的伺服器（它看到的是 container 的位址，見 [`Host` 檢查](#host-check)的說明）、放在另一台機器的中繼後面的伺服器都是。設了 opt-out 時沒有 auth 可靠：擋在其他網站的網頁前面的，只剩[只收 JSON 的規則](#json-only)和沒有 CORS 標頭這件事，而 DNS rebinding 的網頁可以執行每一個 tool。在這種伺服器上，你自己的 WebSocket 路由要自己檢查 `Origin` 或憑證，因為瀏覽器送跨站的 WebSocket 握手之前不會先詢問。
- **Log。** `refused origin: POST "/tools/add" origin="http://localhost:8899" advice="a web page at this origin sent the request; if the page is yours, add its origin to allowed_origins (a page on another origin also needs CORS middleware of your own); otherwise nothing needs changing"`。紀錄裡的值可能是攻擊者的頁面，認得出是你自己的才加。沒有可用 origin 的頁面（`null`、瀏覽器擴充功能）會拿到 `advice="the page has no origin that allowed_origins can name; if it is yours, serve it over http and add that origin; otherwise nothing needs changing"`；瀏覽器不會送的值（空的、格式錯誤、標頭超過一個）則是 `advice="this is not an Origin a browser sends; a client of your own should send none"`。

你自己的頁面會遇到什麼，以及怎麼處理：

| 頁面 | 結果 | 怎麼處理 |
| --- | --- | --- |
| `http://127.0.0.1:8765/docs` 或 `http://localhost:8765/docs` 的 Swagger UI | `auth_mode=none` 時可以用 | 開了 auth 時，這個頁面本身就需要憑證，而瀏覽器不會送憑證：見[文件路由](#documentation-routes) |
| 別的本機 port 上的頁面（`http://localhost:8899`、`:8888` 上的 notebook） | `403` | `allowed_origins`，再加你自己的 CORS middleware |
| 會把請求轉給 cantus 的前端 dev server（`http://localhost:5173` 上的 Vite） | `403` | `allowed_origins=["http://localhost:5173"]`；不需要設定 CORS，瀏覽器看到的只有一個 origin |
| 經由本機 port forwarding 換了 port 的伺服器頁面（`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:9000:127.0.0.1:8765 you@machine`），用 `http://127.0.0.1:9000` 開啟；只用來連沒有別人在用的電腦，而且要開 auth（[原因](../tui.md#三種認證模式)） | `auth_mode=none` 時頁面開得起來，它的 `POST` 拿到 `403`；開了 auth 時，瀏覽器拿到 `401`（見[文件路由](#documentation-routes)） | 開了 auth 時，用 `curl` 帶上憑證（見[文件路由](#documentation-routes)）；`allowed_origins=["http://127.0.0.1:9000"]` 只能解決 `403` |
| uvicorn 直接提供 TLS（`https://localhost:8765`） | 頁面開得起來；它的 `POST` 拿到 `403`，因為自己的 origin 只有 `http` | `allowed_origins=["https://localhost:8765"]` |
| 用 `allowed_hosts` 裡的名稱開的伺服器頁面（`http://dev.local:8765`），或 `0.0.0.0` 在 `allowed_hosts` 裡時的 `http://0.0.0.0:8765` | 頁面開得起來；它的 `POST` 拿到 `403` | origin 也要放進 `allowed_origins`：兩個清單各管各的 |
| 從檔案開的頁面（`file://`，送的是 `Origin: null`）、瀏覽器擴充功能 | `403` | 沒有：把頁面放到 HTTP 伺服器上，再把那個 origin 加進清單 |

### Tool 呼叫只收 JSON {#json-only}

對 tool 路由的 `POST` 必須剛好帶一個 `Content-Type` 標頭，而且 media type 是 `application/json`（不分大小寫；可以帶 `; charset=utf-8` 這類參數）。其他一律拿到 `415 {"detail":"Content-Type must be application/json"}`，任何 tool 都不會執行：完全沒有標頭、`text/plain`、form 型別、`text/json`、`application/vnd.api+json` 都是。本機與遠端請求都適用，tool 名稱不存在時也一樣。原因：其他網站的網頁對你的伺服器送出 `text/plain` 或 form 時，瀏覽器不會先送 preflight 詢問；要送 `application/json` 則一定會先詢問，而伺服器不會答應。

- **`curl`。** 只寫 `curl -d '{...}'` 會送出 form 型別。請加上 `-H "Content-Type: application/json"`，這一頁的每個範例都是這樣寫。
- **沒有參數的 tool** 一樣要用 JSON body 呼叫：`{}`。沒有 body 也沒有 `Content-Type` 的 `POST` 會拿到 `415`。
- **在認證之前。** 有開 auth 時，沒帶憑證又不是 JSON 的請求拿到的是 `415`，不是 `401`：這項檢查在 routing 之前執行。
- **你自己的路由。** 這條規則涵蓋 `/tools/` 底下的每一個 `POST`，以及它的 v0.6 alias。你加在別處的路由不在範圍內：如果它會改動任何東西，請只把 body 當 JSON 解析，並自己檢查 `Content-Type`。絕對不要讓 `GET` 路由改動任何東西，或執行 tool、agent：跨站的 `GET` 不帶 `Origin`，這裡沒有任何檢查擋得住它。
- **Log。** `refused media-type: POST "/tools/add" content-type="text/plain" advice="send the header Content-Type: application/json; with curl, add it with -H"`。沒有標頭時寫成 `<missing>`。

### 文件路由需要憑證 {#documentation-routes}

`auth_mode` 是 `bearer` 或 `api-key` 時，FastAPI 的文件路由 `/docs`、`/openapi.json` 和 `/redoc`，加上 Swagger UI 的 OAuth2 redirect 頁面 `/docs/oauth2-redirect`，都需要跟 tool 路由一樣的憑證。請求沒帶或帶錯時，每個路由都回 `401`，`GET` 和 `HEAD` 都一樣（`GET` 會拿到 `{"detail":"Authentication required"}` 這段內容），跟 `dashboard_requires_auth`、`introspection_requires_auth` 怎麼設無關。`/introspection/permissions` 的 `gated_routes` 會列出其中存在的路由。設了 `dashboard_requires_auth=false` 或 `introspection_requires_auth=false` 時，`/tools` 或 `/introspection/tools` 不帶憑證仍然拿得到同樣的 tool 資料。`auth_mode=none` 時，文件路由跟其他路由一樣，不帶憑證就會回應。

瀏覽器不會帶憑證，所以開了 auth 之後，用瀏覽器打不開 `/docs` 和 `/redoc`，只會看到 `401` 的內容。schema 會列出每個 tool 的名稱、說明與參數 schema，要讀它請用 `curl`（電腦有用 proxy 時，[請先看這裡](#enabling-api-key)）：

```bash
curl -H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN" http://127.0.0.1:8765/openapi.json
```

用 `api-key` 時，改送 `-H "X-API-Key: $CANTUS_SERVE_API_KEY"`。

- **換路徑。** `docs_url`、`openapi_url` 和 `redoc_url` 可以搬動這三個路由，搬過去的路由一樣需要憑證。redirect 頁面不管 `docs_url` 設成什麼，都留在 `/docs/oauth2-redirect`；`docs_url` 和 `openapi_url` 都有設的時候它才存在。
- **必須是 `/channels/` 以外的固定路徑。** `docs_url`、`openapi_url` 或 `redoc_url` 以 `/channels/` 開頭，或含有 `{`（路徑參數的記號）時，建立伺服器的當下就會被拒絕：`serve()` 丟出 `ValueError`，`cantus serve` 則印出錯誤，結束代碼是 1。文件路由的路徑是固定的，所以不接受路徑參數。宣告在 `/channels/` 底下的路由不經過遠端閘門，也不檢查 `Host` 和 `Origin`（見[本機與遠端請求](#local-and-remote-requests)）。`auth_mode=none` 時，其他路由會拒絕的遠端請求，以及使用 DNS rebinding 的網頁，就能讀到放在那裡的文件路由。
- **經過中繼。** 開了 auth 時，經過中繼而沒帶憑證的請求會拿到路由回的 `401`；帶了有效憑證就正常處理，不管 `Host` 是什麼（見 [`Host` 檢查](#host-check)）。帶了 `Origin` 的請求仍然要通過 [`Origin` 檢查](#origin-check)。
- **cantus 不認得的 FastAPI 版本。** 開了 auth 時，如果 `serve()` 在新建的 app 上找到的文件路由跟設定要求的不一樣，就會丟出 `RuntimeError`。FastAPI 升級後若把這些路由註冊在別的路徑，伺服器會在啟動時就停下來，不會留下一條沒檢查憑證的路由。`cantus serve` 會把訊息印成一行 `cantus serve: error: …`，並以結束代碼 1 結束。

要對所有人關掉這些路由，可以用 `Settings(docs_url=None, openapi_url=None, redoc_url=None)`；在 bash 裡，也可以在執行 `cantus serve` 之前把這三個變數設成空值：

```bash
export CANTUS_SERVE_DOCS_URL=
export CANTUS_SERVE_OPENAPI_URL=
export CANTUS_SERVE_REDOC_URL=
```

設好之後，通過上面那些檢查的請求會從這三個路由拿到 `404`；`openapi_url` 關掉時，`/docs` 和 `/redoc` 也跟著關掉。這裡只列 bash 的寫法：在 PowerShell 和 cmd 裡，指派空值可能會直接刪掉變數，而不是設成空字串，這個情況還沒驗證過。

### Design notes

- **Constant-time compare**：token 比對用的是 `hmac.compare_digest`，避免讓 timing oracle 有機會逐步猜出 token 的前綴。單純用 `==` 比對在某些 Python 實作裡會 short-circuit，把長度差洩漏出去。
- **401 不區分「沒帶 token」和「帶錯 token」**：每一種認證失敗（缺 header、token 錯、格式不對、未知 mode）都回 HTTP 401，body 是 byte-identical 的 `{"detail": "Authentication required"}`。如果錯誤訊息分得太細，反而會幫攻擊者區分「我找對 header 名稱了嗎」跟「我猜對 token 內容了嗎」，這就跟 username enumeration 是同一回事。
- **`SecretStr` 不會洩漏**：`api_key` 跟 `bearer_token` 兩個欄位的型別是 `pydantic.SecretStr`。pydantic 內建的遮蔽機制保證 `repr(settings)`、`settings.model_dump_json()`、`serve(registry).openapi()`，以及 `cantus.serve` 產生的任何 log line，都不會出現 token 明文（測試用一串四條 `assert "<token>" not in <surface>` 斷言驗證這件事）。
- **`cantus-agent[security]` extras**：一個說明用途的 alias，它的 dependency closure 跟 `cantus-agent[serve]` 完全相同（沒有引入任何新的第三方套件，也不會破壞既有的 `[tool.uv]` `conflicts` 配對）。下游可以寫 `pip install "cantus-agent[security]"` 來表達安裝意圖。

## 測試你的伺服器 {#testing-your-server}

不用真的把伺服器跑起來，也可以對 app 送請求。FastAPI 的 `TestClient` 會在同一個行程裡呼叫它，這裡的 `registry` 來自 [quick start](#quick-start)：

```python
from fastapi.testclient import TestClient

from cantus.config import Settings
from cantus.serve import serve

test_app = serve(registry, settings=Settings(auth_mode="none"))
client = TestClient(test_app, base_url="http://127.0.0.1:8765")

def call(label, headers=None):
    headers = {"Content-Type": "application/json", **(headers or {})}
    answer = client.post("/tools/my_tool", content='{"value": "hi"}', headers=headers)
    body = answer.json()
    print(f"{label}: {answer.status_code} {body.get('result') or body['detail']}")

call("allowed")
call("foreign Host", {"Host": "attacker.example"})
call("foreign Origin", {"Origin": "https://attacker.example"})
call("wrong type", {"Content-Type": "text/plain"})
call("relayed", {"X-Forwarded-For": "203.0.113.7"})
```

你應該看到：

```text
allowed: 200 hi
foreign Host: 400 Host not allowed
foreign Origin: 403 Origin not allowed
wrong type: 415 Content-Type must be application/json
relayed: 403 Remote access requires authentication
```

第一個是一般的本機呼叫，後面四個是 [Authentication](#authentication) 一節說明的拒絕：[`Host` 檢查](#host-check)、[`Origin` 檢查](#origin-check)、[只收 JSON 的規則](#json-only)與[遠端閘門](#local-and-remote-requests)。每次拒絕也是 `cantus.serve` logger 的一筆 `WARNING`；你沒有設定 logging 的話，Python 會把內容印在 stderr，以 `refused` 開頭。那裡還會有兩種不必處理的警告：沒開 auth 時，`serve()` 會說 `/introspection` 可以讀取；Starlette 可能會說它的測試 client 搭配 `httpx` 的用法已棄用。

- **Base URL 必須是 `localhost` 或 loopback 的 IP 位址**，例如 `base_url="http://127.0.0.1:8765"`。伺服器會把 base URL 當成請求抵達的位址，所以用 `TestClient` 的預設值 `http://testserver` 時，每個請求都算遠端：`auth_mode` 是 `none` 就會拿到 `403`；設了 opt-out 則是因為 `Host` 而拿到 `400`。開了 auth 時，tool 路由照常回應，不需要憑證的路由，在請求沒帶有效憑證時會回 `400`。`httpx.ASGITransport` 也一樣。`client.websocket_connect("/ws")` 不看 base URL，一律連到 `testserver`：請寫完整位址 `ws://127.0.0.1:8765/ws`。
- **要測試 `allowed_hosts` 裡的名稱**，base URL 維持 loopback，把名稱放在標頭裡：`headers={"Host": "dev.local"}`。把這個名稱當成 base URL，請求就會變成遠端。
- **要測試伺服器自己的 origin**，`Origin` 的 port 要跟 base URL 一樣，這裡是 `http://127.0.0.1:8765`。

## Dashboard endpoints

當 `Settings.dashboard is True`（也就是預設值），`serve()` 會額外掛上下面三個唯讀 endpoint。

開了 auth 時，這些 endpoint 也需要憑證，除非把 `dashboard_requires_auth` 設成 false；沒帶憑證會回 `401`。請在下面的範例加上標頭：`-H "Authorization: Bearer $CANTUS_SERVE_BEARER_TOKEN"`，用 `api-key` 時則是 `-H "X-API-Key: $CANTUS_SERVE_API_KEY"`。電腦有用 proxy 時，[請先看這裡](#enabling-api-key)。

### `GET /tools`

回傳 registry 裡每個 tool 的 `spec_for_llm()` 輸出，型別是 `list[dict]`。每一筆都是三鍵的形狀 `{"name", "description", "args_schema"}`：

```bash
curl http://127.0.0.1:8765/tools
```

```json
[
  {"name": "search_book", "description": "...", "args_schema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"]}},
  {"name": "summarize",   "description": "...", "args_schema": {...}}
]
```

### `GET /health`

一個 liveness probe；回傳永遠是固定的兩鍵 dict：

```json
{"status": "ok", "cantus_version": "0.7.3"}
```

`cantus_version` 是執行期解析出來的 `cantus.__version__`。CI 跟 monitoring 可以用這個字串確認部署的是哪個 cantus 版本。

### `GET /events`

回傳 EventStream 持久化層裡最近的事件，在同一頁內是 oldest-first。它接受兩個 query parameter：

| Query param | 型別 | 預設值 | 上限 |
| --- | --- | --- | --- |
| `limit` | `int` | `100` | `1000` |
| `offset` | `int` | `0` | — |

```bash
curl 'http://127.0.0.1:8765/events?limit=20&offset=0'
```

如果 EventStream 還沒設定，或是還沒有任何事件被記錄下來，這個 endpoint 會回一個空 list `[]`，HTTP 狀態是 `200`（**不是** `404`）。

`serve()` 不會替你接上持久化層。建好 app 之後自己掛上去，否則這個 endpoint 永遠回 `[]`：

```python
from cantus import JsonLinesPersistence
from cantus.serve import serve

app = serve(registry)
app.state.event_persistence = JsonLinesPersistence("events.jsonl")
```

這個 endpoint 會照你的程式存進去的樣子回傳每個事件，不會去除敏感內容：如果你存的是 agent 的事件，回應裡就有它呼叫 tool 的引數值與結果值（`serve()` 自己不會寫入這個持久化層，經由 HTTP 的 tool 呼叫也不會）。`auth_mode=none` 或 `dashboard_requires_auth=false` 時，不用憑證就讀得到。

### 關掉 dashboard

傳 `Settings(dashboard=False)` 進去，上面三個 endpoint 全部變成 `404`，而每個 tool 的 invoke endpoint（`POST /tools/<name>`）**完全不受影響**：

```python
from cantus.config import Settings

app = serve(registry, settings=Settings(dashboard=False))
# GET /tools  -> 404
# GET /health  -> 404
# GET /events  -> 404
# POST /tools/search_book -> 200（照常）
```

### 保留路徑：tool 名稱不能撞名

`tools`、`health`、`events` 這幾個名字保留給 dashboard（別名過渡期另外還保留一個名稱，列在 [Tool 頁的遷移一節](./tool.md#migrating-from-skill)）。如果 registry 裡有哪個 tool 的 `spec_for_llm()["name"]` 剛好等於這些保留名稱之一，`serve(...)` 會在建構 app 的階段丟出 `ValueError`，訊息裡帶著字面的 `"reserved dashboard path"`。另外還有兩個名字用同樣的方式保留：`channels`（`"reserved channel path"`）與 `introspection`（`"reserved introspection path"`）。

```python
@tool
def health() -> str:
    """dashboard 保留的名稱。"""
    return "fine"

try:
    serve(Registry(tools=[health]))
except ValueError as error:
    print("ValueError:", error)
```

它會印出 `ValueError: Tool name 'health' collides with a reserved dashboard path (reserved dashboard path)`。

這個 guard 在 `dashboard=True` 跟 `dashboard=False` 兩種情況下**都會觸發** — 保留路徑是常數，不會隨設定浮動。

## Introspection endpoints

當 `Settings.introspection is True`（也就是預設值），`serve()` 會額外掛上一組唯讀的 `/introspection/*` endpoint，把 cantus 既有的執行期狀態（tool registry、auth 設定、attached channels，以及 EventStream）投影成一個穩定的 JSON read-model。它**只觀測、不改動**任何 registry、settings、session、channel 或 event-stream 的狀態。它跟 dashboard 平行運作，而且兩者各自**獨立** toggle。

| Endpoint | 內容 |
| --- | --- |
| `GET /introspection/tools` | registry 裡每個 tool 的 `spec_for_llm()` 投影 |
| `GET /introspection/sessions` | 最近被 dispatch 的那些 run（一個有界、唯讀的 `SessionTracker`） |
| `GET /introspection/permissions` | auth 設定（`auth_mode` 與兩個 `*_requires_auth` flag；`auth_mode` 是 `none` 時，兩個 flag 都沒有作用），以及目前需要憑證的路徑清單；**絕不**包含 token 值 |
| `GET /introspection/queues` | 每個 channel 的 queue 深度（沒有這個能力的 channel 會以 `depth=null` 列出） |
| `GET /introspection/workflows/{run_id}` | 單一 run 的 Action/Observation 步驟軌跡（見下方的去敏感契約） |
| `GET /introspection/dataflow` | 由 registry 加上 channels 推導出來的靜態元件拓樸（nodes 加 edges） |
| `GET /introspection` | 上述各切片的 roll-up（不含 per-run 的 workflows） |

### 啟用與 auth gating

`/introspection` 由兩個 flag 控制，兩者都跟 dashboard 各自獨立：

- `introspection`（預設 `True`）：要不要掛載整組 endpoint。設成 `Settings(introspection=False)` 後它們全部回 `404`，而 dashboard 跟 tool invoke endpoint 不受影響。
- `introspection_requires_auth`（預設 `True`）：當 `auth_mode != NONE` 時，整組 `/introspection/*`（**包含** `/introspection/workflows/{run_id}`）是否用 `require_auth` 包起來。設成 `False` 可以開放匿名讀取，行為跟 `dashboard_requires_auth` 一致。

> ⚠️ **`auth_mode=none` 的 config cliff**：當 `auth_mode` 是 `none`（預設）時，根本沒有認證可套，所以 `introspection_requires_auth`（以及 `dashboard_requires_auth`）**會被忽略**，`/introspection` 對每一個本機請求都是可讀的（設了 opt-out 的話，遠端請求也讀得到，但經過中繼的請求仍要通過 [`Host` 檢查](#host-check)；否則遠端請求會拿到 `403`）。在這個情況下（`auth_mode=none` 且 `introspection` 有啟用），`serve()` 會在建構 app 時 emit 一則 `UserWarning`，明說 `/introspection` 目前不用認證就能存取（這則訊息**不含**任何 token）。一旦你把 server 暴露到 loopback 之外（綁 `0.0.0.0`、接上 tunnel），就把 `auth_mode` 改成 `bearer` 或 `api-key`，introspection 會跟其他東西一起被保護起來。只綁 loopback 也一樣：你瀏覽器裡開著的網頁，也能對 `127.0.0.1` 上的 server 送出請求。它讀不到 `/introspection`（瀏覽器不會把其他網站的回應交給網頁，而 [`Host` 檢查](#host-check)堵住了用 DNS rebinding 繞過這一點的路），它送出的請求也執行不了 tool（[`Origin` 檢查](#origin-check)與[只收 JSON 的規則](#json-only)），但這台機器上的其他程式兩件事都做得到。沒開 auth 時，網頁仍可能繞過這些檢查。例如伺服器沒有送出防止嵌入的標頭，所以網頁可以把 `/docs` 嵌進 iframe，再誘導你在裡面點擊（點擊本身沒有實測）。網頁也可以利用你自己寫的、把輸入不經跳脫就寫進 HTML 的頁面；這種情況與其他情況，見[自己的 origin](#origin-check)。開了 auth 之後，`/docs` 會回 `401`，沒帶憑證的呼叫也不會執行 tool。

### workflow-trace summary 的去敏感契約

`GET /introspection/workflows/{run_id}` 把那個 run 的 EventStream 投影成有序的步驟，每一步有四個欄位：`index`、`kind`、`type`、`summary`。其中 `summary` 是一個**只帶結構、不帶任何值**的投影：

- `CallToolAction` → tool 名稱，加上一份排序過的引數**鍵名**清單（不含引數值）
- `ToolObservation` → tool 名稱，加上結果的**型別名稱**（不含結果值）
- `ToolErrorObservation` → 只有 tool 名稱（不含例外型別，也不含例外訊息）
- 其他型別 → event 的型別名稱（不含欄位值）

引數值、結果值、原始例外訊息都可能夾帶 secret 或 PII，所以一個都不投影；步驟的 `kind`、`type` 跟順序則維持原樣。未知的 `run_id` 回 `404`。TUI Inspector（`cantus tui`，見 [`../tui.md`](../tui.md)）會顯示 server 送來的內容；`cantus serve` 只送出去敏感後的 summary。

## Channel Protocol

`cantus.serve.channel.Channel` 是一個 `typing.Protocol`，而且加上了 `@typing.runtime_checkable`，所以下游程式碼可以用 `isinstance(obj, Channel)` 做 duck-typing 檢查。這個 Protocol 只規定兩個 method：

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Channel(Protocol):
    def receive(self) -> dict: ...
    def send(self, message: dict) -> None: ...
```

任何同時提供這兩個 method 的 class 都會自動 conform，**不需要**去繼承一個 `Channel` ABC（這延續了 protocol 重整時採用的 `typing.Protocol` 風格）。

### `LocalMockReceiver` — in-process FIFO test stub

`cantus.serve.channel` 內建一個 in-process 的 stub：`LocalMockReceiver`，它是一個純記憶體的 `collections.deque[dict]` FIFO queue，沒有任何外部依賴、也沒有網路 I/O。它存在的目的是做 smoke test：pytest 用它來確認 `serve(...)` 能跟 Memory protocol 以及 agent 層組合在一起，彼此不會踩到對方。它**不是用於生產環境**的。

```python
from cantus.serve.channel import LocalMockReceiver

ch = LocalMockReceiver()
ch.send({"a": 1})
ch.send({"a": 2})

assert ch.receive() == {"a": 1}   # FIFO，左邊先 pop 出來
assert ch.receive() == {"a": 2}

try:
    ch.receive()
except IndexError as error:
    print("IndexError:", error)  # LocalMockReceiver queue is empty
```

如果丟給 `send()` 的不是 dict（包括 `None`、`str`，或一個 list），會丟出 `TypeError("LocalMockReceiver.send expects dict ...")`。

### `app.state.channels` — 拿到 channel 清單

當你透過 `channels=[...]` 這個 keyword 把 channel 傳給 `serve(...)` 時，它們會原封不動地存在 FastAPI app 的 `app.state.channels` 上。Host code 可以在 server 啟動之後檢視它們，或是接上一個 out-of-band 的 consumer，完全不需要重跑 `serve(...)`：

```python
from cantus.serve.channel import LocalMockReceiver

ch = LocalMockReceiver()
app = serve(registry, channels=[ch])

assert app.state.channels == [ch]
```

### 真正的 channel 實作

LINE、Telegram、Discord、Google Chat 等真正的 channel 實作屬於 channel-gateway 的一部分（先前的 serve 版本只定義了 Protocol 加上記憶體裡的 stub）。各平台的接線方式（webhook / WebSocket / Pub/Sub、簽章驗證、outbound reply）跟操作步驟，請看對應的 cookbook：

- [`../channels/line.md`](../channels/line.md)、[`../channels/telegram.md`](../channels/telegram.md)（webhook gateway）
- [`../channels/discord.md`](../channels/discord.md)（WebSocket Gateway；另外收得到走 HTTP 的 Ed25519 interactions，但還不能回覆）
- [`../channels/google-chat.md`](../channels/google-chat.md)（Pub/Sub；收得到訊息，還不能回覆）

這四個 adapter 都滿足上面那個同樣的兩 method `Channel` Protocol — 自第一版 serve 以來，這個形狀就沒變過。要加一個新的 adapter，就是寫一個有 `receive` 跟 `send` 的 class；它永遠不會去動到 Protocol。
