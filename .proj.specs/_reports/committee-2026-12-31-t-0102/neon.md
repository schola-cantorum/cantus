**1. W-4（rows 1–6）：`approve`**
- 支持：精準對應觀察 3，僅用標準函式庫、fail-closed，只檢存在性與 commit 新鮮度，小巧且不增審閱負擔。
- 反對：不檢內容無法擋下空表，且未涵蓋只改 `scripts/` 漏改 `tests/` 的情境，另增一支須隨格式維護的腳本。

**2. W-2：`A`**
- 支持：移除 Bash、以 inline MCP 呼叫 macOS `sandbox-exec`，未信任目錄或腳本缺席皆 fail-closed，硬性守住不連外網、不 push、不寫出副本；屬一次性小腳本，非每輪膨脹的紀錄。B 已兩度失誤，C 留 Bash 無法防漏。
- 反對：單人維護者須負擔 MCP 伺服器、新角色與已棄用 `sandbox-exec` 的維護成本，Linux CI 亦略過 row 9。
- 未防範與影響：不防讀取本機敏感檔（如 `~/.ssh`、`.env`）、不防經 loopback 碰觸本機服務或代理、不防副本內塞滿磁碟，且非 macOS 僅拒跑。單人審自家程式時，除本機代理外洩外風險可控，非 macOS 拒跑屬 fail-closed，尚可接受。

**3. 開放 loopback 並載明風險：`yes`**
- 支持：`cantus serve`、TUI 與觸發 W-2 的 C-08 皆需本機連線；封鎖會使核心案例無法驗證，反逼人退回 B。
- 反對：若本機開著代理或瀏覽器 CDP 除錯埠，搭配可讀檔權限恐繞過禁網或誤觸本機服務（如 B 的已知失誤）。

**4. 其餘計畫（點 2–5、criterion 2、row 12）：`fine`**
- 支持：維持讀檔權限、先限 macOS、Codex 不另建角色、ADR-0008 補一句，並因應 squash 改在本票分支實跑留證，務實不浮誇。
- 反對：T-0102 未改 `cantus/`，分支實跑驗不到 contract list 必檢路徑（僅靠合成測試），且不限讀檔配 loopback 仍存代理外洩風險。

```json
{"1":{"verdict":"approve","changes":[]},"2":{"choice":"A","sentence":""},"3":"yes","4":{"verdict":"fine","changes":[]}}
```
