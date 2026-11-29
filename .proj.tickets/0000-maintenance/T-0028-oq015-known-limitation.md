---
id: T-0028
title: State the empty model output on the default prompt path (OQ-015) as a known limitation before v0.7.0
epic: 0000-maintenance
status: done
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
- Implementation, 2026-11-28. Departures from the deliverable as written:
  - Section 8 gains a second heading, "Safeguards for a model that does produce output", for the rest
    of the section; the statement's own heading is as written in the deliverable.
  - Links: the repository records no URL for the published site (no hostname in
    `docs/site/.vitepress/config.ts`, no deploy workflow; `pyproject.toml` points at GitHub). The
    READMEs and notebooks therefore link the page on GitHub at `blob/main`. `README.md` is the PyPI
    description, so its link is absolute. Site pages use relative links with the heading anchor; the
    GitHub links carry no anchor, deliberately, because GitHub's heading slugs were not checked, and
    their text names section 8.
  - Section 8 also corrects pre-existing claims it touched: the runtime check (renamed from "runtime
    fallback") is the one that applies to the default `agent.run`; `parse_tool_call` raises
    `GrammarError` instead of sharing the `validator_name`; the advice to switch to E4B through
    `mount_drive_and_load` now excludes the default path until OQ-015 is fixed.
- Items of T-0020's "Known, not changed" list (`T-0020:275-287`) that this ticket corrected:
  - `llms.txt:152`: "asks the LLM for exactly one JSON object".
  - `notebooks/README.md:17`: the grammar claim. Lines `:22` and `:27` carry no grammar claim on this
    branch's base.
  - `admin_setup.ipynb:13` (the first cell): the grammar claim.
  - The task_template note's item 2: "spec-defined" and the `agent-runtime` Requirement.

  The other items of that list are not touched. Items of T-0018's list (`T-0018:181-195`, section 8 of
  `cookbook/errors.md`) that this ticket touched:
  - the assumption that the agent decodes under a grammar (`:234` at `04d108e`): corrected;
  - the "same `validator_name` at the grammar layer" sentence (`:238`): corrected;
  - the replay example (`:258-262`) and its E4B line (`:254`): marked as illustrative and as not
    expected on the default path. The replay's format is not corrected.

  Retrospective decision 5 stays deferred for everything else.
- Known residual left for the release step:
  - The `#@markdown` note in `task_template.ipynb`'s variant code cell (`:48-52`) still suggests E4B
    and points at `docs/cookbook/errors.md`.
  - The Colab badges and raw URLs open the notebooks at `blob/v0.6.0`, which do not carry this
    statement.

  Both change with `cantus_version` at the release step.
- Known residual left for OQ-015's epic: the `Agent.run` docstring (`cantus/core/agent.py:236-237`) and
  `tests/test_failure_handling.py:282-286` (user's decision, 2026-11-28).
- Not changed, judged unnecessary: `llms.txt:178` (`# or "E2B"` in the Tier 1 example). The
  statement at `:152` covers it.
- Stage 6 (`/code-review`, 2026-11-28): two `harness-reviewer` axes on the captured packet. Standards
  gave 22 findings and Spec 21, none high. A delta review by a fresh reviewer then checked each one:
  - 32 fixed, or needed no change (S-05, S-21 and F04 were records, not defects);
  - 7 accepted as recorded here: the duplicated statement, the links, `llms.txt:178`, and the
    release-step residuals;
  - 4 not fully fixed in that pass: F07, F10, S-18 and F21.

  The delta review also raised 17 new findings (N1–N17). All were applied in the same pass, together
  with the four partial fixes; N16 was taken as the recorded decision on GitHub anchors. The fixes after
  the delta review were not sent back to a reviewer. Raw output: `.scratch/T-0028/evidence/stage6-review-raw.json`
  and `stage6-delta-review-raw.json` (local).
- Stage 8 (2026-11-28): the final build in the in-app browser. Evidence:
  `.scratch/T-0028/evidence/stage8-browser.md` (local).

- 2026-11-29, after the PR description review (user's decision): `notebooks/README.md`,
  `task_template.ipynb` and `admin_setup.ipynb` said "the cause found in the code is not specific to the
  variant", which reads as more settled than OQ-015 (the cause on a T4 was not checked). It now reads
  "the likely cause, seen in the code and in one L4 diagnostic (the cause on a T4 was not checked), does
  not depend on the variant". Checks re-run on the fix: `.scratch/T-0028/evidence/checks-wording-fix.txt`
  and `notebook-checks-fix.txt` (local). Not sent back to a reviewer.

## Coverage report

| AC | Evidence | Result |
|---|---|---|
| Every listed place carries the statement or a link, en and zh-tw; none says handled / retried / "not a bug" for E2B on the default path, or offers `max_iterations=12` as the remedy | `phrase-grep.txt` (saved grep, final content) | met |
| Labels match OQ-015; nothing beyond its evidence | stage-6 Spec axis, then the delta review (`stage6-delta-review-raw.json`); its N1–N5 applied | met, after fixes not re-reviewed |
| Notebooks: pin, Colab links and code cells byte-identical; nbformat valid | `notebook-checks.txt` | met |
| `docs/api/` regenerated and equal to the generator's output; `vv_skip_baseline.json` unchanged; parity and sweep tests pass; fences of `quickstart.md` unchanged | `full-checks.txt` (docs/api hashes before and after regeneration; baseline unchanged), `docs-tests.txt`, `fence-diff.txt` | met |
| pytest, ruff, mypy, dev-path guard, verify-project, docs build pass on the pushed commit | `full-checks.txt`, run on the committed tree; it records the commit | met on the commit it names; re-run if a later commit is pushed |
| Nothing under `cantus/`, `tests/`, `scripts/`, `.github/workflows/`, `pyproject.toml` changes | `git diff --stat` in `full-checks.txt` | met |

Not covered: the Colab surface itself (no run, by scope); rendering on GitHub and PyPI; Windows.
