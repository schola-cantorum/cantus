# T-0036 test plan

Ticket: `.proj.tickets/0002-serve-hardening/T-0036-install-hints-cantus-agent.md`. Spec row TR-65
(AC-11) and the hint part of TR-66 (AC-12) from `traceability.md`; carried findings R2-F3, V2-F9
(P1), C2-19, R2-F15 (P2), and C2-20 / V2-F17 (hint part) from `review/round-2.md`; shared rules in
`ticket-rules.md`. Contract decisions D1–D25 are in `reports/T-0037` to `reports/T-0040`; this
ticket continues the numbering (D26–D32).

Stage 5 entry: T-0031 is `done` on `main`; this branch starts at `3ac4c51` (#92, checked
2026-12-12).

The `harness-challenger` gate ran on the first draft on 2026-12-12 (verdict: conditional). This
revision takes O1–O4, A7, A9–A11, G1–G10 and X3, X4; it rejects X2 B′, the two-line format and X6,
with reasons given to the user. The user decided the same day, taking every recommendation: O1 by
X1 (D32), D26 B, D28 A, D29 A, D30 B, and G10/X5 as a separate `0000-maintenance` ticket (marked
"user, 2026-12-12"). This revision was not sent through the challenger a second time (the user's
choice). Approved by the user in conversation on 2026-12-12, with the decisions and rows below
unchanged.

Measured on this branch's base before drafting (2026-12-12):

- `git grep` for `cantus[` not preceded by `cantus-agent`, and for `install cantus` without
  `-agent`, finds 55 lines in 20 files under `cantus/`. The only tracked non-`.py` file under
  `cantus/` is `py.typed`.
