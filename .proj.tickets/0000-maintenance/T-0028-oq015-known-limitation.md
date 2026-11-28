---
id: T-0028
title: State the empty model output on the default prompt path (OQ-015) as a known limitation before v0.7.0
epic: 0000-maintenance
status: todo
blocked_by: []
lightweight_reason: Changes documentation pages, the notebooks' Markdown cells, llms.txt prose and the generated docs/api corpus only; no change to cantus/ runtime behaviour, public API, tests, workflows, pyproject dependencies or guard scripts.
---

## Context

OQ-015 records that the default prompt path produces no model output with 4-bit Gemma E2B on Colab.
Two runs show it, one on an L4 (T-0010) and one on a T4 (T-0020). In each run every output was empty,
120 of 120, on v0.6.0 and on the Tool-rename build alike. The notebook's default variant, E4B, has
never been run. On 2026-11-28 the user decided (retrospective, decision 15) that v0.7.0 ships with this
stated as a known limitation, written into the user-facing documents before the release.

No user-facing text mentions the limitation today, and several say the opposite:
- `notebooks/README.md:17` and the first cell of `notebooks/admin_setup.ipynb` say Cantus retries
  automatically, and speak of grammar-constrained tool calling.
- `notebooks/task_template.ipynb:102-103` says the repeated `action_parse` entries are "not a bug".
- `docs/site/cookbook/errors.md:234-265`:
  - presents the empty answer as handled by the grammar and a retry;
  - advises `max_iterations=12`;
  - shows a replay of a successful run.

  OQ-015's runs used 12 turns per query and got nothing. `ModelHandle.generate` decodes the bare
  prompt with no constraint (`cantus/model/loader.py:51-59`).
- `docs/site/quickstart.md:13` loads E2B without a caveat. `docs/site/core/agent.md:64` repeats the
  E2B advice.

## Deliverable

Each English page and its zh-tw mirror under `docs/site/zh-tw/`.

1. **The statement.** It lives in one canonical place: a new subsection "Known limitation: empty output
   on the default prompt path (OQ-015)" in `docs/site/cookbook/errors.md`, with its zh-tw mirror.
   Every other place below links to it; the READMEs and notebooks use the published site URL.
   The statement says:
   - Verified: with 4-bit E2B through `mount_drive_and_load`, the default prompt path returns empty
     output on Colab. This was seen on an L4 and a T4 with transformers 5.22.1 and torch 2.14.1.
   - Verified: the model and the loader work outside the agent loop.
   - Not verified: the default E4B variant.
   - Inferred from the code and labelled as inferred: the cause is the bare prompt, which carries no chat
     template and no output-format instruction (`cantus/core/agent.py:312-328`). It is not specific to
     a variant, so E4B is not expected to behave differently.
   - The same loader serves the local 4-bit path, which was not run.
   - The fix is planned for a later release and tracked as OQ-015.

   It does not claim that local providers (Ollama, OpenAI-compatible servers, MLX) avoid the problem.
2. **Notebooks:**
   - `notebooks/README.md`: `:17` and the E2B guidance.
   - `notebooks/task_template.ipynb`: Markdown cells only (`:102-103`, item 3's `max_iterations=12`
     advice).
   - `notebooks/admin_setup.ipynb`: the first cell, which is Markdown.

   Code cells stay byte-identical. That includes the `#@markdown` note inside the variant code cell
   (`task_template.ipynb:48-52`), which changes at the release step together with `cantus_version`.
   The `cantus_version` pin and the Colab links stay at `v0.6.0`.
3. **READMEs:** `README.md` and `README.zhTW.md`, Colab section (`README.md:83`, `:87-100`). One caveat
   sentence and the link.
4. **Site pages:**
   - `docs/site/quickstart.md:13` (E2B example).
   - `docs/site/cookbook/errors.md:234-265`, prose only. The section keeps the tokens that
     `scripts/gen_docs_api.mjs:55-59` requires. No Python block is added or removed. The
     `max_iterations=12` advice and the replay example are marked as not evidence that E2B works on
     the default path.
   - `docs/site/core/agent.md:64`.
