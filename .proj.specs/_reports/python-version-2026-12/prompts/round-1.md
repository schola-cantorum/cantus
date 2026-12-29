You are one of four members of a review committee. The members are different AI models. In this round you work alone and do not see the others. Your answer is recorded word for word and checked by others later.

Subject: which Python versions cantus, a teaching framework for LLM agents, should support, require and recommend. Below are the assessment (in Traditional Chinese) and the facts behind it (in English). Everything you need is in this message: do not use tools, do not read other files, do not search the web. If you know something that contradicts a fact, say so and mark it as from memory.

Do two things.

1. Review the assessment. What is wrong, missing, one-sided or unproven? Is an option missing? Does a fact not support the sentence that uses it? Give each point a severity: high (could change the vote), medium, low.
2. Vote on Q1, Q2, Q3 and Q4, one letter each, for what is best for the students, the teachers and the maintainers together, not for what is newest. For each vote: your reason in two or three sentences, your confidence from 0 to 1, your second choice, and what evidence would change your vote. For Q4 also say whether the install command should name the version.

Answer in Traditional Chinese as used in Taiwan. End with one JSON code block and nothing after it:
{"Q1":{"vote":"","second":"","confidence":0.0},"Q2":{"vote":"","second":"","confidence":0.0},"Q3":{"vote":"","second":"","confidence":0.0},"Q4":{"vote":"","second":"","confidence":0.0,"name_version_in_command":true},"assessment_usable":true}


---

# ASSESSMENT

# cantus 的 Python 版本評估（第 1 版，2026-12-26）

給委員會審查與投票。本文只列事實、選項與利弊，**不含撰寫者的建議**。括號內的編號（P1、D5…）對應 `facts.md`。

## 1. 要決定什麼

使用者問：cantus 要不要升級到 Python 3.13 或 3.14？這其實是四個問題：

- **Q1** 正式支援並在 CI 測試哪些版本
- **Q2** 最低版本（`requires-python`）
- **Q3** 如果提高最低版本，什麼時候
- **Q4** 建議學生安裝哪一版

## 2. cantus 是什麼、誰在用

教學用的 LLM agent 框架。使用者是台灣高中生，在 Google Colab 或自己的 Windows、macOS（Apple Silicon）、Linux 電腦上執行，本機用 `uv`。另有準備環境的老師，以及從 PyPI 安裝的一般使用者。核心刻意保持小而穩定。

目前宣告支援 3.10 以上、沒有上限；CI 測 3.10、3.11、3.12（只在 Linux）；安裝頁寫「3.10 以上可用，建議 3.11 以上」。

時程：0.7.2 正在收尾；之後是 epic 0003（async core），預計 v0.8.0，需求已確認、spec 還沒寫。

## 3. 關鍵事實

**各版本的支援期限（P1、P2、P4）**

| 版本 | 終止支援 | 目前狀態 |
|---|---|---|
| 3.10 | 2026-10-01 | **已終止** |
| 3.11 | 2027-10 | 只修安全問題 |
| 3.12 | 2028-10 | 只修安全問題 |
| 3.13 | 2029-10 | 只修安全問題 |
| 3.14 | 2030-10 | 正常維護 |
| 3.15 | 2031-10 | 正常維護，2026-10-09 發佈 |

**學生實際會拿到哪一版**

- Colab 從 2026-08 起是 **3.13**；可以選回 3.12，選不到 3.14（P5 至 P8）。
- python.org、Microsoft Store、Homebrew、新版 uv，不指定版本時都給 **3.15**（P14 至 P19）。
- Ubuntu 26.04 是 3.14，24.04 是 3.12；Debian 13 是 3.13（P20、P21）。
- 所以 Colab 預設版和現在新裝電腦的預設版，都不在 CI 測試範圍內。

**cantus 自己能不能跑**

- 完整測試在 3.11、3.12、3.13、3.14 都沒有失敗（macOS，CI 用的套件組合）（T3）。3.13 和 3.14 執行的測試項目比 3.12 還多。
- lint、型別檢查、打包在四個版本都通過（T8、T9）。
- **3.15 沒有測過。** Windows 和 Linux 上的 3.13、3.14 也沒有測過。

**相依套件**

- 3.13：除了 openhands，全部可以安裝（D3、D4、D9）。
- 3.14：同上，但 `outlines`（`runtime` 這組會裝）宣告不支援 3.14。用 pip 安裝時會默默退回 2024 年的舊版，而且一 import 就出錯；用 uv 會裝新版並可 import（D5 至 D8）。cantus 的程式沒有 import outlines，只在文件中建議使用（D10）。
- openhands 上游只支援 **3.12**（D11）。另外，這個 adapter 需要的模組在它目前能裝到的版本裡已不存在，所以很可能在 3.12 也不能用（D13、D14）。
- 3.10：FastAPI、transformers、torch 等 44 個套件已不再支援，只能裝舊版，其中有些帶有已知弱點（D21、D22、C27）。
- 3.11：NumPy、SciPy、scikit-learn 等 6 個套件的新版已不再支援（D22）。還沒有套件放棄 3.12。

**提高最低版本能換到什麼**

- 程式能簡化的很少，任何選擇都只有數十行（C14）。最大的一處是 TUI 連線的取消處理，**3.11 就能解除**，再高沒有更多好處（C11、C12）。
- epic 0003 的背景執行緒設計，有一項顧慮到 3.13 才消失，另一項可能到 3.14 才消失（C30、C31，後者是推論）。
- 3.14 讓學生可以在函式裡引用寫在後面的類別，但同一份程式拿到 3.13 或更舊的版本會出錯（T13、T14）。
- 較新版本的錯誤訊息對初學者較友善：3.12 會提示忘記 import；3.13 有彩色 traceback；3.14 會提示打錯的關鍵字（P25）。Colab 上可能看不到全部（P26）。

**成本與時機**

- 在 CI 增加一個版本：每個 PR 多一個約 12 至 15 分鐘的平行工作（C17）。epic 0003 的需求已包含「CI 增加 3.13、3.14 與 Windows」（C29）。
- 提高最低版本：改宣告、約 7 份安裝文件、幾個測試，加上 CHANGELOG 和升版說明（C36）。專案從來沒有改過支援版本（C34）。
- 最便宜的時機是 epic 0003 的 spec 動筆之前；現在改 0.7.2 會讓已完成的驗收重來（C32）。
- 舊版使用者不會壞掉：pip 會繼續給他們最後一個支援的 cantus 版本，但拿不到之後的修正（推論）。

## 4. 選項

**Q1 支援並測試的版本**（另會扣掉低於 Q2 最低版本的）

- **A** 維持 3.10 至 3.12
- **B** 增加 3.13
- **C** 增加 3.13 和 3.14
- **D** 增加 3.13、3.14 和 3.15（3.15 先測，通過才宣告支援）

**Q2 最低版本**：**A** 3.10、**B** 3.11、**C** 3.12、**D** 3.13、**E** 3.14

| 選項 | 主要好處 | 主要代價 |
|---|---|---|
| A 3.10 | 不影響任何人 | 已終止支援；相依套件停在舊版；保留 3.10 的特殊處理 |
| B 3.11 | 解除 TUI 的特殊處理；可用 `TaskGroup`、`asyncio.timeout` | 2027-10 就終止，不到一年 |
| C 3.12 | 目前沒有套件放棄它；和 pip-audit、安裝測試用的版本相同；openhands 仍可安裝 | Debian 12、Ubuntu 22.04 的系統 Python 不能用（可用 uv 另裝） |
| D 3.13 | 和 Colab 預設相同 | openhands 完全裝不了；Colab 的 3.12 舊環境、Ubuntu 24.04 的系統 Python 不能用 |
| E 3.14 | 維護期最長；學生寫法較寬鬆 | **Colab 目前沒有 3.14，學生在 Colab 上會裝不了**；outlines 未宣告支援 |

**Q3 提高最低版本的時機**：**A** 0.7.2、**B** v0.8.0（在 epic 0003 的 spec 動筆前定案）、**C** 不提高或以後再說

**Q4 建議學生安裝**：**A** 維持「3.11 以上」、**B** 3.12、**C** 3.13、**D** 3.14、**E** 3.15。另請回答：安裝指令要不要明寫版本，例如 `uv venv --python 3.13`（現在沒寫，C6）。

## 5. 不知道的事

- 學生和學校電腦實際裝的版本。
- cantus 在 3.15、在 Windows、在 Colab 上的完整測試結果。
- 本機模型（torch、bitsandbytes、MLX）在 3.13、3.14 上真的跑起來的結果；只測過安裝和 import。
- outlines 何時支援 3.14、openhands 何時支援 3.13、Colab 何時換到 3.14。


---

# FACTS

# Facts on the Python version question (2026-12-26)

135 facts, collected by four agents and each checked by another one. `check` is the second one's verdict. **7 facts have an error in one clause (`check: wrong`): the line "Check" below them replaces the wrong clause.** Collected on macOS arm64; nothing was installed or run on Windows, Linux or Colab.

## Platforms and language

- **P1** (verified; check: confirmed) Python 3.10 is already end-of-life. First release 2021-10-04; end of life 2026-10-01; 3.10.22 (2026-10-01) was the final security release. cantus still declares requires-python ">=3.10", tests 3.10 in CI and sets mypy python_version = "3.10".
  - Source: https://peps.python.org/api/release-cycle.json and https://raw.githubusercontent.com/python/peps/main/peps/pep-0619.rst (lines 100-117), read 2026-12-26; pyproject.toml:10 and [tool.mypy]; .github/workflows/test.yml:52
- **P2** (verified; check: confirmed) Release / end-of-life / status today: 3.11 = 2022-10-24 / 2027-10 / security-only; 3.12 = 2023-10-02 / 2028-10 / security-only; 3.13 = 2024-10-07 / 2029-10 / security-only; 3.14 = 2025-10-07 / 2030-10 / bugfix; 3.15 = 2026-10-09 / 2031-10 / bugfix. 3.16 is in development, planned for 2027-10-06.
  - Source: https://peps.python.org/api/release-cycle.json, read 2026-12-26
- **P3** (verified; check: confirmed) Python 3.15 is released and stable, so it is the current newest version; the question names only 3.13 and 3.14. Latest patch releases: 3.15.3 (2026-12-08), 3.14.11 (2026-12-08), 3.13.18, 3.12.16 and 3.11.18 (all 2026-10-25).
  - Source: https://endoflife.date/api/python.json (secondary source) and https://www.python.org/downloads/ (shows 3.15.3), read 2026-12-26
