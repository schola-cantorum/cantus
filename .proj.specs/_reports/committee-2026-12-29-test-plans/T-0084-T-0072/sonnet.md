**A. T-0084：`approve`**

- 目前紅的斷言在 `tests/legacy/test_alias_routes.py:247-259` 與 `:413-424`，第 1、2 列都涵蓋到。
- 預期值取自裸 FastAPI 應用程式，不比版本號。第 3 到 5 列補上存取檢查與 mutation，可以開工。
- 推論（未執行）：新版 FastAPI 下，事後才加的 `HEAD` route 可能被原本的 `GET` route 蓋住。mutation 若存活，執行者會看得到，不需要改計畫。

**B. T-0072：`approve with changes`**

- 前次的意見大致都已納入。`scripts/smoke_install.sh:171-172` 會裝 `runtime`，所以三系統的 3.13 smoke 有涵蓋到它。
- **b1 接受。** 機制有腳本與對照，`cantus/` 內搜不到 `asyncio.Server` 相關呼叫。「就是那兩條連線」仍只是推論，計畫也照實寫了。
- **b2 接受**可在學期中合入，但計畫的理由有誤。頁面現在已經寫了建議版本「3.11 or newer」（`README.md:30`、`docs/site/quickstart-agent.md:9`），所以這不是「第一次點名版本」，而是改建議。問使用者時必須照實說。

需要兩項修改：

1. **第 10、11 列。** 目前只驗「有 3.13、舊建議消失」。若頁面刪掉「3.10 以上可用」和 3.10 的安全提醒，測試照樣通過。學生可能以為手上的 3.11、3.12 環境得在學期中重建，3.10 使用者也看不到安全提醒。
2. **設計第 7 點的提問前提。** 要更正上述事實，並告知 0.7.2 在 Linux 加 3.13 上，離開 `cantus tui` 偶爾會當掉（T-0080，95 次中 1 次），讓使用者據此決定時機。

```json
{"A":{"verdict":"approve","changes":[]},"B":{"verdict":"approve with changes","changes":["Rows 10-11: in all nine files and both languages, the test also asserts that the requirement line still says Python 3.10 or newer works, recommends 3.13, and keeps the reason against 3.10 (some dependencies no longer publish security fixes for it). The prose (row 12) says that an existing 3.10-3.12 environment need not be recreated.","Design 7, proposed reading: replace 'the first time the pages name a version' with the fact that the pages already recommend '3.11 or newer' (README.md:30), so this changes a recommendation. When the user is asked 'now or after the term', also say that 0.7.2 can rarely crash on leaving `cantus tui` on Linux with 3.13 (T-0080), and whether that fix is released by then."],"b1":"yes","b2":"yes"}}
```