5. **`llms.txt`:** the grammar claims at `:150-152`, and the E2B note at `:178` if needed. The version
   lines stay for the release step.
6. **docs/api:** regenerated for the pages in `scripts/gen_docs_api.mjs`'s map: quickstart, errors and
   agent.
7. **T-0020's "Known, not changed" list** (`T-0020:275-287`) is not edited, and decision 5 stays
   deferred. This ticket's Comments name which items of that list it corrected.

Known residual, not in this ticket (user, 2026-11-28): `cantus/core/agent.py:236-237` (the `Agent.run`
docstring) still advises E2B users to pass `max_iterations=12`, and `tests/test_failure_handling.py:282-286`
asserts it. Both are left for the epic that fixes OQ-015, where OQ-015 now records them.

Out of scope:
- any change under `cantus/` or `tests/`;
- the CHANGELOG, written at the release step through `/tw-emoji-release-note`;
- the version lines;
- running E4B on Colab;
- any workaround not verified on Colab.

## Acceptance criteria

- Every place in the deliverable carries the statement or links to it, in English and zh-tw. A saved
  grep shows that none of them still says the empty output is handled, retried or "not a bug" for E2B
  on the default path, or offers `max_iterations=12` as the remedy.
- The statement labels each claim verified, inferred or not verified, as OQ-015 does, and claims
  nothing beyond OQ-015's evidence.
- In the notebooks, the `cantus_version` pin, the Colab links and every code cell are byte-identical.
  The notebooks pass `nbformat` validation.
- `docs/api/` is regenerated and matches `node scripts/gen_docs_api.mjs`. `tests/docs/vv_skip_baseline.json`
  is unchanged. The en/zh-tw parity tests and the rename-sweep tests pass. Pages outside
  `IN_SCOPE_PAGES` (`quickstart.md`) get a saved diff of their fences.
- `pytest`, `ruff check .`, `mypy cantus`, `bash scripts/check_no_dev_paths.sh`,
  `python3 scripts/verify-project.py` and `npm run docs:build` pass on the commit that is pushed.
- Nothing under `cantus/`, `tests/`, `scripts/`, `.github/workflows/` or `pyproject.toml` changes.

## 給使用者（zh-TW）

這張票在發 v0.7.0 之前，把「預設 prompt 路徑讓 E2B 完全沒有輸出」寫成已知限制，放進對外文件。

- **說明只寫一份：** 放在 errors 頁新增的小節，其他地方都連過去。
- **會改到的地方：**
  - notebook 的說明檔，以及兩本 notebook 的說明格，`admin_setup` 也算在內；
  - 兩份 README；
  - quickstart、errors、agent 頁（中英文）；
  - `llms.txt` 的 grammar 段落。
- **會修正的說法：**「not a bug」「會自動重試」、`max_iterations=12` 的建議，以及暗示有套用 grammar 的段落。
- **說明怎麼寫：**
  - E2B 沒有輸出是已驗證的；
  - 預設的 E4B 沒有驗證過；
  - 從程式推論原因不分 variant，這點會明確標成推論。
- **不改的東西：**
  - notebook 的 code cell、版本 pin 與 Colab 連結，都留到發版步驟；
  - 程式與測試；
  - T-0020 的紀錄。

`Agent.run` 的 docstring 也有同樣的建議，而且有測試鎖住。你決定先記成已知殘留（記在 OQ-015），留到修 OQ-015 的 epic 再改。

## Comments

- Verification surfaces: the built documentation site (browser), the notebook files (nbformat), and
  the generated `docs/api/`. No Colab run is part of this ticket.
- Stages 1, 4, 5, 6, 8 and 9 run (ADR-0012); stage 6 is `/code-review` on the captured diff. Stage 7
  does not run.
- No test code changes are planned; if one becomes necessary, its test plan table goes to the user first.
