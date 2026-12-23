# `cantus tui` — 終端機觀測儀表板

`cantus tui` 是一個**唯讀**的終端機儀表板（Textual TUI）。它透過 server 的 `/introspection` 與 `/health` endpoint，連到一個正在執行的 `cantus serve` 實例，把它當下的執行期狀態即時 render 出來。這個儀表板不會下任何指令，也不會更動 server 的任何狀態——所以你大可把它一直開著對著課堂上的 demo、或是一台行為怪怪的 server，完全不用擔心手一滑按到鍵就改壞了什麼。

想了解每個 endpoint 背後的資料契約，請看 [`docs/protocols/serve.md`](./protocols/serve.md#introspection-endpoints)。

## 安裝與啟動

`cantus tui` 需要 `tui` extra。Textual 這個相依藏在一道 lazy import gate 後面，所以如果你少裝了這個 extra，`cantus tui` 會印出這一行，然後以結束代碼 1 退出：`cantus tui: error: the tui extra is not installed. Run: pip install "cantus-agent[tui]" (in a uv environment: uv pip install "cantus-agent[tui]")`。裝好 extra 再啟動儀表板：

```bash
pip install "cantus-agent[tui]"
cantus tui --url http://127.0.0.1:8765
```

如果 server 像[桌面版 quickstart](./quickstart-desktop.md#serve-via-cli) 那樣用 `--auth-mode bearer` 啟動，TUI 要帶上同一組 token，`/introspection` 才不會回 `401`。請在 `CANTUS_SERVE_BEARER_TOKEN` 存著跟 server 同一組 token 的 shell 裡執行：

```bash
cantus tui --url http://127.0.0.1:8765 --auth-mode bearer
```

常用旗標：

| 旗標 | 預設值 | 用途 |
| --- | --- | --- |
| `--url` | `http://127.0.0.1:8765` | 目標 `cantus serve` 的 base URL（本機位址、或經由 tunnel 對外曝光的位址都行；前面只要有 tunnel 或 proxy，就請用 `--auth-mode bearer` 或 `api-key` 啟動 server；沒開 auth（也沒設 opt-out）時，Cloudflare Tunnel 後面的 server 會對 TUI 回 `403`） |
| `--auth-mode` | `none` | 認證模式，三選一：`none` / `bearer` / `api-key`，必須跟 server 的 `auth_mode` 一致 |
| `--poll-interval` | `2.0` | 自動刷新間隔，單位是秒 |

## 五個分頁

一啟動，畫面就是一個帶五個分頁的 `TabbedContent`。按數字鍵 `1`–`5` 就能在它們之間切換：

| 鍵 | 分頁 | 顯示內容 |
| --- | --- | --- |
| `1` | **Dashboard** | 主總覽。左側是 Sessions 清單（最近被 dispatch 的那幾個 run），右側由上到下堆疊著 Queue（各 channel 的 queue 深度）與 Health（server 有沒有回應、它的 `cantus_version`，以及出錯時[是哪裡出了問題](#when-the-server-refuses-or-sends-odd-data)） |
| `2` | **Tools** | 列出伺服器上每個 tool 的名稱、說明與引數名稱；若有 run 正在進行、且當下用到某個 tool，那個 tool 會被標記出來 |
| `3` | **Permissions** | 目前生效的認證設定：`auth_mode`、`dashboard_requires_auth` / `introspection_requires_auth` 這兩個 flag，以及被 auth gate 擋住的路徑清單。token 值**永遠不會**顯示 |
| `4` | **Dataflow** | 由 registry 與 channels 推導出來的靜態元件拓樸（節點與邊：serve、event stream、各個 tool、各個 channel） |
| `5` | **Inspector** | 單一 run 的 Action/Observation 步驟軌跡（從某一列 Sessions 鑽進去看，詳見下方） |

## 鍵位

| 鍵 | 動作 |
| --- | --- |
| `1`–`5` | 切換到對應分頁 |
| `Enter` | 在 Dashboard 的某一列 Sessions 上按 `Enter`，會跳到 **Inspector** 分頁、顯示那個 run 的步驟軌跡（移動高亮的那一列，Inspector 的內容也會跟著更新） |
| `r` | 立即刷新（不等自動 poll） |
| `p` | 暫停 / 恢復自動刷新（暫停時標題列顯示 `PAUSED`） |
| `q` | 離開 |

Inspector 裡顯示的 workflow 步驟 `summary` 是一份**結構投影**，而且 server 端早就先幫你去敏感過了。它只保留 tool 名稱、引數的**鍵名**，以及結果的**型別名稱**；引數值、結果值、原始例外訊息則**一律不收**。也因為這樣，就算你連的是一台對外曝光的 server，Inspector 也不會把 secret 或 PII 漏出來。

## server 拒絕請求，或送來奇怪的資料時 {#when-the-server-refuses-or-sends-odd-data}

Health pane 會說明 `/health` 或 `/introspection` 哪一個失敗、怎麼失敗。Sessions、Tools、Permissions、Dataflow 與 Queue 會留著上一次成功刷新的內容，直到下一次刷新成功。

| Health 顯示 | 代表什麼 |
| --- | --- |
| `— down (server unreachable)` | TUI 連不上 server、連線中斷了，或送來的不是正常的 HTTP。請檢查 URL，確認 `cantus serve` 有在執行；如果你有用 proxy，也請檢查系統的 proxy 設定，以及 `HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` 這幾個環境變數 |
| `/introspection timed out` | TUI 已經連上，但完整的回應沒有及時送到。每個請求總共有 5 秒，包含連線的時間。可能是 server 正忙，或中間的網路、proxy、tunnel 太慢。下一次刷新時 TUI 會再問一次；如果一直出現這一行，請查看 server 自己的 log，或不經過 tunnel 直接連線試試 |
| `/introspection answered HTTP 401: Authentication required` | server 回了錯誤，後面接的是它自己給的原因。看到 `401`，請檢查 `--auth-mode` 和 token；看到 `400` 或 `403`，原因會寫出是哪一項檢查擋下請求 |
| `/introspection sent a response that is too large` | 回應超過 1 MiB（1,048,576 個位元組），這是 TUI 對每個回應願意收的上限，所以無法顯示這個 server。會這麼大，通常是 tool 非常多，或說明非常長；請少註冊一些，或縮短說明 |
| `/introspection sent a compressed response` | 你和 server 中間的某個東西（例如 proxy 或 tunnel）壓縮了回應。壓縮過的回應就算很小，解開後也可能膨脹成好幾百 MB，所以 TUI 不收。請不經過它直接連線，或關掉它的壓縮功能 |
| `/introspection answered HTTP 302` | server 要你改連另一個網址，但 TUI 不會自動跟過去。`301`、`303`、`307`、`308` 也是同樣的意思。常見的原因是網址該用 `https://`，卻寫成 `http://`；這時如果你有用 token，它已經在沒有加密的情況下送出去了，請換一個新的 |
| `— /health unreachable` | 連線失敗或中斷，或送來的不是正常的 HTTP，所以沒有拿到這個端點的完整回應 |
| `/introspection sent an invalid response` | 回來的內容不是 TUI 看得懂的 JSON，URL 可能指到 `cantus serve` 以外的服務 |

講到 `/health` 的那一行，開頭是 `—` 而不是 `up`。如果 server 不肯給某個 run 的步驟，Inspector 會顯示狀態碼和原因，例如 `HTTP 401: Authentication required`。如果步驟沒有及時送到，就會顯示 `timed out`；太大或被壓縮時，則顯示 `response too large` 或 `compressed response`。太大的步驟無法顯示；被壓縮時，處理方式和上表相同。`(no recorded steps for this run)` 通常就是字面上的意思，但 TUI 去要步驟時連不上、連線中斷，或送來的不是正常的 HTTP，也會顯示這句話，即使 Health 看起來正常。如果你覺得應該有步驟，請按 `r`。

server 送來的所有內容，TUI 一律當成純文字顯示：

- `?` 代表這個值缺了，或種類不對，例如該是名稱的地方送來一份清單。
- 控制字元和格式字元會影響終端機，或藏起、打亂文字，所以會顯示成代碼：`\x1b` 是 escape 字元，`\x0a` 是換行，`\u202e` 會讓後面的文字反向排列。

## 三種認證模式

`--auth-mode` 必須跟 server 端的 `auth_mode` 對得起來。token 永遠是從**環境變數**讀進來的，不會經由命令列旗標傳入：

| `--auth-mode` | Header | Token 環境變數 |
| --- | --- | --- |
| `none`（預設） | （無） | — |
| `bearer` | `Authorization: Bearer <token>` | `CANTUS_SERVE_BEARER_TOKEN` |
| `api-key` | `X-API-Key: <token>` | `CANTUS_SERVE_API_KEY` |

舉個例子，連到一台以 bearer 模式保護的 server：

```bash
export CANTUS_SERVE_BEARER_TOKEN="<your-token>"
cantus tui --url https://<slug>.trycloudflare.com --auth-mode bearer
```

> ⚠️ **token 就是憑證。** 請把 `CANTUS_SERVE_BEARER_TOKEN` 與 `CANTUS_SERVE_API_KEY` 當成密碼一樣看待：別讓它們出現在原始碼、log、截圖或版本控制裡，一旦外洩就要立刻輪替。`cantus tui` 在內部會把 token 遮罩掉，所以任何一個分頁都不會印出它們的明文值。

## 與 serve 的關係

`cantus tui` 自己不會起任何 server，它純粹只是 `/introspection` 的 render 端。所以你得先在另一個 shell 把 `cantus serve` 跑起來（做法見 [`docs/quickstart-desktop.md`](./quickstart-desktop.md)），再把這個工具指過去連它。如果 server 是用 `auth_mode=none` 啟用 introspection 的，它會在啟動時印一則警告，提醒你 `/introspection` 目前不需要認證就能存取。就算只在 loopback，也請讓 server 用 `bearer` 或 `api-key` 啟動：其他網站的網頁讀不到 `/introspection`、也執行不了 tool，但這台機器上的其他程式不用憑證兩件事都做得到。要對外曝光時更是一定要改。