- In a fresh `uv venv` with this branch's package installed without extras, `cantus serve
  --registry-import x:y` and `cantus tui` both end in `ModuleNotFoundError: No module named
  'pydantic_settings'` with a traceback, from `cantus/cli.py:29` (`from pydantic_settings import
  SettingsError`, added by T-0038, `7bafc69`, #88; not released). Line 31 (`from cantus.config
  import …`, older) would raise H1's `ImportError` with a traceback if line 29 were removed. No
  hint H3, H4 or H5 is reachable in a base or a `[tui]`-only install.

## Readings this ticket states (the frozen spec is not edited, ticket-rules §1)

- **AC-11 and TR-65 "`pip install 'cantus-agent[<extra>]'`"** are read with double quotes, as the
  ticket adjudicated (R2-F3): single quotes fail in Windows `cmd.exe`; double quotes work in
  `cmd.exe`, PowerShell, bash and zsh and match the existing docs (`protocols/serve.md:14`).
- **"Install hint"** (V2-F9) is read as text under `cantus/` that tells the reader a command that
  installs cantus or one of its extras: raised in an exception, printed by the CLI (help text
  included), or stated in a docstring or a comment, quoting such a message included. Any other
  mention of the distribution name with an extras bracket is a **mention** (D29).
- **AC-11's scan** ("no `cantus[` outside `cantus-agent[`") is read to cover the extra-less form
  (`pip install cantus`) too, with the pattern `tests/docs/test_install_pin.py` uses for pages.
- **The ticket's Stage 8** ("`cantus serve` prints the new hint" in a venv without the `serve`
  extra) needs D32: without it the CLI fails before any hint.

## Inventory (TR-65's explicit site list)

**Raised or printed hints** — one positive test case each, the full message compared:

| Id | Site (at `3ac4c51`) | Raised / printed | Extra | How the test triggers it |
|---|---|---|---|---|
| H1 | `cantus/config.py:26-30` | `ImportError` at import | serve | block `pydantic_settings`, import `cantus.config` |
| H2 | `cantus/serve/__init__.py:16-19` | `ImportError` at import | serve | block each of `fastapi`, `uvicorn`, `pydantic_settings`, import `cantus.serve` |
| H3 | `cantus/cli.py:353-357` | stderr, exit 1 | serve | D32 seam: block the serve modules, re-import `cantus.cli`, `main(["serve", …])` |
| H4 | `cantus/cli.py:434-438` | stderr, exit 1 | tui | `import textual` fails, `main(["tui", …])` |
| H5 | `cantus/cli.py:137-141` | `cantus tui --help` description | tui | `main(["tui", "--help"])`, stdout |
| H6 | `cantus/adapters/dspy.py:19-22` | `ImportError` at import | dspy | block `dspy` |
| H7 | `cantus/adapters/mcp.py:19-22` | `ImportError` at import | mcp | block `mcp` |
| H8 | `cantus/adapters/mcp.py:51-55` (split across two literals) | `RuntimeError` | mcp | fake `mcp` module without `server`; call `_start_server` |
| H9 | `cantus/adapters/mcp.py:114-117` | `RuntimeError` | mcp | fake `mcp` module without `client`; call `_mcp_list_tools` |
| H10 | `cantus/adapters/langchain.py:20-23` | `ImportError` at import | langchain | block `langchain_core` |
| H11 | `cantus/adapters/openhands.py:21-24` | `ImportError` at import | openhands | block `openhands` |
| H12 | `cantus/adapters/huggingface.py:42-45` | `ImportError` at import | huggingface | block `smolagents` |
| H13 | `cantus/model/factory.py:85-88` | `ImportError` | openai (openai, nvidia, ollama, omlx), anthropic, google, groq, mlx | the adapter module import fails, `load_chat_model("<provider>/m")`, all 8 providers |
| H14 | `cantus/model/loader.py:129-132` | `RuntimeError` | runtime | block `torch`, call `_load_with_quant_config` |
| H15 | `cantus/protocols/memory.py:114-117` | `RuntimeError` | memory | block `rank_bm25`, `BM25Memory.recall` after one turn |
| H16 | `cantus/protocols/memory.py:145-148` | `RuntimeError` | memory | block `sentence_transformers`, `EmbeddingMemory._ensure_model` |
| H17 | `cantus/model/providers/mlx.py:26-32` | `ImportError` at import | mlx | block `mlx_lm`, import the module, on both branches of the platform check |

**Hint statements in docstrings and comments** — one positive test case each: a docstring is read
with `ast.get_docstring` from the file (no import, so no SDK is needed), a comment from its source
line; each must contain the listed text.

| Id | Site | After this ticket contains |
|---|---|---|
| P1 | `cantus/__init__.py:113` (comment) | ``pip install "cantus-agent[serve]"`` |
| P2 | `cantus/__init__.py` `__getattr__` docstring (:126, quotes the gate message) | ``pip install "cantus-agent[serve]"`` |
| P3 | `cantus/adapters/mcp.py` module docstring (:4) | ``pip install "cantus-agent[mcp]"`` |
| P4 | `cantus/adapters/mcp_server.py` module docstring (:10) | ``pip install "cantus-agent[mcp]"`` |
| P5 | `cantus/adapters/mcp_server.py:155` (comment) | ``pip install "cantus-agent[mcp]"`` |
| P6 | `cantus/adapters/huggingface.py` module docstring (:3-4, split over two lines) | ``pip install "cantus-agent[huggingface]"`` on one line |
| P7 | `cantus/model/factory.py` `load_chat_model` docstring (:70) | ``pip install "cantus-agent[<extras-group>]"`` (no braces: the docstring goes through `.format()` at import, `factory.py:95-98`) |
| P8 | `cantus/model/providers/nvidia.py` module docstring (:9) | ``pip install "cantus-agent[openai]"`` |
| P9 | `cantus/model/providers/ollama.py` module docstring (:22-23) | ``pip install "cantus-agent[openai]"`` and ``pip install "cantus-agent[ollama]"`` |
| P10 | `cantus/model/providers/omlx.py` module docstring (:21) | ``pip install "cantus-agent[openai]"`` and ``pip install "cantus-agent[omlx]"`` |
| P11 | `cantus/adapters/__init__.py` module docstring (:40, extra-less) | ``pip install cantus-agent`` |

**Mentions** (D29 A: rewritten to `cantus-agent[…]`, checked by the scan): `cantus/cli.py:432`
(comment); `cantus/tui/__init__.py:11`; `cantus/serve/__init__.py:3`; `cantus/adapters/__init__.py:11,
20, 23, 25, 27, 35, 73, 80, 87, 94, 101, 112, 124`; `cantus/model/factory.py:12-14, 38, 42`;
`cantus/model/providers/nvidia.py:8`, `ollama.py:21`, `omlx.py:19`;
`cantus/serve/channels/_ed25519.py:12, 16`. `cli.py:354` and `:435` are part of H3 and H4 (D28).

**Pages quoting an old hint, or the CLI's current hint** (TR-66 hint part), each with its zh-tw
mirror where one exists:

| Page | Line | Today |
|---|---|---|
| `docs/site/protocols/serve.md` | 11 | ``ImportError("... pip install cantus[serve]")`` |
| `docs/site/protocols/memory.md` (and generated `docs/api/protocols/memory.md`) | 152 | ``pip install 'cantus[memory]'`` |
| `docs/site/protocols/adapters.md` | 371 | ``ImportError("pip install cantus[huggingface]")`` |
| `docs/site/tui.md` | 9 | "prints a hint to run `pip install cantus-agent[tui]`" (changes with D26/D28) |
| `docs/quickstart-desktop.md` (D30 B; no mirror) | 173, 193 | `pip install cantus[mlx]`, `pip install cantus[openai]` in shell fences |
| `docs/site/channels/google-chat.md` (D30 B) | 5 | prose: "into `cantus[serve]`" |

A search of every tracked file under `docs/`, `README.md`, `README.zhTW.md` and `notebooks/`
(excluding `docs/migrations/` and the LLM wiki) found no other page. Left as they are:
`docs/protocols/adapters-batch2.md:11-16` and `docs/protocols/adapters-batch3.md:84` (historical
snapshots, D30 B).

## Contract decisions

### D26 — The hint text, and environments without `pip` (R2-F15; user, 2026-12-12: B)

Every raised or printed hint gives the command as

`pip install "cantus-agent[<extra>]" (in a uv environment: uv pip install "cantus-agent[<extra>]")`

A uv-created venv has no `pip`, so `pip install …` there runs whatever `pip` is first on `PATH`
(another environment, or a PEP 668 refusal). Docstrings and comments state the pip form only.

The options the user chose from: A, pip form only; **B, pip form plus the uv form, always
(chosen)**; B′, the uv form first (rejected: Colab, a main target, has `pip` and no `uv`); C, detect
whether `pip` can be imported and show one form (the cost is that the text varies by environment, so
tests must patch the detection and docs cannot quote one message; the code is one place in D27's
helper); D, `python -m pip install …` (fails in a uv venv instead of giving a working command).

### D27 — One private helper builds the command (design)

`cantus/_install_hint.py: install_command(extra: str) -> str` returns D26's command. Every raised or
printed hint (H1–H17) uses it. The tests compare with literal strings, never with the helper's
output. Rejected: a literal per site (17 copies of the uv clause).

The full texts, `<cmd x>` standing for D26's command with extra `x`:

- H1: `cantus.config requires pydantic-settings. Run: <cmd serve>`
- H2: `cantus.serve requires the FastAPI, Uvicorn, and pydantic-settings SDKs. Run: <cmd serve>`
- H3, H4, H5: D28.
- H6, H7, H10, H11, H12: today's first sentence, then ` Run: <cmd dspy|mcp|langchain|openhands|huggingface>`
- H8: ``mcp SDK present but missing the expected `mcp.server.Server` entry point; check the SDK changelog and install a compatible version: <cmd mcp>``
- H9: ``mcp SDK present but missing the expected `mcp.client` entry point; install a compatible version: <cmd mcp>``
- H13: `adapter for provider '<provider>' requires its optional extras. Run: <cmd group>`
- H14: ``Loader requires the `runtime` extras. Install with: <cmd runtime>``
- H15: ``BM25Memory requires the `rank-bm25` package. Install with: <cmd memory>``
- H16: ``EmbeddingMemory requires `sentence-transformers`. Install with: <cmd memory>``
- H17: `MLXChatModel requires the mlx-lm package. Run: <cmd mlx>`, followed off Apple Silicon by
  today's note (` — note: MLX is supported only on Apple Silicon …`).

### D28 — The CLI's own lines (user, 2026-12-12: A)

- H3: `cantus serve: error: the serve extra is not installed. Run: <cmd serve>`
- H4: `cantus tui: error: the tui extra is not installed. Run: <cmd tui>`
- H5 (`cantus tui --help`): the description ends `Requires the tui extra: <cmd tui>.`

H3 and H4: one line on stderr, exit 1, no traceback (unchanged). argparse wraps H5 at spaces, so
the test compares it with runs of white space collapsed to one space.

Option not chosen: B, keep the wording and rename only (`cantus-agent[serve] not installed`).

### D29 — Mentions that are not hints (C2-19; user, 2026-12-12: A)

Every mention is rewritten to name `cantus-agent[…]`; the scan has no allow-list. Rewritten, not
renamed: `factory.py:12-14`, `:38` and `:42` call `cantus[ollama]` and `cantus[omlx]` phantom, but
`pyproject.toml` declares both as aliases of `openai`; the rewrite says so (G8).
`docs/site/model-providers.md:20` makes the same false claim; it is outside this ticket (see "Not
verified").

Option not chosen: B, an allow-list of `path:line-text` exemptions.

### D30 — Pages outside the ticket's list (user, 2026-12-12: B)

`docs/quickstart-desktop.md:173, 193` (install commands for a different PyPI project, on a page
README links to) and the google-chat prose with its mirror are fixed here. The historical snapshots
`docs/protocols/adapters-batch2.md` and `adapters-batch3.md` stay as they are.

The quickstart and tui pages also teach unquoted `pip install cantus-agent[...]`, which zsh rejects
(`docs/site/quickstart-desktop.md:77, 144, 180, 201`, `docs/site/tui.md:12`, and mirrors). By the
user's decision (2026-12-12) that goes to a separate `0000-maintenance` ticket (extend
`test_install_pin` to require the double quotes and fix the pages), opened on its own branch.

### D31 — Contract items for T-0042 (ticket-rules §2)

Appended to the ticket's Comments: every install hint raised or printed by cantus reads D26's
command (texts in D27); the CLI's two missing-extra lines and `cantus tui --help` read D28's text;
messages no longer contain `cantus[` (code that matches the old substring, as
`cantus/__init__.py:126` invited, breaks); `cantus tui` and `cantus --help` work in a `[tui]`-only
and a base install, and `cantus serve` reports a missing `serve` extra with H3 (D32).

### D32 — `cantus.cli` imports without the `serve` extra (O1; user, 2026-12-12: X1)

`import cantus.cli` imports only the standard library and `cantus.core.registry`. `pydantic`,
`pydantic_settings` and `cantus.config` are imported inside the functions of the `serve` path
(type annotations under `TYPE_CHECKING`). The `--auth-mode` choices are plain strings at module
level; the mapping to `AuthMode` is built inside `_cmd_serve`. `_cmd_serve` probes `uvicorn`,
`fastapi` and `pydantic_settings` before anything else and prints H3 if any is missing.

Consequences: `cantus tui` works in a `[tui]`-only install; `cantus --help`, `cantus serve --help`
and `cantus tui --help` work in a base install. Rejected: X1′ (a separate ticket, and T-0036's stage
8 narrowed to `import cantus.serve`).

## Slice order (red-first rows)

1. D32 (the CLI imports). 2. Raised and printed hints H1–H17 (D26–D28). 3. Docstrings and comments
P1–P11, mentions and the scans (D29). 4. Pages (D30).

## Test plan table

**hint** = `tests/test_install_hints.py`, a new module: one parametrized case per site H1–H17 (H2
once per blocked module, H13 once per provider, H17 once per platform branch), triggered as the
inventory says, the message compared with D27's full text for the site; **cli** = `cantus.cli.main`
in-process; **imports** = `cantus.cli` and `cantus.config` purged from `sys.modules`, the named
modules blocked (`sys.modules[name] = None`), `cantus.cli` imported again; **scan** = the same
module, reading the files `git ls-files cantus/` lists; **docs**; **S8** = stage 8 on the ticket
build.

| Kind | Seam | Test intent | Scope | AC | Boundary conditions |
|---|---|---|---|---|---|
| R | imports | `pydantic_settings`, `fastapi`, `uvicorn` blocked: `import cantus.cli` succeeds; `main(["serve", "--registry-import", …])` → exit 1, stderr exactly H3's line, no `Traceback`; `main(["--help"])`, `main(["serve", "--help"])` exit 0. With `textual` also blocked: `main(["tui", …])` → H4. With only the serve modules blocked and `run_tui` replaced: `main(["tui", "--url", …])` reaches `run_tui` | D32, ticket Stage 8 | AC-11 | slice 1; each serve module blocked alone as well → H3 |
| R | hint | H1, H2, H6, H7, H10, H11, H12, H17: import with the dependency blocked → `ImportError` whose message equals D27's text | TR-65, R2-F15, D26, D27 | AC-11 | slice 2; H17 on both branches of the platform check (patched `sys.platform` / `platform.machine`) |
| R | hint | H8 (split literals), H9: fake `mcp` module lacking `server` / `client` → `RuntimeError` equal to D27's text | TR-65 (split literals), V2-F9 | AC-11 | slice 2 |
| R | hint | H13: each of the 8 providers, the adapter module import fails → `ImportError` equal to D27's text for its group (openai for openai, nvidia, ollama, omlx) | TR-65 | AC-11 | slice 2; expected groups written out in the test, not read from `_EXTRAS_HINT` |
| R | hint | H14, H15, H16: `RuntimeError` equal to D27's text | TR-65 | AC-11 | slice 2 |
| R | cli | H3, H4 in the development environment (blocked `uvicorn` / `textual`): exit 1, stderr exactly one line equal to D28's text, no `Traceback`; H5: `tui --help` stdout, white space collapsed, contains D28's sentence | TR-65, D28 | AC-11 | slice 2; H5 under `COLUMNS=40` and `COLUMNS=200` |
| R | hint | P1–P11: each docstring (via `ast.get_docstring`) or comment line contains the text the inventory lists | TR-65 (docstrings), O4, G5 | AC-11 | slice 3; P6 and P7 on one line each |
| R | scan | No file from `git ls-files cantus/` matches `test_install_pin.py`'s wrong-name pattern; no allow-list | TR-65, C2-19, D29 | AC-11 | slice 3; the failure names `path:line` |
| R | scan | In those files, every `install` followed by `cantus-agent[` (bare or single-quoted) is an error: the bracket form must be preceded by `"` | R2-F3 | AC-11 | slice 3; same-line only (two-line hints are P6, P7) |
| R | scan | In every `.py` file from `git ls-files cantus/` except `cantus/_install_hint.py`, no string constant that is not a docstring (f-string parts included) contains `pip install` | X4, D27 | AC-11 | slice 3; red today (16 literals, measured: every raised or printed site but H5, which has no `pip install` yet); mutation after green: a literal `"Run: pip install \"cantus-agent[x]\""` in one gate → fails |
| R | docs | Exact quotes. Gone: serve.md:11 ``ImportError("... pip install cantus[serve]")`` and the mirror's; memory.md:152 ``pip install 'cantus[memory]'`` in the site page, mirror and `docs/api/`; adapters.md:371 ``ImportError("pip install cantus[huggingface]")`` and the mirror's; tui.md:9 "prints a hint to run `pip install cantus-agent[tui]`" and the mirror's "提示你跑 `pip install cantus-agent[tui]`"; `docs/quickstart-desktop.md` `pip install cantus[mlx]`, `pip install cantus[openai]`; google-chat.md:5 "into `cantus[serve]`" and the mirror's. Present, on the rewritten line itself: `pip install "cantus-agent[serve]"` (serve.md:11 and mirror), `pip install "cantus-agent[memory]"` (memory, three files), `pip install "cantus-agent[huggingface]"` (adapters, two files), `pip install "cantus-agent[tui]"` (tui, two files), `pip install "cantus-agent[mlx]"` and `"cantus-agent[openai]"` (quickstart), `cantus-agent[serve]` (google-chat, two files) | TR-66 (hint part), C2-20, V2-F17, O2, O3, G4 | AC-12 (ticket) | slice 4; quotes copied from the pages at `3ac4c51`; the line is found by its quoted old text's neighbourhood, not by number |
| P | docs | The rewritten sentences read naturally in both languages and say what the gate does now; tui.md:9 quotes the D28 line | C2-20 | AC-12 (ticket) | judged at stage 6 |
| P | hint | The full texts of D27 and D28 read naturally where the command sits mid-sentence (H8, H9, H17) | G6 | AC-11 | judged at stage 6 |
| G | docs | `docs/api/` matches a fresh `npm run docs:api` run | ticket-rules §2 | — | existing CI check; `protocols/memory.md` is in `scripts/gen_docs_api.mjs`'s file set; mutation: site page changed, not regenerated → the diff is not empty |
| S8 | process | Ticket wheel (built from the ticket commit) in a fresh `uv venv` outside the checkout (no `pip`), no extras: `cantus serve --registry-import x:y` prints H3 and exits 1, no traceback; `cantus tui` prints H4; `cantus --help` exits 0; `python -c "import cantus.serve"` raises with H2's text. The printed uv command, pasted as printed into zsh, installs the extra; then `import cantus.serve` succeeds, and `importlib.metadata.version("cantus-agent")` and `cantus.__file__` show the ticket build is still the one installed. In a second venv with only `[tui]`: `cantus tui --url http://127.0.0.1:<free port>` starts (stopped by its process id). In a `python -m venv` (has `pip`): the printed pip command installs the extra | ticket "Stage 8", R2-F15, D32 | AC-11 | surface: the installed console script and interpreter in zsh; the install step reaches PyPI for the extras' dependencies |

## Existing tests changed by this ticket (not rows)

Their expected text moves to D27's text: `tests/serve/test_lazy_import.py` (4 tests and the module
docstring), `tests/adapters/test_dspy.py`, `test_huggingface.py`, `test_langchain.py`,
`test_mcp_server.py`, `test_openhands.py`, `tests/test_public_api.py:306, 367`,
`tests/test_factory.py:139, 186, 204, 224, 225, 267, 268, 364, 424, 425` (10 lines; the "not
`cantus[nvidia]`" style assertions become "not `cantus-agent[nvidia]`"),
`tests/providers/test_mlx_adapter.py:176, 187`, `tests/cli/test_exit_codes.py:126` (and its
docstring's "exactly as in a truly missing-extras environment", which is false today);
`tests/tui/test_cli_tui.py:40` keeps passing. `tests/cli/test_auth_mode_mapping.py` imports
`_AUTH_MODE_BY_CLI_VALUE`; it follows D32's mapping. `tests/docs/test_install_pin.py`'s docstring
("the package's own gate messages say ``pip install cantus[serve]``") becomes false and is
rewritten. Any other existing test that turns red is listed in the coverage report with the reason.

## Not verified by any row

- `cmd.exe` and PowerShell: the double-quoted form is taken from R2-F3; no Windows run. S8 runs zsh.
- Mentions of the old name outside `cantus/` and the pages above: `pyproject.toml` comments,
  `CHANGELOG.md`, `docs/migrations/`, the historical pages under `docs/protocols/`.
- `docs/site/model-providers.md:20` says there is no `ollama` or `omlx` extra, which
  `pyproject.toml` contradicts; not an install hint, left for the `0000-maintenance` ticket of D30.
- Whether a student can tell they are in a uv environment (D26 names both commands instead).

## Notes added after approval (the rows above are unchanged)

- **Test files.** All `hint`, `cli`, `imports` and `scan` rows are in `tests/test_install_hints.py`;
  the docs R row is `tests/docs/test_install_hint_pages.py` (the table named neither for the docs
  row). The docs file also checks that the tui page and its mirror quote D28's line word for word.
- **H5 needed a formatter.** At `COLUMNS=40`, argparse (Python 3.13) wraps the description at
  hyphens and split `cantus-agent` across two lines, so the H5 row stayed red after the text
  changed. The `tui` subparser now uses a help formatter that wraps at spaces only
  (`_KeepCommandsWhole` in `cantus/cli.py`); mutation M8 shows the row fails without it.
- **Rows green before their slice.** H3 and H4 (slice 2's `cli` row) took their text in slice 1,
  because slice 1's test already compares the full line; their first run in slice 2 failed only
  on a bug in the test's fixture (since fixed). The double-quote scan and the AST scan (slice 3)
  were red at the base (`cantus/cli.py:355` unquoted; 16 hand-written literals, measured before
  drafting) and went green with slice 2. Each of the four is proven by a mutation (M2, M3, M4).
- **Existing tests.** As listed, plus `tests/cli/test_auth_mode_mapping.py`, whose first test now
  checks `_AUTH_MODE_CLI_VALUES` and `AuthMode(value)` (D32 removed `_AUTH_MODE_BY_CLI_VALUE`).
  `tests/serve/test_lazy_import.py`'s docstring and the docstrings of `tests/test_factory.py`
  that name `cantus[openai]` are test prose outside the scan; only the first was rewritten.
- **Mutations.** M1–M11 in `reports/T-0036/mutations.txt`, all killed.
- **After stage 6 and 7** (`reports/T-0036/stage6.md`, `review/security-T-0036.md`; the user's
  standing instruction of 2026-12-15 is to take the main session's recommendations):
  - **D32, worded exactly.** `import cantus.cli` imports the standard library, `pydantic` (a base
    dependency) and cantus's own modules, and nothing from the `serve` extra.
  - **The probes, narrowed (J-3).** `cantus serve` prints H3 only when the module it probes is
    itself absent (`ModuleNotFoundError` naming that module); `cantus tui` prints H4 only for an
    absent `textual`. An installed module that fails to import now shows its own error, where it
    used to be reported as a missing extra. Added tests, beyond the rows:
    `test_cantus_serve_shows_the_error_of_a_broken_install` (3 modules × 3 kinds of failure) and
    `test_cantus_tui_shows_the_error_of_a_broken_textual` (3 kinds); `tests/tui/test_cli_tui.py`
    simulates the absent extra with a `ModuleNotFoundError` named `textual`.
  - **The serve check, changed again after CI (2026-12-22).** `cantus serve` no longer imports the
    three modules to find out whether they are there; it uses `importlib.util.find_spec`, so the
    registry module loads before FastAPI, as on `main` (`stage6.md`, "The CI failure"). This
    replaces the `ModuleNotFoundError` rule above for `serve`; the rule stands for `tui`. A broken
    FastAPI shows its own error when the CLI loads it, but a registry or channel module that imports
    `cantus.serve` meets that package's import gate, which still gives the install hint. Added test:
    `test_cantus_serve_loads_the_registry_before_fastapi`.
  - **D30, narrowed by one fence.** The bash fence right after `docs/site/tui.md:9` (and mirror) is
    quoted in this ticket, because the rewritten sentence leads into it. The `0000-maintenance`
    ticket's list gains `docs/quickstart-desktop.md:71, 138` and
    `docs/site/protocols/adapters.md:10-11, 164-169` (and mirror), found by the reviewers.
  - **Docs row, as changed.** `docs/quickstart-desktop.md` installs with uv, so its lines 173 and
    193 read `uv pip install "cantus-agent[...]"`; the adapters pages give both forms; the tui
    pages quote the whole H4 line in code. The docs test pins each.

## Coverage report (2026-12-22, on `130248f`)

Full suite: 2772 passed, 3 skipped (locked environment, Python 3.13); also run in an unlocked
Python 3.10 environment like CI's. `ruff check .`, `mypy cantus`, `check_no_dev_paths.sh`,
`verify-project.py` pass (rerun on the commit that is pushed). Mutations M1–M16, each with an
unmutated control: all killed (`mutations.txt`). Stage 8: `stage8/`.

| Seam | Tests | Measured coverage | Acceptance criterion | Uncovered, and why |
|---|---|---|---|---|
| imports (D32) | 7 cases (serve with all and each of 3 modules blocked; `--help` ×3; tui without textual; tui with only the tui extra), plus 12 broken-install cases and the load-order test | mutations M6, M7, M12–M15 killed | AC-11, ticket Stage 8 | a registry module that imports `cantus.serve` while FastAPI is broken (gate message, accepted) |
| hint (H1–H17) | 9 import-gate cases, 2 mlx branches, 2 mcp, 8 providers, loader, 2 memory | `cantus/_install_hint.py` 100 %; M4, M5 | AC-11 | none |
| cli (H3–H5) | 2 one-line cases, H5 at `COLUMNS` 40 and 200 | `cantus/cli.py` 98 % (lines 270, 281, 290-291 are the channel-import error paths, unchanged by this ticket); M8 | AC-11 | none |
| hint (P1–P11) | 13 cases | M9 | AC-11 | none |
| scan | 3 tests | M2, M3, M10 | AC-11 | a new hint that calls the helper with an extra that does not exist |
| docs | 13 page cases and the tui line (`test_install_hint_pages.py`); `docs/api/` regeneration | M1, M11, M16 | AC-12 (ticket) | P rows judged at stage 6 (`stage6.md`) |
| S8 | `stage8/` (uv venv without pip, `[tui]`-only venv in tmux, `python -m venv`) | on the wheel of `27c73ce` | AC-11 | Windows, Linux, bash |