- **P4** (verified; check: confirmed) Bugfix support, as distinct from security support, ended for 3.13 on 2026-10-01 and is listed until 2027-10-01 for 3.14 and 2028-10-09 for 3.15. From 3.13 on, the policy is two years of full support and then three years of security fixes.
  - Source: https://endoflife.date/api/python.json (field 'support', secondary source); https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.13.rst 'Release schedule changes', read 2026-12-26
- **P5** (verified; check: confirmed) Google Colab's current runtime files list Python 3.13.18 on Ubuntu 24.04.5 LTS, for the GPU image (os-info-gpu.txt). The repository warns that these files can differ from production by one or two days.
  - Source: https://raw.githubusercontent.com/googlecolab/backend-info/main/os-info-gpu.txt and README.md, read 2026-12-26
- **P6** (verified; check: confirmed) Colab announced the move from 3.12 to 3.13 in colabtools issue #6081 (opened 2026-08-18). The backend-info commit 'Upgrade to Python 3.13' is dated 2026-08-19, and the issue's author wrote 'This is live!' on 2026-08-25.
  - Source: https://github.com/googlecolab/colabtools/issues/6081; https://github.com/googlecolab/backend-info commit a7240792, read through the GitHub API 2026-12-26
- **P7** (verified; check: confirmed) A Colab user can choose another Python only by picking a past runtime version (Runtime > Change runtime type > Runtime Version). Available now: 2026.10 (Python 3.13.18), 2026.07 (3.12.13), 2026.04 (3.12.13), 2026.01 (3.12.12). None offers 3.14 or 3.15, and none offers 3.11 or older.
  - Source: https://research.google.com/colaboratory/runtime-version-faq.html, read 2026-12-26
- **P8** (verified; check: confirmed) Colab keeps a past runtime for 1 year after its release. Connecting to one can take 2-3 minutes instead of a few seconds, and newer Colab features may not work there. The FAQ names a class or workshop as a reason to pin.
  - Source: https://research.google.com/colaboratory/runtime-version-faq.html, read 2026-12-26
- **P9** (verified; check: confirmed) Issue #6081 says that changing the runtime version through the Command Palette does not persist across sessions and must be repeated in each new session. The FAQ describes the Runtime menu route and speaks of pinning a notebook; it does not mention this limit.
  - Source: https://github.com/googlecolab/colabtools/issues/6081 and https://research.google.com/colaboratory/runtime-version-faq.html, read 2026-12-26
- **P10** (inferred; check: confirmed) By the 1-year rule, the last listed Colab runtime with Python 3.12 (2026.07) would disappear around July 2027, leaving 3.13 or newer. The exact date is not published on the page read.
  - Source: Derived from P7 and P8
- **P11** (inferred; check: confirmed) The default Colab runtime (3.13) is a version cantus CI does not test: the matrix is 3.10, 3.11, 3.12, the install job uses 3.12 and the package classifiers stop at 3.12. This shows a test gap; it is not evidence of a failure on 3.13.
  - Source: P5 combined with .github/workflows/test.yml:52, .github/workflows/cross-platform-install.yml:35 and pyproject.toml:21-23
- **P12** (verified; check: confirmed) Colab's GPU image file lists torch 2.14.1+cu130, transformers 5.24.1, accelerate 1.16.0, pydantic 2.14.4, fastapi 0.168.4 and openai 2.54.0. cantus's openai extra pins openai >=1.50,<2, so installing that extra there calls for a different openai major version than the preinstalled one.
  - Source: https://raw.githubusercontent.com/googlecolab/backend-info/main/pip-freeze.gpu.txt, read 2026-12-26; pyproject.toml:62-64. The last clause follows from the two version ranges; no install was run.
- **P13** (verified; check: confirmed) Colab Enterprise, a separate product, made Python 3.13 available on 2026-11-09.
  - Source: https://docs.cloud.google.com/colab/docs/release-notes, read 2026-12-26
- **P14** (verified; check: confirmed) python.org's download page offers Python 3.15.3 by default. On Windows it leads with the Python install manager and also links a standalone 3.15.3 installer.
  - Source: https://www.python.org/downloads/, read 2026-12-26
- **P15** (verified; check: confirmed) The Microsoft Store route documented by CPython is now the same Python install manager as the python.org download ('The two versions are identical'). With no runtime installed and no version requested, running python installs the current latest stable release.
  - Source: https://docs.python.org/3/using/windows.html sections 4.1.1 and 4.1.2, read 2026-12-26. That this means 3.15 today follows from P3.
- **P16** (verified; check: confirmed) Homebrew's aliases python, python3 and python@3 point to python@3.15 (3.15.3). python@3.14 (3.14.11) and python@3.13 (3.13.18) are available as separate formulae.
  - Source: https://formulae.brew.sh/api/formula/python@3.15.json, python@3.14.json and python@3.13.json, read 2026-12-26
- **P17** (verified; check: confirmed) uv 0.13.0 (published 2026-10-09) changed the default stable Python from 3.14 to 3.15 when no version is requested or pinned. The change concerns downloads: uv still uses a compatible Python that is already installed. The newest uv is 0.14.0 (2026-12-17).
  - Source: https://raw.githubusercontent.com/astral-sh/uv/0.14.0/CHANGELOG.md lines 784-802; https://api.github.com/repos/astral-sh/uv/releases/tags/0.13.0 and /releases/latest, read 2026-12-26
- **P18** (verified; check: confirmed) Available Python versions are frozen in each uv release, so an older uv has an older list. uv 0.11.21 (2026-06-11), for example, lists 3.15.0b2 and 3.14.6 as its newest. A .python-version file sets the version that uv installs and uses by default.
  - Source: https://raw.githubusercontent.com/astral-sh/uv/main/docs/concepts/python-versions.md, read 2026-12-26; commands 'uv --version' and 'uv python list --all-versions'
- **P19** (inferred; check: confirmed) A student who installs without naming a version today, from python.org, the Microsoft Store install manager, Homebrew or a current uv, gets Python 3.15, which is newer than both versions under study. cantus's requires-python has no upper bound, so it does not block 3.15.
  - Source: Derived from P14 to P17 and pyproject.toml:10
- **P20** (verified; check: confirmed) Ubuntu's default python3: 26.04 LTS 'resolute' (released 2026-04-23) = 3.14; 24.04 LTS 'noble' = 3.12; 22.04 'jammy' = 3.10; 26.10 'stonking' (not listed as LTS) = 3.14.
  - Source: https://api.launchpad.net/1.0/ubuntu/+archive/primary?ws.op=getPublishedSources&source_name=python3-defaults&exact_match=true&status=Published and https://api.launchpad.net/1.0/ubuntu/series, read 2026-12-26; LTS labels from https://ubuntu.com/about/release-cycle
- **P21** (verified; check: confirmed) Debian's current stable release is 13 'trixie' (update 13.8, 2026-11-21) with python3 3.13. Debian 12 'bookworm' has 3.11; testing 'forky' has 3.14.
  - Source: https://www.debian.org/releases/ and https://sources.debian.org/api/src/python3-defaults/, read 2026-12-26
- **P22** (verified; check: confirmed) Python 3.11 added asyncio.TaskGroup, asyncio.timeout, asyncio.Runner, and ExceptionGroup with except*. CPython recommends TaskGroup over direct create_task/gather and timeout over wait_for for new code. A local check found TaskGroup and timeout missing on 3.10.19 and present on 3.11.14 to 3.14.3.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.11.rst lines 182-189 and 578-592, read 2026-12-26; command: hasattr(asyncio, name) run under uv with 3.10 to 3.14
- **P23** (verified; check: confirmed) Python 3.12 added asyncio.eager_task_factory, an opt-in that What's New says makes 'some use-cases 2x to 5x faster'.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.12.rst lines 650-653, read 2026-12-26
- **P24** (verified; check: confirmed) A text search of the cantus/ package found no use of TaskGroup, asyncio.timeout, asyncio.wait_for, ExceptionGroup, asyncio.get_event_loop, event loop policies or child watchers. It uses create_task, wait and to_thread. Dependencies and tests were not searched.
  - Source: Command: grep -rnE --include='*.py' over cantus/ for those names; matches such as cantus/tui/client.py:228, cantus/serve/app.py:193
- **P25** (verified; check: confirmed) Error messages for beginners. 3.11: tracebacks mark the exact failing expression. 3.12: suggestions such as 'Did you forget to import sys?'. 3.13: coloured tracebacks, a new interactive shell, and a hint when a script has the same name as a library (random.py). 3.14: suggestions for misspelled keywords ('whille' -> 'while') and a specific message for elif after else.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.11.rst (PEP 657), 3.12.rst (lines 437-476), 3.13.rst and 3.14.rst ('Improved error messages'), read 2026-12-26
- **P26** (inferred; check: confirmed) The colour and shell improvements apply to a terminal. Colab shows errors through IPython (ipython 7.34.0 in its GPU image), so students there may see less of the traceback display changes. This was not tested in Colab.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.13.rst; https://raw.githubusercontent.com/googlecolab/backend-info/main/pip-freeze.gpu.txt, read 2026-12-26
- **P27** (verified; check: confirmed) In 3.14 (PEP 649/749) annotations are evaluated only when something reads them, unless 'from __future__ import annotations' is used; that import behaves as before. The import is deprecated and will not be removed until after 3.13 reaches end of life in 2029. CPython says most existing code needs no change.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.14.rst lines 148-170 and 3262-3346, read 2026-12-26
- **P28** (verified; check: wrong) cantus reads annotations at run time: build_args_model_from_callable calls inspect.signature(fn) and passes the annotations to pydantic's create_model. The Hugging Face adapter also uses inspect.signature. 84 files under cantus/ contain 'from __future__ import annotations'.
  - Source: cantus/protocols/_common.py:53-73; cantus/adapters/huggingface.py:80; command: grep -rlE 'from __future__ import annotations' cantus | wc -l -> 84
  - Check: One clause is wrong. The Hugging Face adapter does not call inspect.signature: line 80 is a docstring saying that smolagents reads it. The code builds inspect.Signature(parameters) at line 91 and sets __signature__ at line 99, using parameter names without annotations. The only inspect.signature call in cantus/ is protocols/_common.py:54. The rest is correct: that function passes annotations to create_model, and 84 files have the future import.
- **P29** (verified; check: confirmed) Standard-library test of the call cantus uses. For 'def f(x: Later)' with Later undefined, 3.10 to 3.13 raise NameError at the def line; 3.14.3 accepts the def and raises NameError at inspect.signature(f). A normal 'x: int' gives the same result on 3.10 to 3.14.
  - Source: Command: a small script run with 'uv run --no-project --offline --python <v>' on 3.10.19, 3.11.14, 3.12.12, 3.13.11, 3.14.3
