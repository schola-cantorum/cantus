# T-0036 — stage 6 findings and dispositions

Review of the committed change on `tickets/T-0036/install-hints-cantus-agent` against base `main`
`3ac4c51` (= merge-base), HEAD `8b2717c` (five commits; working tree clean). The packet held
`git diff 3ac4c51 8b2717c` (2259 lines), the commit list, a manifest and the smell baseline. Two
fresh `harness-reviewer` invocations, one per axis, read the same packet on 2026-12-16; neither
had a shell. The checkout did not change while they (and the stage-7 reviewers) read: no file was
edited until every report was in. The fixes are in `8109f07`; the delta reviews are at the end.

Dispositions: **fixed** (with the commit), **moved** (to the named ticket), **dropped** (with the
reason). Severity as the reviewer graded it. The user's standing instruction (2026-12-15) is to
take the main session's recommendation on open decisions; the dispositions below are those
recommendations.

## Standards axis (S: documented standards; J: smells, judgment calls)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| S-1 | `mutations.txt` had no unmutated control per mutation, and M1's failing line named no assertion | med | fixed: the runner now runs each check unmutated first (control) and records both; rerun after the last fix |
| S-2 | `_package_files` did not guard against `GIT_*` redirection or an empty listing, so all three scans could pass on nothing | med | fixed (`8109f07`, narrowed in `866f9ce`): the variables that redirect git are dropped and the listing must hold `cantus/_install_hint.py` |
| S-3 | `_KeepCommandsWhole` (help formatting) was decided after approval without a challenger gate | low | dropped: the help text itself is D28's, approved; the formatter only wraps it so the approved row can pass at 40 columns; recorded in the plan's notes |
| S-4 | `processing` may not have been set before the first edit | low | dropped: `git log -p` shows `todo → processing` in `07f2ff4`, the branch's first commit |
| S-5 | D32's sentence "imports only the standard library and `cantus.core.registry`" is not exact (`pydantic`, `cantus._install_hint`) | low | fixed in the plan's notes (the approved text is left); T-0042 uses the corrected sentence |
| S-6 | `docs/site/tui.md:9` teaches the quoted command; the fence on `:12` does not | low | fixed (`8109f07`): that fence is quoted here, both locales; this narrows D30's deferral by one fence |
| S-7 | `factory.py` now says the `ollama` and `omlx` extras exist; `docs/site/model-providers.md:20` says they do not | low | moved: the `0000-maintenance` ticket of D30 |
| S-8 | Pages paraphrase the gate's message; `adapters.md:371` lacks the uv form | low | fixed (`8109f07`): adapters gains the uv form; the paraphrase stays (the "exact quotes" rule is about the sweep of old statements, which quotes exactly) |
| S-9 | Rows marked R went green before their slice | low | fixed in the notes: those rows are evidenced as G rows would be (mutations M2–M4) |
| J-1 | `SettingsError` imported in four functions; `uvicorn` probed then imported | low | dropped: each import sits where the name is needed so that `import cantus.cli` stays free of the extra (D32) |
| J-2 | `_fill_text` is a private argparse method | low | dropped: the stdlib's `RawDescriptionHelpFormatter` overrides the same method; it exists on 3.10–3.14 |
| J-3 | The probe reported any `ImportError` as "not installed" | low | fixed (`8109f07`, `866f9ce`): only a `ModuleNotFoundError` naming a probed module prints the hint, for `serve` and `tui`; tests parametrized over three kinds of broken install |
| J-4 | Fixture name `fresh_cli`; `_PACKAGE_ATTRIBUTES` defined after use | low | fixed (`8109f07`) |
| J-5 | One test module mixes several seams and imports a private name from another test module | low | dropped: the plan names the module; the cross-module import has precedent (`tests/legacy/test_matrix_w01_w18.py`) |
| J-6 | `_ROOT` defined again in a docs test | low | dropped: the other `tests/docs/test_serve_*` modules do the same |
| J-7 | Import grouping in `factory.py`, `mlx.py` | low | fixed (`8109f07`) |
| J-8 | Uneven line lengths after rewording | low | fixed (`8109f07`, `866f9ce`) |
| J-9 | `install_command` accepts any string | low | dropped: every caller passes a constant or a value from `_EXTRAS_HINT`; the stage-7 filter graded it hardening |
| J-10 | H8/H9 promise "a compatible version" that the command may not change; H17 gives the command before saying MLX needs Apple Silicon | low | dropped: both are the sentence structure D27 approved and the old messages had the same meaning; the mcp adapter is being reworked in the async-core epic |
| J-11 | Stale `pragma: no cover` in `mlx.py` | low | dropped: pre-existing; it changes nothing measured |

## Spec axis (F)

| Id | Finding | Sev. | Disposition |
|---|---|---|---|
| F1 | `docs/quickstart-desktop.md` installs with uv, but lines 173 and 193 became `pip install` | med | fixed (`8109f07`): `uv pip install "cantus-agent[...]"`; the docs test pins the uv form (`866f9ce`) |
| F2 | D30's deferral list misses `docs/quickstart-desktop.md:71, 138` and the tables of `docs/site/protocols/adapters.md:10-11, 164-169` (and mirror) | low | moved: the `0000-maintenance` ticket of D30 lists them |
| F3 | The tui page quoted only half of D28's line; the test claimed "word for word" | low | fixed (`8109f07`): the whole line is quoted in code and the test checks it |
| F4 | tui paragraph quoted, its fence unquoted | low | fixed (`8109f07`), as S-6 |
| F5 | adapters page lacks the uv form | low | fixed (`8109f07`), as S-8 |
| F6 | D32's wording versus `cli.py:29` | low | fixed in the notes, as S-5 |
| F7 | H8/H9 meaning; `_mcp_call_tool` has the same first sentence without a command | low | dropped, as J-10; `_mcp_call_tool` names no install command, so it is not a hint |
| F8 | H17 ordering; H13 wraps H17 | low | dropped, as J-10 |
| F9 | `_KeepCommandsWhole` docstring claimed more than it does | low | fixed (`8109f07`) |
| F10 | `cantus-agent[serve]==0.4.6` names a version never published | low | fixed (`8109f07`): "as of v0.4.6", no specifier |
| F11 | The ticket does not list the sites itself | low | fixed: the ticket's Comments point to the plan's Inventory, which is the ticket's list |
| F12 | In a uv-managed project `uv add` is the lasting command | low | dropped: outside D26, which the user chose; the quickstarts teach `uv pip install` |
| F13 | As J-3 | low | fixed, as J-3 |
| F14 | Stage 8 not yet run | info | done: `reports/T-0036/stage8/` |