- **P30** (inferred; check: confirmed) On 3.14, a misspelled type in a student's tool would therefore be reported when cantus inspects the function, not at the def itself. With a decorator the two moments are almost the same. This was not run through cantus.
  - Source: Derived from P28 and P29
- **P31** (verified; check: confirmed) Free-threaded build: experimental in 3.13 and a separate executable; officially supported but still optional in 3.14 (PEP 779). C extensions must be built for it. uv prefers the normal GIL build.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.13.rst lines 302-341 and 3.14.rst lines 3132-3160; https://raw.githubusercontent.com/astral-sh/uv/main/docs/concepts/python-versions.md lines 332-346, read 2026-12-26
- **P32** (verified; check: confirmed) JIT: in 3.13 it needs a special build. In 3.14 the official macOS and Windows binaries include it as an experimental feature enabled with PYTHON_JIT=1, not recommended for production, from 10% slower to 20% faster. In 3.15 it is still called experimental, with a reported mean gain of 7-8% on x86-64 Linux.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.13.rst lines 363-388, 3.14.rst lines 3162-3185, 3.15.rst lines 2038-2050, read 2026-12-26
- **P33** (verified; check: confirmed) Removals that can break code. 3.12: distutils, asynchat, asyncore, imp, and setuptools no longer preinstalled in venvs. 3.13: 19 old modules including cgi, crypt, pipes, telnetlib and audioop. 3.14: asyncio child watchers, and asyncio.get_event_loop() raises RuntimeError when no loop is current (reproduced on 3.14.3; 3.10 to 3.13 returned a loop). 3.14 also makes forkserver the default multiprocessing start method on Unix other than macOS.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.12.rst lines 156-172, 3.13.rst 'Important removals', 3.14.rst lines 1606 and 2395-2415, read 2026-12-26; local script under uv
- **P34** (verified; check: confirmed) A search of the cantus/ package found no imports of imp, cgi, telnetlib, distutils, pipes, crypt or audioop. Dependencies were not searched.
  - Source: Command: grep -rnE --include='*.py' 'import (imp|cgi|telnetlib|distutils|pipes|crypt|audioop)' cantus -> no match
- **P35** (verified; check: confirmed) Python 3.15 makes UTF-8 the default text encoding regardless of system settings, so open() without an encoding uses UTF-8.
  - Source: https://raw.githubusercontent.com/python/cpython/main/Doc/whatsnew/3.15.rst lines 743-755, read 2026-12-26
- **P36** (inferred; check: confirmed) The UTF-8 default could matter to Taiwanese students on Windows, where the legacy default encoding is usually cp950: on 3.14 and older, reading or writing Chinese text without encoding='utf-8' can fail or garble. Not tested on Windows here.
  - Source: Derived from P35 and general knowledge of Windows code pages
- **P37** (verified; check: confirmed) requires-python of the newest releases: openai 3.76.1 >=3.10; anthropic 2.25.0 >=3.10; pydantic 2.14.4 >=3.10; smolagents 1.26.2 >=3.10; textual 8.2.8 >=3.9,<4.0; fastapi 0.168.5 >=3.11; langchain-core 1.9.6 >=3.11.0,<4.0.0; transformers 5.27.1 >=3.11.0; mcp 2.4.1 >=3.11. Also torch 2.16.0 >=3.11 and mlx 0.33.0 >=3.11.
  - Source: https://pypi.org/pypi/<name>/json for each package, read 2026-12-26
- **P38** (verified; check: confirmed) Python versions declared in classifiers (a statement by the authors, not proof of wheels). Up to 3.15: pydantic, fastapi, langchain-core, mcp, torch. Up to 3.14: openai, anthropic, transformers, textual, bitsandbytes, pydantic_core. smolagents and mlx declare no minor versions. All that declare minor versions include 3.13 and 3.14.
  - Source: https://pypi.org/pypi/<name>/json field info.classifiers, read 2026-12-26
- **P39** (verified; check: confirmed) cantus's own caps select older lines: openai<2 -> 1.109.1 (>=3.8, 2025-09-24); anthropic<1 -> 0.125.0 (>=3.9, 2026-08-19); langchain-core<1 -> 0.3.86 (>=3.9, 2026-05-07); mcp<2 -> 1.30.0 (>=3.10, 2026-09-07). None of these four forces a minimum above 3.10.
  - Source: PyPI JSON filtered by the ranges in pyproject.toml:62-96, read 2026-12-26
- **P40** (verified; check: confirmed) On Python 3.10 the newest installable versions are already behind: fastapi 0.162.5 (2026-11-11) instead of 0.168.5; transformers 5.20.2 (2026-10-19) instead of 5.27.1; torch 2.14.1 (2026-09-30) instead of 2.16.0.
  - Source: https://pypi.org/pypi/{fastapi,transformers,torch}/json, per-release requires_python, read 2026-12-26
- **P41** (verified; check: confirmed) cantus already tells users that 3.10 works but 3.11 or newer is recommended, because some dependencies no longer publish security fixes for 3.10. The changelog names pillow, filelock and transformers, and says the supply-chain audit checks only Python 3.12.
  - Source: README.md:40; docs/quickstart-desktop.md:9; CHANGELOG.md:118
- **P42** (verified; check: confirmed) The openhands extra installs only on Python 3.12 (marker >=3.12,<3.13); on other versions it is empty. A changelog entry gives this as the reason the CI matrix stops at 3.12.
  - Source: pyproject.toml:103-113; CHANGELOG.md:383

Not found out:

- Colab's official release notes notebook (colab.research.google.com/notebooks/relnotes.ipynb) could not be read without a browser: the fetch returned only a sign-in page. The Colab facts come from the backend-info repository, the runtime FAQ and colabtools issue #6081.
- No Colab session was opened, so the live Python version was not observed directly.
- No announcement or date for Colab moving to Python 3.14 or 3.15 was found, but the search was limited: issue titles containing 'python 3.13', the 100 most recently updated issues, and one web search.
- Two sources describe choosing an older Colab runtime differently: the FAQ speaks of pinning a notebook, while issue #6081 says the Command Palette setting does not persist across sessions. Whether the menu setting is saved in the notebook was not tested.
- cantus and its test suite were not run on 3.13, 3.14 or 3.15 in this study, so nothing here shows whether cantus works on them.
- Actual wheel availability for 3.13, 3.14 and 3.15 on Windows, macOS arm64 and Linux was not checked (for example torch, bitsandbytes, pynacl, grpcio, mlx). Only requires-python and classifiers were read.
- Whether the older lines that cantus's caps select (openai 1.x, anthropic 0.x, langchain-core 0.3.x, mcp 1.x) work on 3.14 or 3.15 was not checked.
- Pydantic's handling of 3.14 deferred annotations inside cantus's create_model call was not tested; only the standard library's inspect.signature was.
- Whether the Microsoft Store still lists separate per-version Python apps was not checked; only the CPython documentation was read.
- What macOS itself ships as python3 (Xcode command line tools) was not checked.
- Which Python versions the students' or school computers actually have is not known.

## Dependencies

- **D1** (verified; check: confirmed) Setup of this study: a fresh clone of main at commit 1d5e8e4 has the same pyproject.toml as the worktree. requires-python is >=3.10 and the classifiers list 3.10, 3.11 and 3.12 only. No uv.lock is tracked, so 'what uv.lock lists' was replaced by the union of all packages that resolution returned.
  - Source: git clone + diff of pyproject.toml (no difference); pyproject.toml [project]; 'ls uv.lock' -> No such file. 2026-12-26
- **D2** (verified; check: confirmed) CI installs with pip, not uv, for the tests: python -m pip install -e ".[dev,serve,providers,tui,huggingface]" on 3.10, 3.11, 3.12. That set contains neither runtime, memory, mcp, langchain, dspy, openhands nor mlx. The supply-chain workflow installs 'all,serve,tui,mcp,langchain,dspy,huggingface', 'openhands' and 'mlx' with uv on 3.12 only.
  - Source: .github/workflows/test.yml:52,67; .github/workflows/supply-chain.yml:43-45,100-102,141-143,165
- **D3** (verified; check: confirmed) Every extra alone, the CI test set and the supply-chain set resolve from wheels only for 3.11, 3.12, 3.13 and 3.14 (and 3.10) on Linux x64 and Windows x64, with one exception: openhands on 3.12 (D12). On macOS arm64 the same holds with a macOS 14, 15 or 26 target for the sets tried there: runtime, memory, serve, mlx, dev, all, langchain, dspy, mcp, huggingface, the CI test set and the supply-chain set (180 of 180 runs exit 0).
  - Source: uv 0.11.21, 2026-12-26: uv pip compile pyproject.toml --extra ... --python-version V --python-platform {x86_64-manylinux_2_28,x86_64-pc-windows-msvc,aarch64-apple-darwin} --only-binary :all:, with MACOSX_DEPLOYMENT_TARGET=14.0/15.0/26.0 for macOS
- **D4** (verified; check: confirmed) On Linux x64 the resolved package versions are identical for 3.12, 3.13 and 3.14 in every extra except openhands, including the CI test set (85 packages) and the supply-chain set (158 packages). Windows x64 gives identical versions for 3.12, 3.13 and 3.14 in the supply-chain set (140 packages).
  - Source: Comparison of the uv pip compile outputs from D3, 2026-12-26
- **D5** (verified; check: confirmed) outlines (extra 'runtime', and so 'all') is the one direct dependency whose newest release does not declare 3.14: 1.3.3 (2026-08-06) has requires-python >=3.10,<3.14. Releases 0.2.0 to 1.2.9 declared <3.13; 3.13 has been allowed since 1.2.10 (2026-02-06). Upstream main still says >=3.10,<3.14.
  - Source: https://pypi.org/pypi/outlines/json and https://raw.githubusercontent.com/dottxt-ai/outlines/main/pyproject.toml, read 2026-12-26