P rows: (a) the rewritten pages read naturally in both languages and say what the gate does; with
F1, F3 and F5 fixed the row passes. (b) The full texts of H8, H9 and H17 read naturally; their
meaning issues (J-10, F7, F8) are dropped as above.

## Delta reviews of the fixes

- **`8109f07`** (one fresh `harness-reviewer`, Standards, Spec and Security on `git diff
  8b2717c 8109f07`): no high finding; no security defect. F1 (medium): the new test raised a plain
  `ImportError`, so it did not exercise the name check: fixed in `866f9ce` (parametrized over three
  failures and the three modules). F2, F3 (test wording, `cantus.cli` imported inside
  `pytest.raises`), F4 (`_cmd_tui` kept the old catch), F6 (blank lines), F7 (dropped
  `GIT_CONFIG_*` too; assertion message), F9 (docs test did not pin the uv form), F11 (zh-tw
  wording), F12 (comment wrap): fixed in `866f9ce`. F5 (a broken install now shows a traceback
  rather than a reinstall hint): accepted, it is the intended behaviour. F8 (more unquoted
  commands), F10 (records): recorded here and in the maintenance ticket.
- **`866f9ce`** (fresh reviewer, three axes, `git diff 8109f07 866f9ce`): no high finding, no
  security defect. D1 (medium): widening the probes to `except ImportError` while keeping the
  name check survived, because the plain-`ImportError` case carried no name; D2: the submodule case
  used an unrelated name; D7: the serve probe compared with all three modules, not the one probed;
  D3, D4, D8: wording and wrapping; D5: the adapters pages' pip form was not pinned: all fixed in
  `ef4bb69`. D6 (records missing): this file and the plan's notes.
- **`ef4bb69`** (fresh reviewer, three axes, `git diff 866f9ce ef4bb69`): no high or medium
  finding, no security defect; it confirmed that the widening mutations now fail (also measured:
  M13, M14). Low findings, all dropped: F1, reverting to the set-based check is an equivalent
  mutant with the current dependencies (none of the three modules imports another of them,
  checked in the installed packages), so no test can tell them apart; F2, the test's docstring says
  "an absent module of the extra", which the probe still means; F3, `name` in the `except` block is
  always bound (the loop variable is bound before the import that raises) and the project runs
  mypy, not Pyright; F4, the adapters pip-form check is keyed on the case data, acceptable for a
  two-case rule; F5, other git variables (`GIT_CONFIG_PARAMETERS`, `GIT_CEILING_DIRECTORIES`) are not
  set by hooks; F6, `docs/site/protocols/adapters.md:168` (and mirror) is in the `0000-maintenance`
  ticket's list. Changing more shipped text for these would start another review round for no
  change in behaviour.

## The CI failure on Python 3.10, and its fix

PR #93's first CI run (`bb57a25`) failed on Python 3.10 only:
`tests/legacy/test_w06_w16_serve.py::test_cli_serve_stops_on_w2_when_deprecation_warnings_are_errors`.
This ticket caused it. The check of `_cmd_serve` imported `fastapi` before the registry module, and
the FastAPI that CI installs there (0.162.5, unlocked) imports `opentelemetry._logs`, which emits a
`DeprecationWarning`; with warnings as errors the command stopped on that instead of on the
registry module's own warning. Reproduced locally in an unlocked 3.10 environment (3.12, with
FastAPI 0.168.4, passed). The local runs before the push used the locked 3.13 environment only.

- **`27c73ce`**: the check uses `importlib.util.find_spec`, which imports nothing, so the registry
  loads before FastAPI as on `main`; `import fastapi` just before `cantus.serve` keeps a broken
  FastAPI's own error. Delta review (fresh reviewer, three axes): no high finding, no security
  defect. F1 (medium): a registry or channel module that itself imports `cantus.serve` meets that
  package's import gate, which calls a broken FastAPI missing. Accepted: every import gate under
  `cantus/` treats any `ImportError` that way, on `main` too, and changing them all is a contract
  change of its own; the contract item for T-0042 is worded to match. F3 (stale test comments), F4
  and F5 (a test module and a package attribute not restored): fixed in `130248f`. F2 (`find_spec`
  raises for a stubbed module without a spec) and F6 (`uvicorn` and `pydantic-settings` still load
  before the registry): dropped; the first needs a stub, the second is `main`'s order.
- **`130248f`** (tests only; fresh reviewer): no defect. One wording suggestion, dropped.

The split test run also showed that the `fresh_imports` fixture left a re-imported module behind
when nothing had imported `cantus.cli` before; fixed in `27c73ce`.

Mutations were run again on `130248f`, each with an unmutated control, in clones of the commit
(M1–M16, all killed: `mutations.txt`). The runner is not committed; each entry in the evidence
names the file, the change and the check.