- **D6** (verified; check: confirmed) Upstream has an open issue 'Support Python 3.14' (#2118, opened 2026-12-09, no comments) and an open PR #2123 about a deprecation on 3.14.
  - Source: https://github.com/dottxt-ai/outlines/issues/2118 and https://github.com/dottxt-ai/outlines/pull/2123 via the GitHub API, read 2026-12-26
- **D7** (verified; check: confirmed) pip and uv treat that upper bound differently on 3.14. pip 26.3.1 silently falls back to outlines 0.0.41 (2024-04-30), and adds numba 0.68.1 and llvmlite 0.50.0; seen for 'runtime' on macOS arm64, Linux x64 and Windows x64, and for 'all' on macOS arm64. On 3.13 pip picks outlines 1.3.3. uv picks 1.3.3 on 3.14 and installs it, after which 'uv pip check' reports 'The package `outlines` requires Python >=3.10, <3.14, but `3.14.3` is installed'.
  - Source: pip install --dry-run --only-binary :all: --report on 3.11-3.14 (native macOS, plus --platform manylinux_2_28/2_24 and win_amd64); uv pip install and uv pip check on 3.14.3; 2026-12-26
- **D8** (verified; check: confirmed) The outlines 0.0.41 that pip picks on 3.14 fails on import next to the numpy 2.5.5 that pip picks with it: ModuleNotFoundError: No module named 'numpy.lib.function_base'. outlines 1.3.3 imports without error on 3.14.3.
  - Source: import test in a 3.14.3 venv (macOS arm64) with outlines 0.0.41, numpy 2.5.5, torch 2.16.0, transformers 5.27.1; and in the D9 venv. 2026-12-26
- **D9** (verified; check: confirmed) Real installs on macOS arm64 with uv, extras all+serve+tui+mcp+langchain+dspy+huggingface+mlx, wheels only (cantus itself built from source), succeeded on 3.13.11 and 3.14.3 with 143 packages each. cantus and 27 third-party modules imported on both, among them torch 2.16.0, transformers 5.27.1, sentence-transformers 6.3.0, grpcio 1.86.1, pynacl 1.6.2, mlx-lm 0.32.2, google-genai 0.8.0, langchain-core 0.3.86, dspy 3.5.1. 'uv pip check' was clean on 3.13 and reported only outlines on 3.14. This is an import test only; no model was run.
  - Source: uv pip install --only-binary :all: --no-binary cantus-agent, uv pip check, import script, 2026-12-26
- **D10** (verified; check: confirmed) cantus has no import of outlines. The package mentions it only in the docstring of build_schema; the docs suggest it for constrained decoding.
  - Source: grep: cantus/grammar/tool_call.py:17; docs/site/cookbook/errors.md:216,254; grep for 'import' lines with outlines in cantus/*.py -> 0. 2026-12-26
- **D11** (verified; check: confirmed) The openhands extra is still limited to 3.12 upstream. The newest openhands release is 1.16.0 (2026-05-08) with requires-python ==3.12.*, and the six newest releases (1.13.0 to 1.16.0) all say ==3.12.*. Upstream main (OpenHands-CLI, version 1.16.0) also says ==3.12.*, although the PyPI classifiers list 3.12 and 3.13. The parts below it are wider: openhands-sdk and openhands-tools 1.73.1 (2026-12-18) say >=3.12; openhands-ai 1.11.0 (2026-07-09) says >=3.12,<3.14.
  - Source: https://pypi.org/pypi/{openhands,openhands-sdk,openhands-tools,openhands-ai}/json; https://raw.githubusercontent.com/OpenHands/OpenHands-CLI/main/pyproject.toml line 18; read 2026-12-26
- **D12** (verified; check: confirmed) On 3.10, 3.11, 3.13 and 3.14 cantus-agent[openhands] resolves without error to only pydantic and its dependencies (5 packages), because of the marker in pyproject.toml. On 3.12 it resolves only when source builds are allowed (about 200 packages): openhands-tools 1.21.0 needs func-timeout>=4.3.5, and func-timeout 4.3.5 has only an sdist on PyPI.
  - Source: uv pip compile --extra openhands with and without --only-binary :all:, all three platforms; pip dry-run on 3.12: 'No matching distribution found for func-timeout>=4.3.5'; https://pypi.org/pypi/func-timeout/json. 2026-12-26
- **D13** (verified; check: confirmed) Separate from the Python version: cantus.adapters.openhands imports openhands.events.Action, but none of the wheels openhands 1.16.0, openhands-sdk 1.21.0, openhands-tools 1.21.0, openhands-agent-server 1.73.1 and openhands-workspace 1.11.1 contains an openhands/events path. The repository's adapter tests use a fake module.
  - Source: cantus/adapters/openhands.py:21; tests/adapters/test_openhands.py:16-39; pip download + unzip -l, 0 matches in each wheel, 2026-12-26
- **D14** (inferred; check: confirmed) From D13: the openhands adapter probably cannot import its SDK type from the openhands versions that the extra installs, even on 3.12. The extra was not installed and the adapter was not run.
  - Source: Inferred from D13
- **D15** (verified; check: confirmed) Compiled packages asked about, resolved versions, wheels for both cp313 and cp314 on Windows x64, macOS arm64 and Linux x64. Version-specific wheels: torch 2.16.0, pydantic-core 2.50.5, orjson 3.13.0, grpcio 1.86.1, numpy 2.5.5, jiter 0.21.0, mlx 0.33.0. abi3 wheels: tokenizers 0.23.3, safetensors 0.8.0, pynacl 1.6.2, cryptography 51.0.1. Version-independent (py3-none): bitsandbytes 0.51.0 on all three platforms. mlx-metal 0.33.0 is py3-none for macOS arm64 only. mlx-lm is pure Python.
  - Source: File lists at https://pypi.org/pypi/<name>/json, read 2026-12-26, matched by wheel tag
- **D16** (verified; check: confirmed) sentence-transformers 6.3.0 (extra memory) declares >=3.10. Its compiled dependencies scikit-learn 1.10.0 and scipy 1.18.1 have cp313 and cp314 wheels on the three platforms.
  - Source: https://pypi.org/pypi/{sentence-transformers,scikit-learn,scipy}/json, read 2026-12-26; uv pip compile --extra memory
- **D17** (verified; check: confirmed) The other compiled packages in the 3.13 and 3.14 resolutions also have cp313 and cp314, abi3 or py3 wheels for each platform they apply to: aiohttp, cffi, charset-normalizer, coverage, frozenlist, hf-xet, kernels, librt, lupa, markupsafe, meteorjson, multidict, mypy, outlines-core 0.2.14, pillow 13.0.0, propcache, protobuf, psutil, pyyaml, regex, rpds-py, ruff, uuid-utils, wrapt, xxhash, yarl, zstandard and others. websockets 14.2 has no cp314 wheel, only the pure-Python py3-none-any one; it is the version chosen whenever 'google' is installed. websockets 17.4 (serve alone) has cp314 wheels.
  - Source: Same PyPI file lists; wheels-only resolution in D3; 2026-12-26
- **D18** (verified; check: confirmed) Versions held back by an older Python can lack 3.14 wheels: numpy 2.2.6 and scipy 1.15.3 (the newest for 3.10) have cp313 but no cp314 wheels. outlines-core 0.1.26 has cp312 but no cp313 or cp314 wheels; 0.1.17 has cp313 but no cp314.
  - Source: https://pypi.org/pypi/{numpy,scipy,outlines-core}/json, read 2026-12-26
- **D19** (verified; check: confirmed) Free-threaded 3.14t is less covered: grpcio 1.86.1, orjson 3.13.0, safetensors 0.8.0, outlines-core 0.2.14, zstandard 0.26.0, meteorjson 3.13.0 and pywin32 312 have no cp314t wheel.
  - Source: Same PyPI file lists, 2026-12-26
- **D20** (verified; check: confirmed) macOS version matters more than the Python version. uv's --python-platform aarch64-apple-darwin assumes macOS 13. With that target, wheels only: 'mlx' does not resolve on any Python 3.10-3.14 (no usable mlx wheel for macosx_13_0_arm64); 'runtime' gets torch 2.11.0 on all; outlines is 1.1.1 on 3.10-3.12, 0.1.7 on 3.13 and 0.0.41 on 3.14. With a macOS 14 target all of these go away: torch 2.16.0, outlines 1.3.3 and mlx-lm 0.32.2 on 3.11-3.14. mlx 0.33.0 is chosen only from a macOS 15 target; on 14 it is 0.32.5. The torch 2.16.0 cp314 macOS wheel is tagged macosx_14_0_arm64.
  - Source: uv pip compile with and without MACOSX_DEPLOYMENT_TARGET=14.0/15.0/26.0; error text of the mlx run; PyPI torch file list. 2026-12-26
- **D21** (verified; check: wrong) Direct dependencies whose newest release inside cantus's bounds already dropped 3.10 (first release without 3.10): accelerate 1.16.0 (2026-11-16), fastapi 0.162.6 (2026-11-13), mlx-lm 0.32.0 (2026-10-01), pydantic-settings 2.16.0 (2026-10-14), torch 2.15.0 (2026-10-28), transformers 5.21.0 (2026-10-26), uvicorn 0.55.0 (2026-11-28), websockets 17.0 (2026-07-29). Outside cantus's upper bounds: google-genai 2.34.0 (2026-10-29), langchain-core 1.8.0 (2026-11-11), mcp 2.4.0 (2026-12-18). openhands has required exactly 3.12 since 1.0.0.
  - Source: requires_python per release at https://pypi.org/pypi/<name>/json, non-yanked, non-prerelease, read 2026-12-26
  - Check: The last sentence is false: on PyPI openhands 1.0.0, 1.0.1 and 1.2.0 declare >=3.12; ==3.12.* starts at 1.3.0 (2025-11-26). All the other releases and dates in the claim match PyPI.
- **D22** (verified; check: confirmed) Counting transitive packages, 44 of 176 resolved packages have dropped 3.10. 6 have dropped 3.11: airportsdata 20261030, networkx 3.7 (2026-09-21), numpy 2.5.0 (2026-06-21), rpds-py 2026.12.2 (2026-12-24), scikit-learn 1.10.0 (2026-12-09), scipy 1.18.0 (2026-06-19). None has dropped 3.12.
  - Source: Script over the PyPI JSON of all packages in the non-openhands resolutions, 2026-12-26
- **D23** (verified; check: confirmed) Effect today in the supply-chain set on Linux x64: 3.10 gets older versions than 3.12 for many packages (e.g. torch 2.14.1 vs 2.16.0, transformers 5.20.2 vs 5.27.1, fastapi 0.162.5 vs 0.168.5, numpy 2.2.6 vs 2.5.5, pillow 12.3.0 vs 13.0.0). 3.11 differs from 3.12 only in networkx, numpy (2.4.6 vs 2.5.5), rpds-py, scikit-learn and scipy. In the CI test set 3.11, 3.12, 3.13 and 3.14 resolve to the same versions.
  - Source: Comparison of uv pip compile outputs, 2026-12-26
- **D24** (verified; check: confirmed) Newest release inside cantus's bounds and its requires-python, core/serve/tui: pydantic 2.14.4 >=3.10; fastapi 0.168.5 >=3.11; uvicorn 0.58.0 >=3.11; pydantic-settings 2.16.4 >=3.11; httpx 0.29.0 >=3.10; pynacl 1.6.2 >=3.8; websockets 17.4 >=3.11; google-cloud-pubsub 2.44.1 >=3.10; textual 8.2.8 >=3.9,<4.0; rich 15.0.0 >=3.9; anyio 4.16.0 >=3.10; httpcore 1.0.9 >=3.8. For all of these it is also the newest release at all.
  - Source: https://pypi.org/pypi/<name>/json, read 2026-12-26
- **D25** (verified; check: confirmed) Same for runtime/memory/mlx/huggingface/dev: torch 2.16.0 >=3.11; transformers 5.27.1 >=3.11; accelerate 1.16.0 >=3.11; bitsandbytes 0.51.0 >=3.10; outlines 1.3.3 >=3.10,<3.14; rank-bm25 0.2.2 none declared; sentence-transformers 6.3.0 >=3.10; mlx-lm 0.32.2 >=3.11; smolagents 1.26.2 >=3.10; pytest 9.2.0 >=3.10; pytest-cov 7.1.0 >=3.9; pytest-recording 0.15.0 >=3.10; respx 0.23.1 >=3.8; cryptography 51.0.1 >=3.9 (not 3.9.0/3.9.1); mypy 2.5.0 >=3.10; ruff 0.17.8 >=3.7; pyyaml 6.0.5 >=3.10. Each is also the newest release at all.
  - Source: https://pypi.org/pypi/<name>/json, read 2026-12-26
- **D26** (verified; check: confirmed) Dependencies that cantus's upper bounds hold on an older major line (in-bound newest -> newest at all): openai 1.109.1 (2025-09-24, >=3.8) -> 3.76.1 (>=3.10); anthropic 0.125.0 (2026-08-19, >=3.9) -> 2.25.0 (>=3.10); google-genai 0.8.0 (2025-01-30, >=3.9) -> 3.12.0 (>=3.11); groq 0.37.1 (2025-12-04, >=3.9) -> 1.7.0 (>=3.10); mcp 1.30.0 (2026-09-07, >=3.10) -> 2.4.1 (>=3.11); langchain-core 0.3.86 (2026-05-07, >=3.9,<4) -> 1.9.6 (>=3.11,<4); dspy-ai 2.6.27 (2025-06-03, >=3.9) -> 3.5.1 (>=3.9), though dspy-ai 2.6.27 still pulls dspy 3.5.1. None of the in-bound versions excludes 3.13 or 3.14.
  - Source: https://pypi.org/pypi/<name>/json and uv pip compile outputs, 2026-12-26
- **D27** (inferred; check: confirmed) google-genai 0.8.0 was released on 2025-01-30, before Python 3.14 came out in 2025, so its authors cannot have tested that release on final 3.14. It does import on 3.14.3 (D9).
  - Source: Release date from https://pypi.org/pypi/google-genai/json; 3.14 release year as stated in outlines issue #2118; read 2026-12-26
- **D28** (verified; check: confirmed) Upper bounds that exist elsewhere but allow 3.14: dspy 3.5.1 <3.16; gepa 0.1.4 <3.15; triton 3.9.0 <3.16; litellm 1.115.1 <3.16 and agent-client-protocol 0.8.1 <3.15 (both only via openhands). In the resolved versions, outlines and openhands are the only packages whose requires-python excludes 3.14; for 3.13 it is only openhands, plus the old outlines 1.1.1 that the macOS 13 target selects on 3.10-3.12.
  - Source: requires_python of all resolved versions, PyPI JSON, 2026-12-26
- **D29** (verified; check: confirmed) Comments in pyproject.toml say the PyNaCl and grpcio wheels cover CPython 3.10-3.13. Today both also cover 3.14 (pynacl 1.6.2 abi3, grpcio 1.86.1 cp314) on Windows x64, macOS arm64 and Linux x64.
  - Source: pyproject.toml comments in the 'serve' extra; https://pypi.org/pypi/{pynacl,grpcio}/json, read 2026-12-26
- **D30** (verified; check: confirmed) A universal 'uv lock' of the current pyproject.toml succeeds (513 packages) and locks outlines 1.3.3 as the only outlines version. The lock file was deleted after the check.
  - Source: uv lock --python 3.12 in the clone, exit 0, 2026-12-26
- **D31** (verified; check: confirmed) README and the desktop quickstart currently say Python 3.10 or newer works and recommend 3.11 or newer, because some dependencies no longer publish security fixes for 3.10.
  - Source: README.md:40; docs/quickstart-desktop.md:9

Not found out:

- Whether the cantus test suite passes on 3.13 or 3.14: it was not run in this dependency study.
- Whether the installs work on real Windows and Linux machines or on Colab: those platforms were only resolved (uv --python-platform, pip --platform); real installs and imports were done on macOS arm64 only.
- Whether bitsandbytes 4-bit loading, torch CUDA, or generation with transformers or mlx-lm works on 3.13 or 3.14: nothing was run beyond imports, and no GPU was available.
- Which Python version Colab runs today, and which preinstalled packages it would conflict with: not examined here.
- When outlines will allow 3.14 and when openhands will allow 3.13: no date found. The outlines issue has no comments. I did not search the OpenHands issue tracker.
- Whether outlines 1.3.3 works fully on 3.14 beyond import; upstream does not declare support.
- Whether the openhands adapter works with openhands 1.16.0 on 3.12: the extra was not installed, only the wheel contents of the openhands packages were listed.
- Which macOS versions the students' computers have; D20 shows that macOS 13 changes the result more than the Python version does.
- Not every macOS extra was re-resolved with the macOS 14+ target: openai, anthropic, google, groq, ollama, omlx, providers, tui and security alone were resolved only with uv's default macOS 13 target, where they succeeded.
- The versions are a snapshot of PyPI on 2026-12-26; no exclude-newer date was set, so a later rerun can differ.

## Test runs

- **T1** (verified; check: confirmed) Test set-up: a fresh clone of main at commit 1d5e8e4 (2026-12-26), cantus-agent 0.7.1, on macOS arm64. Interpreters: CPython 3.11.14, 3.12.12 (baseline), 3.13.11 and 3.14.3 (the Homebrew build). uv 0.11.21 listed 3.13.14 and 3.14.6 as newer patch releases; those were not tested.
  - Source: git log -1; <venv>/bin/python -VV; uv python list (run 2026-12-26)
- **T2** (verified; check: confirmed) The extras CI installs (dev, serve, providers, tui, huggingface) installed from wheels only on 3.11, 3.12, 3.13 and 3.14. All four environments hold the same 85 packages at the same versions, so differences between runs come from the interpreter, not from dependency versions. Examples: pydantic 2.14.4, pydantic-core 2.50.5, fastapi 0.168.5, grpcio 1.86.1, pynacl 1.6.2, cryptography 51.0.1, textual 8.2.8, google-genai 0.8.0, openai 1.109.1, pytest 9.2.0.
  - Source: uv pip install --only-binary :all: --no-binary cantus-agent -e './cantus[dev,serve,providers,tui,huggingface]' : rc=0 for each version; diff of 'uv pip freeze' against 3.12 is empty for 3.11, 3.13 and 3.14
- **T3** (verified; check: confirmed) Full pytest suite, run in five parts, 4834 results per version, no failures and no errors on any version. 3.11: 4781 passed, 53 skipped. 3.12: 4826 passed, 8 skipped. 3.13: 4829 passed, 5 skipped. 3.14: 4829 passed, 5 skipped. There is therefore no failure to attribute to cantus, a test or a dependency.
  - Source: python -m pytest -q --no-cov -p no:cacheprovider, parts: tests/serve; tests/tui; tests/providers+adapters+env; tests/docs; the rest. Per part (serve/tui/providers/docs/rest) passed: 3.11 1311/1415/249/568/1238; 3.12 1311/1459/249/569/1238; 3.13 1311/1459/249/569/1241; 3.14 1311/1459/249/569/1241; rc=0 each. Totals are sums of these.
- **T4** (verified; check: confirmed) Skips. On all four versions the same 5: mlx_lm, rank_bm25, sentence_transformers and socksio not installed, cloudflared not installed. On 3.11 and 3.12 also 3 for copy.replace (exists from 3.13). On 3.11 also 44 for eager tasks (3.12+) and 1 for PEP 701 f-strings (3.12+). So 3.13 and 3.14 run more of the suite than the versions CI tests now.
  - Source: pytest -rs lines: tests/legacy/test_w04_w05_w07_events.py:396, tests/tui/held.py:183, tests/docs/test_parity.py:234, tests/integration/test_mlx_smoke.py:14, tests/integration/test_tunnel_smoke.py:29, tests/test_memory.py:37 and :44, tests/tui/test_client_answers.py:649
- **T5** (verified; check: confirmed) Deprecation warnings in the suite are the same on 3.12 and 3.14: one from a dependency's API (websockets ConnectionClosed.code, deprecated in websockets 13.1, seen in tests/serve/channels/test_realtime_gateway.py::test_heartbeat_ack_miss), and cantus's own CantusDeprecationWarning for the old Skill names. No Python 3.13 or 3.14 language or standard-library deprecation appeared in pytest's warning summaries.
  - Source: grep Warning in the pytest logs of 3.12 and 3.14: identical counts
- **T6** (verified; check: confirmed) On 3.12 and 3.14, importing cantus.serve, cantus.tui.app, cantus.config, cantus.adapters.huggingface and the Google Chat and Discord channels works with DeprecationWarning turned into an error. 'import cantus' works with every warning turned into an error on 3.11, 3.12, 3.13 and 3.14.
  - Source: python -I -W error::DeprecationWarning -c 'import ...' -> ok; python -I -W error -c 'import cantus' -> ok 0.7.1
- **T7** (verified; check: wrong) Only in runs on 3.13.11, pytest sometimes reported 'Exception ignored in _SelectorTransport.__del__ ... TypeError: NoneType object is not iterable', raised in the standard library (asyncio/base_events.py line 303, _detach). It is a warning, not a failure, and it is intermittent: 2 warnings in the full TUI run; tests/tui/test_no_secret.py alone gave 3 warnings once and none the second time. The same file run once more on 3.12 and on 3.14 gave none.
  - Source: pytest tests/tui on 3.13: '1459 passed, 1 skipped, 2 warnings'; test_no_secret.py: '497 passed, 3 warnings', then '497 passed'; 3.12 and 3.14: '497 passed'
  - Check: Only the location is wrong; the rest holds. The log traceback shows the TypeError raised at base_events.py line 308 in _wakeup ('for waiter in waiters'); line 303 in _detach is only the caller. I ran test_no_secret.py 4 times per version: the warning appeared in 2 of 4 runs on 3.13.11 and in none on 3.12 or 3.14. The 3.14.3 source has the same _detach/_wakeup code, so its absence on 3.14 is an observation, not proof of a fix.
- **T8** (verified; check: confirmed) ruff 0.17.8 and mypy 2.5.0 pass on 3.11, 3.12, 3.13 and 3.14. mypy finds no issues in 93 source files, both with the configured python_version 3.10 and with --python-version set to each interpreter's version.
  - Source: ruff check . -> 'All checks passed!'; mypy cantus -> 'Success: no issues found in 93 source files'
- **T9** (verified; check: confirmed) The sdist and wheel build on each of the four versions, giving cantus_agent-0.7.1-py3-none-any.whl. The wheel installed alone (only pydantic as a dependency) runs 'cantus --help' with exit code 0 and the same output on all four. With the extras, 'cantus serve --help' and 'cantus tui --help' also exit 0.
  - Source: uv build --python <version>; cantus --help; diff of the help output against 3.12 is empty
- **T10** (verified; check: confirmed) The package metadata allows 3.13 and 3.14 today (Requires-Python >=3.10, no upper bound), but the classifiers name only 3.10, 3.11 and 3.12.
  - Source: pyproject.toml requires-python and classifiers; METADATA of the wheels built on 3.12 and 3.14
- **T11** (verified; check: wrong) cantus reads annotations at run time in one place of its own code: build_args_model_from_callable calls inspect.signature and passes the annotations to pydantic create_model. Tool, Analyzer and Validator use it. cantus calls neither typing.get_type_hints nor annotationlib. pydantic itself reads the annotations of the 11 BaseModel classes in cantus/serve/introspection.py; all 11 produced a JSON schema on the four versions.
  - Source: cantus/protocols/_common.py:53-72; callers tool.py:78 and :143, analyzer.py:35 and :81, validator.py:59 and :113; grep over cantus/ for get_type_hints, annotationlib, __annotations__: no match; script hints.py: 'pydantic models 11'
  - Check: The count or location of the pydantic classes is wrong. cantus/serve/introspection.py defines 10 BaseModel classes (lines 51-125). The 11th that hints.py counts is cantus.config.Settings (BaseSettings, config.py:185). The rest holds: build_args_model_from_callable at _common.py:53-72, the callers listed, no use of get_type_hints or annotationlib, and all 11 schemas built on the four versions.
- **T12** (verified; check: confirmed) Student-like code without the __future__ import and with types that already exist gives the same tool schema on 3.11, 3.12, 3.13 and 3.14: int and str, defaults, list, dict, 'str | None', Literal, and class-based Tools.
  - Source: script ann.py, cases A, F, H, J, L: identical output on the four versions
- **T13** (verified; check: confirmed) Some code that fails on 3.11-3.13 works on 3.14, without the __future__ import: a class-based Tool, Analyzer or Validator whose run() names a class defined further down, a pydantic model that names a model defined further down, and register_tool on a function whose parameter type is defined after the function. On 3.11-3.13 each raises NameError at the definition; on 3.14 the schema is correct.
  - Source: script ann.py, cases I and O; script ann2.py, 'Analyzer/Validator' and 'register_tool late'
- **T14** (inferred; check: confirmed) A student who writes such code on 3.14 can therefore meet a NameError when the same file runs on 3.13 or older. No case in these scripts worked on 3.12 and failed on 3.14.
  - Source: Follows from T12, T13 and T15; limited to the cases tried
- **T15** (verified; check: confirmed) With the @tool decorator, a parameter or return type that does not exist yet, or exists only under TYPE_CHECKING, raises NameError on all four versions. On 3.11-3.13 the traceback ends at the student's own line. On 3.14 the error starts at the decorator line and passes through cantus (tool.py, _common.py), inspect.py and annotationlib.py before it names the student's line. For a class-based Tool with a TYPE_CHECKING-only type, 3.14 accepts the class and raises NameError only when the Tool is created.
  - Source: script ann.py, cases B, C, K; script ann2.py, 'B frames' and 'class Tool TYPE_CHECKING'
- **T16** (verified; check: confirmed) An existing limit that does not depend on the Python version: with 'from __future__ import annotations', or with a quoted type name, a tool whose parameter uses Literal or the student's own class raises PydanticUserError ('not fully defined') when its schema is requested. It happens on 3.11, 3.12, 3.13 and 3.14 alike. Built-in types such as int still work.
  - Source: script ann.py, cases D, E, G, M: same result on the four versions
- **T17** (verified; check: confirmed) Calling typing.get_type_hints from outside on everything defined in the importable cantus modules fails with NameError for 33 objects on 3.11, 3.12 and 3.13 and for 35 on 3.14. The 33 name types imported only under TYPE_CHECKING, among them the public Agent and Agent.__init__. The 2 extra on 3.14 are the __new__ methods of the private classes cantus.config._Origin and cantus.tui.app._Selection. cantus itself never makes this call (T11).
  - Source: script hints.py: about 800 objects checked per version in 86 modules; 5 modules were skipped because their SDKs are not installed
- **T18** (verified; check: confirmed) For Windows, Linux and macOS arm64, the CI extras resolve from wheels only on 3.12, 3.13 and 3.14: 86 packages on Windows, 85 on Linux and on macOS arm64. This is a resolution on the Mac; nothing was installed or run on Windows or Linux.
  - Source: uv pip compile --only-binary :all: --python-platform windows|linux|aarch64-apple-darwin --python-version 3.12|3.13|3.14: rc=0 for all nine
- **T19** (verified; check: confirmed) On macOS arm64 the other extras also resolve from wheels only on 3.12, 3.13 and 3.14: runtime, memory, mcp, langchain, dspy and mlx. The versions checked on 3.12 and 3.14 are equal (torch 2.16.0, transformers 5.27.1, mlx-lm 0.32.2, langchain-core 0.3.86, mcp 1.30.0, dspy 3.5.1). This is a dry run: torch and MLX were not installed or run.
  - Source: uv pip install --dry-run --only-binary :all: 'cantus-agent[<extra>] @ <local wheel>'
- **T20** (verified; check: confirmed) The openhands extra is empty on 3.13 and 3.14, because its marker limits it to Python 3.12. On 3.12 it could not be resolved from wheels only: uv's message names func-timeout>=4.3.5. An install that allows source builds was not tried.
  - Source: pyproject.toml, extra openhands; dry run: 'Would make no changes' on 3.13 and 3.14, 'No solution found' on 3.12
- **T21** (verified; check: confirmed) Adapters with their real SDKs, 3.12 against 3.14: langchain and huggingface wrap and call a tool on both, without warnings. dspy fails on both with the same TypeError ("Tool.__init__() got an unexpected keyword argument 'signature'"), so it is not a Python-version problem. The mcp adapter imports on both; its functions were not called.
  - Source: script adapters.py in one environment per extra, 3.12.12 and 3.14.3
- **T22** (verified; check: confirmed) What CI runs today: pytest on ubuntu-latest only, with 3.10, 3.11 and 3.12; ruff and mypy on ubuntu-latest with 3.12. No workflow names Python 3.13 or 3.14.
  - Source: .github/workflows/test.yml:21-70; python-version lines of the other workflows (cross-platform-install.yml:35, release.yml:32, supply-chain.yml matrix): all "3.12"
- **T23** (verified; check: confirmed) On Windows and macOS, CI runs only the install smoke with Python 3.12: build the wheel, install it, import cantus, 'cantus serve --help', install serve, openai and runtime, check whether bitsandbytes is present, compare file names, and a negative import check. macOS also has a pip-audit job for the mlx extra on 3.12. Not covered on Windows or macOS: the pytest suite, a server that is really started, 'cantus tui' and the tui extra, the providers and huggingface extras, the documentation code blocks, and any Python other than 3.12.
  - Source: .github/workflows/cross-platform-install.yml:20-51; scripts/smoke_install.sh steps 0-8; .github/workflows/supply-chain.yml matrix
- **T24** (verified; check: confirmed) The install smoke runs on pushes to main and on version tags, but on a pull request only when pyproject.toml, MANIFEST.in, .gitattributes, scripts/smoke_install.sh or the workflow itself changes. Its latest runs on main succeeded.
  - Source: .github/workflows/cross-platform-install.yml:3-13; gh run list -w cross-platform-install.yml (read 2026-12-26)
- **T25** (verified; check: confirmed) The suite has platform-specific tests that CI does not reach. In tests/tui/test_client_answers.py some tests are marked macOS only, and CI's pytest runs on Linux only. The Ctrl-C test of 'cantus serve' is skipped on Windows, with the reason 'Windows ctrl-c handling tested separately'; no workflow runs such a test.
  - Source: tests/tui/test_client_answers.py:475-479; tests/cli/test_signal_handling.py:34-37; .github/workflows/*.yml
- **T26** (verified; check: confirmed) What students are told now: Python 3.10 or newer works, 3.11 or newer is recommended, because some dependencies no longer publish security fixes for 3.10. The text names neither 3.13 nor 3.14.
  - Source: README.md:40; README.zhTW.md:40; docs/quickstart-desktop.md:9; docs/site/quickstart-agent.md:9; docs/site/quickstart-desktop.md:9 and their zh-tw copies

Not found out:

- Windows and Linux: nothing was run there on any version. For 3.13 and 3.14 there is only a wheel resolution (T18), so behaviour such as Ctrl-C, console encoding, file permissions and the TUI on Windows is unknown.
- Local models on 3.13 and 3.14: torch, transformers, bitsandbytes, outlines and mlx-lm were resolved but not installed or run, and no Gemma or Ollama model was used. scripts/smoke_install.sh was not run on 3.14, because it downloads several GB.
- Python 3.10, the present minimum, was not run in this task, and I did not look up which dependencies have dropped it.
- Newest patch releases 3.13.14 and 3.14.6, the python.org and uv builds of 3.14, and the free-threaded builds were not tested. 3.14 was tested with the Homebrew build of 3.14.3 only.
- The cause of the intermittent asyncio warning on 3.13.11 (T7) was not traced, and I did not check whether a later 3.13 patch release removes it.
- The five skipped tests (mlx_lm, rank_bm25, sentence_transformers, socksio, cloudflared) were not run on any version. The real MCP SDK was only imported.
- Which Python version Google Colab uses today was not checked in this task. It decides how much T14 matters.
- Coverage was turned off (--no-cov) and uv was used in place of pip, so the runs are not identical to the CI commands. The VitePress documentation build was not run; it uses Node, not Python.

## Cost in the repository

- **C1** (verified; check: confirmed) Package metadata names Python versions in these places: requires-python ">=3.10" (line 10); classifiers 3.10, 3.11 and 3.12 only, with no 3.13 or 3.14 (lines 21-23); the openhands marker python_version >= '3.12' and < '3.13' (line 112); mypy python_version = "3.10" (line 281); comments (lines 104-109, 129, 145, 229). [tool.ruff] sets no target-version; its rule set is E4, E7, E9, F, without pyupgrade.
  - Source: git show origin/main:pyproject.toml (origin/main = 1d5e8e4, 2026-12-26), read 2026-12-26
- **C2** (verified; check: confirmed) uv.lock is not in the repository; it is gitignored. CI resolves dependencies afresh, so a version change has no tracked lock diff.
  - Source: .gitignore:106; `git show origin/main:uv.lock` fails with 'path does not exist'; .proj.specs/0002-serve-hardening/review/retrospective.md:85-90
- **C3** (verified; check: confirmed) Workflows that set a version: test.yml:52 runs pytest on 3.10, 3.11, 3.12 (Ubuntu only) and :33 runs lint and mypy on 3.12; cross-platform-install.yml:31,35 uses 3.12 on Ubuntu, macOS and Windows; release.yml:32 uses 3.12; supply-chain.yml:45,102,143 uses 3.12 for all three pip-audit groups. repo-hygiene.yml sets no version and uses the runner's python3 (3.11+ needed). No CI job uses 3.13 or 3.14.
  - Source: git grep and git show of origin/main:.github/workflows/*, read 2026-12-26
- **C4** (verified; check: confirmed) Reason recorded in May 2026 for stopping CI at 3.12: the openhands extra is limited to >=3.12,<3.13 and openhands published no 3.13 wheels. The newest openhands on PyPI is 1.16.0 with requires_python ==3.12.*, so that limit still holds. The test job does not install the openhands extra (it installs dev, serve, providers, tui, huggingface).
  - Source: CHANGELOG.md:383 ([0.4.2]); https://pypi.org/pypi/openhands/json read 2026-12-26; test.yml install step
- **C5** (verified; check: confirmed) Student-facing minimum and recommendation ('3.10 or newer works; 3.11 or newer is recommended, because some dependencies no longer publish security fixes for 3.10') stands in 7 files: README.md:40, README.zhTW.md:40, docs/quickstart-desktop.md:9, docs/site/quickstart-agent.md:9, docs/site/quickstart-desktop.md:9 and the two zh-tw mirrors, line 9 each. The adapters page says openhands is Python 3.12 only, in both languages (docs/site/protocols/adapters.md:169 and its mirror).
  - Source: git grep on origin/main, 2026-12-26
- **C6** (verified; check: confirmed) The desktop quickstart creates the environment with plain `uv venv` and no --python, so the page does not choose a version. The 0.7.1 release review recorded this as finding F-7 (the pages recommend 3.11 without saying how to choose it); the user agreed to one sentence as a follow-up, and origin/main does not have it.
  - Source: docs/site/quickstart-desktop.md:20; .proj.specs/0000-maintenance/reports/T-0064/stage6.md:106; .proj.tickets/0000-maintenance/T-0064-release-v0-7-1.md:142
- **C7** (verified; check: confirmed) Other current texts that name a version: AGENTS.md:179 (Python 3.10+) and :187 (verify-project.py needs 3.11+); docs/guide.md:115 and docs/agents/runtime.md:211 (3.11+); scripts/verify-project.py:4; the kernel metadata version "3.10" in notebooks/admin_setup.ipynb:295 and task_template.ipynb:211. The wheel-matrix statement 'CPython 3.10-3.13' is in docstrings of 4 modules under cantus/serve/channels: _ed25519.py:20-23, _realtime.py:9, discord.py:18, googlechat.py:16.
  - Source: git grep on origin/main, 2026-12-26
- **C8** (verified; check: confirmed) Dated records also name versions: CHANGELOG.md:118, 244, 276, 288, 383, 462, 558; migration guides for 0.4.2, 0.4.3, 0.4.4, 0.4.6, 0.4.7 and 0.7.0; docs/research/2026-11-12-sync-run-wrapper.md; ADR-0016 lines 28-34, 51, 75. ADR-0017 leaves ADRs, research notes and past migration guides unchanged in the Tool rename; I found no such rule for a Python version change.
  - Source: git grep on origin/main, 2026-12-26; docs/adr/0017-rename-skill-to-tool.md, 'Scope of the rename'
- **C9** (verified; check: confirmed) Tests that pin the version text: tests/test_distribution_config.py:56 asserts mypy python_version == "3.10" and :148 writes it into a fixture; tests/serve/channels/test_ed25519.py:186 asserts that the docstring contains 'CPython 3.10'. My search found no test that asserts requires-python, the classifiers, the CI matrix or the sentence on the install pages.
  - Source: git grep '3\.1[0-4]' origin/main -- tests; reading of tests/test_guardrail_config.py matches, 2026-12-26
- **C10** (verified; check: confirmed) cantus/ has no sys.version_info check, no import of exceptiongroup, tomli or typing_extensions, and no use of asyncio.timeout, TaskGroup or tomllib. So no runtime branch is chosen by a version number.
  - Source: git grep for these names on origin/main -- cantus, 2026-12-26
- **C11** (verified; check: confirmed) The one task per request in cantus/tui/client.py (_get, lines 364-389) exists because of 3.10: its docstring says 'In one task Python 3.10 cannot tell it from the deadline's, and would lose it'. The project's probe lost the outside cancellation in 200 of 200 forced runs on 3.10 with anyio 4.16.0 and in 0 on 3.11, 3.12 and 3.13; asyncio.timeout (3.11+) never lost one.
  - Source: origin/main:cantus/tui/client.py docstring (line 371); .proj.specs/0005-tui-availability/reports/T-0052/design-probes.md:23; mutations: T-0052 ticket line 87
- **C12** (inferred; check: confirmed) Estimate by reading, not tried: with a minimum of 3.11 the task per request could probably become one anyio scope or asyncio.timeout in the caller's task, removing roughly 15-25 lines. It is not a pure deletion: aclose() uses the table of running tasks and scopes, the code waits for the connection to close, and _fetch removes secrets from exceptions. The tests and the terminal scenarios of T-0052, T-0049 and T-0054 would have to run again. Minimums of 3.12, 3.13 or 3.14 free nothing more here.
  - Source: reading of origin/main:cantus/tui/client.py lines 300-460 and design-probes.md:23
- **C13** (verified; check: confirmed) Other version-related code in cantus/: _framing.py:9-13 has limits for macOS memory; T-0053 lowered them because 3.10 keeps memory from shorter lines (15,500 characters on 3.10, 17,300 from 3.11). _legacy_events.py:27-39 handles both dataclasses.replace frames ('obj' on 3.10-3.12, 'self' on 3.13+). _deprecation.py:195-228 handles two private names of the warnings module and its lock, which the T-0007 security record ties to 3.14.
  - Source: origin/main files at those lines; .proj.specs/0005-tui-availability/reports/T-0053/test-plan.md:135 and stage6.md:177; .proj.specs/0001-tool-rename-phase-one/review/security-T-0007.md:24,108
- **C14** (inferred; check: wrong) What a higher minimum would allow in cantus/, by reading. 3.11: simplify the client task (C12); the _framing.py limits must stay for h11 and could at most be raised. 3.12: nothing further found. 3.13: drop the 'obj' branch in _legacy_events.py, one expression; that module belongs to the alias period and is due to go with alias removal anyway. 3.14: possibly drop the old warnings name in _deprecation.py, a few lines, also alias-period code. Total for any choice: tens of lines, not hundreds.
  - Source: reading of the files in C11 and C13; ADR-0017 on alias removal
  - Check: The 3.13 item is undercounted. The same 'obj' fallback stands in two places: cantus/core/_legacy_events.py:37 and cantus/core/agent.py:119 (_both_keywords_allowed), not one expression in one module. The overall size (tens of lines) still holds.
- **C15** (verified; check: confirmed) Tests that depend on a version: 5 modules skip completely below 3.11 for tomllib (test_collaboration_workflow, test_distribution_config, test_guardrail_config, test_pyproject_extras_conflicts, tui/test_tui_extra), and 4 cases of docs/test_install_pin.py; eager-task cases need 3.12 (tests/tui/held.py:182); one f-string test needs 3.12 (docs/test_parity.py:235); three copy.replace cases need 3.13 (legacy/test_w04_w05_w07_events.py:396); test_no_secret.py:336-341 falls back to exceptiongroup on 3.10.
  - Source: git grep 'version_info|importorskip("tomllib|exceptiongroup' origin/main -- tests, 2026-12-26
- **C16** (verified; check: confirmed) Latest main CI run, all green: 3.10: 4662 passed, 70 skipped, 11m37s; 3.11: 4773 passed, 61 skipped, 12m15s; 3.12: 4818 passed, 16 skipped, 13m59s. The five tomllib modules hold 107 cases that never run on 3.10. 44 eager-task cases are skipped on 3.10 and 3.11, and the 3 copy.replace cases on all three versions, so CI never runs them.
  - Source: `gh run view 51892182473 -R schola-cantorum/cantus --log` (commit 1d5e8e4, 2026-12-26), counts by grep
- **C17** (inferred; check: confirmed) Each added Python version adds one Ubuntu job of about 12-15 minutes per pull request, in parallel with the others. With 3.13 in CI the 3 copy.replace cases would run there for the first time.
  - Source: job times of run 51892182473; tests/legacy/test_w04_w05_w07_events.py:396
- **C18** (verified; check: confirmed) The project already uses 3.13 outside CI. Stage-8 and full-suite records are mostly on 3.13.11 on macOS arm64 (for example 3783 passed, 4 skipped in T-0053; T-0055 and T-0066). The Colab runs of 2026-11 ran on Python 3.13.16. Epic 0005's spec sets its terminal harness to 3.13 unless a criterion says otherwise.
  - Source: .proj.tickets/0005-tui-availability/T-0053-answer-size-limit.md:106; .proj.specs/0001-tool-rename-phase-one/reports/T-0020-colab/summary-branch.json:8; .proj.specs/0005-tui-availability/spec.en.md:150
- **C19** (verified; check: wrong) Evidence on 3.14 in the repository is narrow: interrupt and event-loop probes for the run() wrapper on 3.10-3.14, h11 limits measured on 3.10-3.14, and reviewer notes on the warnings module. I found no record of the full cantus test suite on 3.14.
  - Source: docs/research/2026-11-12-sync-run-wrapper.md:5,31,41; .proj.specs/0005-tui-availability/reports/T-0053/stage6.md:177; search of .proj.specs and .proj.tickets on origin/main, 2026-12-26
  - Check: Evidence on 3.14 is much wider than listed. Epic 0001 tickets record test modules passing on 3.14: T-0007:211, T-0008:164, T-0010:201, T-0011:107 (137 tests), T-0012:198 (407), T-0013:133, T-0014:139, T-0017:177 (tests/docs 181 passed), T-0019:223 (357 checks), T-0020:223 (375 passed). Only the last part, no full-suite record on 3.14, holds: I found none either.
- **C20** (verified; check: confirmed) The Charter lists as contract surface: public symbols, seam interfaces, CLI flags, HTTP endpoints and settings fields. Changing them takes the full pipeline plus a CHANGELOG entry and a migration guide. The supported Python versions are not in that list. The Charter asks for Windows, macOS (Apple Silicon) and Linux with uv, and names no Python version.
  - Source: origin/main:AGENTS.md:49-56
- **C21** (verified; check: confirmed) A change that alters neither runtime behaviour of cantus/ nor its public API may take the lightweight path (skip stages 2, 3 and 7), but changes to workflows, dependencies or guard scripts still get the stage 7 security review. Merging into main needs the user's approval for that change.
  - Source: origin/main:AGENTS.md:98-102 and hard rule 6 (:135-139); docs/agents/workflow.md:250-256
- **C22** (inferred; check: confirmed) By these rules, adding 3.13 or 3.14 to CI and the classifiers fits the lightweight path plus stage 7. Raising requires-python is a grey area: it is not in the contract list, yet users of a dropped version can no longer install new releases, so the user would have to say whether it counts as contract surface. Rewriting client.py afterwards touches runtime code and does not fit the lightweight path.
  - Source: reading of AGENTS.md:49-56, :98-102 and workflow.md:250-256
- **C23** (verified; check: wrong) ADR-0013 requires four things before any PyPI release: security-review over the full diff since the last tag, a release evidence report, the signed manual checklist, and a green three-OS install smoke. It names no Python version. The smoke runs on 3.12 only, so today it does not test the recommended or the minimum version on Windows or macOS.
  - Source: docs/adr/0013-release-gate.md; .github/workflows/cross-platform-install.yml:31-35
  - Check: The four gates and the 3.12-only smoke are right, but the conclusion is not: the recommendation is '3.11 or newer' (README.md:40), and 3.12 is in that range. So the smoke does test a recommended version on Windows and macOS; what it leaves out is the minimum 3.10, as well as 3.11 and 3.13+.
- **C24** (verified; check: confirmed) ADR-0017 says nothing on Python versions. It sets the epic order: 0003-async-core, then 0004-async-surfaces, a conditional Gemma epic, the OQ-011 worker epic, then tool calling and the rest, with alias removal later. It expects the async-core work to ship as v0.8.0.
  - Source: docs/adr/0017-rename-skill-to-tool.md, Consequences and Amendment (2026-12-05)
- **C25** (verified; check: confirmed) The project recorded the 3.10 question as open: 'Raising the caps, dropping 3.10 or auditing it is not decided' (2026-12-23). The same day the user decided to recommend 3.11 or newer on the install pages while '3.10 stays supported'. OPEN-QUESTIONS.md has no entry for it; it only notes at :570-571 that the test matrix and pip-audit stop at 3.12.
  - Source: .proj.tickets/0000-maintenance/T-0064-release-v0-7-1.md:47,57; .proj.specs/OPEN-QUESTIONS.md:570-571 and its list of OQ headings
- **C26** (verified; check: confirmed) Epic 0002's retrospective says CI installs without a lock and a 3.10 failure appeared only in CI. Its proposal P-12, marked 'adopt' as a recommendation, is to run changed tests on 3.10 with fresh dependencies before each push that changes cantus/. On origin/main workflow.md's 'Before every push' does not contain that step yet.
  - Source: .proj.specs/0002-serve-hardening/review/retrospective.md:85-90,182; docs/agents/workflow.md:227-229
- **C27** (verified; check: confirmed) pip-audit runs only on 3.12, and the CHANGELOG says it does not cover 3.10. On 3.10 the project found, on 2026-12-23, versions with known weaknesses because the fixes need 3.11+: pillow 12.3.0 (44 records, 5 critical, 24 high), filelock 4.1.0 (44) and transformers 5.20.2 (1), through the runtime, all, huggingface, memory and mlx extras. With only serve, tui, mcp, dspy or providers nothing was found.
  - Source: origin/main:CHANGELOG.md:118; .github/workflows/supply-chain.yml:45,102,143
- **C28** (verified; check: confirmed) Adding a Python version to pip-audit has its own upkeep: the acknowledgements are bound to exact package versions per group (orjson 3.13.0, pillow 13.0.0), and the job fails when another version is installed. The pillow entry is expected to fail once 13.1.0 is out, which upstream plans for 2027-01-02.
  - Source: .github/workflows/supply-chain.yml, matrix comments and the 'Audit installed dependencies' step, origin/main
- **C29** (verified; check: confirmed) Epic 0003-async-core already has 'CI matrix extension to Python 3.13 and 3.14 and to Windows' in scope, as a workflow change with stage 7. The user confirmed the requirement on 2026-12-05. It says nothing about dropping a version or changing the minimum. The epic has a requirement and one probe on its branch, but no spec or tickets there.
  - Source: origin/specs/0003-async-core (3801af8):.proj.specs/0003-async-core/requirement.md:3-4,134; git ls-tree of that branch
- **C30** (verified; check: confirmed) The planned background-loop runner has rules that depend on versions: poll with a short timeout so Ctrl-C works on Windows before 3.14; do not trust Thread.is_alive() before 3.13; chain SIGINT because of asyncio.Runner on 3.11+; test interrupts on 3.10 to 3.14. The Windows Ctrl-C probe passed on 3.10.11 and 3.13.17.
  - Source: docs/adr/0016-async-core-with-sync-run-wrapper.md:27-36,73-76; docs/research/2026-11-12-sync-run-wrapper.md:30,33,36; reports/windows-ctrl-c-probe/README.md on origin/specs/0003-async-core
- **C31** (inferred; check: confirmed) A higher minimum would simplify the runner only at the top end: 3.13 removes the is_alive reason, and 3.14 may remove the Windows reason for polling (the research marks that point as inferred and not run on Windows). 3.11 or 3.12 removes neither, but allows asyncio.timeout, TaskGroup and Runner in new code and drops one row from the test matrix.
  - Source: ADR-0016:27-36 and the 2026-11-12 research note, rows 33 and 36
- **C32** (inferred; check: confirmed) On timing: a change of the minimum costs least before 0003's spec is written, because the spec, traceability rows and test matrix would otherwise be written for 3.10 and changed later; v0.8.0 already carries breaking changes and a migration guide. For 0.7.2, ticket T-0057 is writing the CHANGELOG and guide now, and epic 0005's criteria and evidence include 3.10 (quit scenarios on 3.13 and 3.10), so a change there would reopen finished criteria. Adding versions to CI does not depend on either.
  - Source: 0003 requirement.md:28-29,134; .proj.tickets/0005-tui-availability/T-0057 (stage 8); .proj.specs/0005-tui-availability/spec.en.md:167,178
- **C33** (verified; check: confirmed) Releases on PyPI with their age on 2026-12-26 (UTC upload dates): 0.4.2 2026-05-20, 220 days; 0.4.3 2026-05-20, 220; 0.4.4 2026-05-27, 213; 0.4.7 2026-05-28, 212; 0.5.0 2026-05-29, 211; 0.6.0 2026-09-05, 112; 0.7.0 2026-11-29, 27; 0.7.1 2026-12-23, 3. All eight have requires_python >=3.10 and none is yanked.
  - Source: https://pypi.org/pypi/cantus-agent/json read 2026-12-26; day counts calculated
- **C34** (verified; check: confirmed) No release has changed the supported versions. All 20 version tags from v0.1.0 (2026-05-10) to v0.7.1 have requires-python >=3.10 and classifiers 3.10-3.12. mypy's python_version = 3.10 came with v0.3.5, the CI matrix 3.10-3.12 with v0.4.2, and both are unchanged since. 0.7.1 added the advice to use 3.11 or newer. So there is no earlier example of how cantus drops or adds a version.
  - Source: loop of `git show <tag>:pyproject.toml` and test.yml over all v* tags, 2026-12-26; `git log -S'3.11 or newer is recommended'` gives a9a4173 (0.7.1)
- **C35** (verified; check: confirmed) main has no branch protection and no rulesets, so no required check names such as 'pytest on Python 3.10' have to be changed when the matrix changes.
  - Source: `gh api repos/schola-cantorum/cantus/branches/main/protection` returned 404 'Branch not protected'; `/rulesets` returned []; 2026-12-26
- **C36** (inferred; check: confirmed) Rough size of the edits, by reading. Adding 3.13 or 3.14 to support: test.yml and the classifiers, plus the 4 docstrings if 3.14 is claimed, and optionally the smoke and audit jobs. Raising the minimum: also requires-python, mypy's version with 2 test places, 1 docstring test, the 7 install texts in two languages, AGENTS.md, the pyproject comments, the skips for tomllib and exceptiongroup, a CHANGELOG entry and a migration note. A change of the recommendation alone: the 7 install texts.
  - Source: sum of C1, C3, C5, C7, C9 and C15

Not found out:

- The phrase 'whether Python 3.10 stays or gets its own audit' is not in epic 0002's retrospective on origin/main, nor in the tracked Markdown of the branches I searched. The nearest record is T-0064:47 (see C25).
- Whether the full cantus suite passes on 3.14, or on 3.13 on Linux and Windows: I ran no tests, and found no record of either. CI's tests run on Ubuntu only, so the suite on Windows is not recorded there for any version.
- Whether raising the minimum counts as a contract-surface change under the Charter: the rules do not say. The user has to decide.
- How many lines would really go from cantus/tui/client.py with a minimum of 3.11: estimated by reading only, no prototype.
- Whether the pip-audit groups are clean on 3.13 or 3.14: not run. The project's 3.10 findings date from 2026-12-23 and I did not resolve them again.
- How many students use each Python version: not studied here. Wheel availability of dependencies on 3.13 and 3.14 and Colab's current default version were also not checked in this part; the Colab version in C18 is from November 2026.
- Local, unpushed branches or notes of other sessions may hold newer decisions on epics 0003 and 0004; for 0003 I read the pushed branch, last changed 2026-12-05.
