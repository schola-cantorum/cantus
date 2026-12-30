"""Install hints name the distribution ``cantus-agent`` in a form every shell accepts (T-0036).

The package is imported as ``cantus`` but installed as ``cantus-agent``; a hint that says
``pip install cantus[serve]`` installs a different project from PyPI. Every hint the package
raises or prints gives the command in double quotes (single quotes fail in Windows ``cmd.exe``)
and names the uv form as well, because a uv-created virtual environment has no ``pip`` of its own.

The expected texts below are written out by hand from the approved test plan
(``.proj.specs/0002-serve-hardening/reports/T-0036/test-plan.md``, D26-D28); they are never
computed with the helper that builds them.
"""

from __future__ import annotations

import ast
import importlib
import importlib.abc
import importlib.machinery
import io
import os
import platform
import re
import subprocess
import sys
import types
from collections.abc import Callable, Iterator
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

import cantus
from tests.docs.test_install_pin import _WRONG_INSTALL_NAME


def _cmd(extra: str) -> str:
    """D26's command for ``extra``, spelled out independently of the package's helper."""
    return (
        f'pip install "cantus-agent[{extra}]" '
        f'(in a uv environment: uv pip install "cantus-agent[{extra}]")'
    )


H3_LINE = f"cantus serve: error: the serve extra is not installed. Run: {_cmd('serve')}"
H4_LINE = f"cantus tui: error: the tui extra is not installed. Run: {_cmd('tui')}"

_SERVE_MODULES = ("fastapi", "uvicorn", "pydantic_settings")


# --- the CLI without the serve extra (D32) ------------------------------------

_PACKAGE_ATTRIBUTES = frozenset({"cli", "config", "serve"})


@pytest.fixture
def fresh_imports(monkeypatch: pytest.MonkeyPatch) -> Iterator[pytest.MonkeyPatch]:
    """Let a test import ``cantus.cli`` again under blocked modules, then put everything back.

    ``cantus.cli``, ``cantus.config`` and the ``cantus.serve`` modules are taken out of
    ``sys.modules`` (and off the ``cantus`` package) through ``monkeypatch``, so the next import
    runs the module body again and the originals return at teardown.
    """
    for name in _reimported_modules():
        monkeypatch.delitem(sys.modules, name)
    present = {name for name in _PACKAGE_ATTRIBUTES if name in vars(cantus)}
    for attribute in present:
        monkeypatch.delattr(cantus, attribute)
    yield monkeypatch
    # What the test imported goes, module and package attribute together; monkeypatch then
    # restores the ones it recorded above.
    for name in _reimported_modules():
        del sys.modules[name]
    for attribute in _PACKAGE_ATTRIBUTES - present:
        vars(cantus).pop(attribute, None)


def _reimported_modules() -> list[str]:
    return [
        name
        for name in sys.modules
        if name in ("cantus.cli", "cantus.config", "cantus.serve")
        or name.startswith("cantus.serve.")
    ]


def _block(monkeypatch: pytest.MonkeyPatch, *names: str) -> None:
    for name in names:
        for loaded in list(sys.modules):
            if loaded == name or loaded.startswith(f"{name}."):
                monkeypatch.delitem(sys.modules, loaded)
        monkeypatch.setitem(sys.modules, name, None)


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    cli = importlib.import_module("cantus.cli")

    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = cli.main(argv)
        except SystemExit as exc:  # argparse's --help
            code = int(exc.code or 0)
    return code, out.getvalue(), err.getvalue()


@pytest.mark.parametrize(
    "blocked",
    [_SERVE_MODULES, *[(name,) for name in _SERVE_MODULES]],
    ids=["all-serve-modules", *_SERVE_MODULES],
)
def test_cantus_serve_without_the_serve_extra_prints_the_hint(
    fresh_imports: pytest.MonkeyPatch, blocked: tuple[str, ...]
) -> None:
    _block(fresh_imports, *blocked)

    code, _, err = _run_cli(["serve", "--registry-import", "tests.cli.fixture_registry:registry"])

    assert code == 1
    assert err == H3_LINE + "\n"
    assert "Traceback" not in err


def test_cantus_help_works_without_the_serve_extra(fresh_imports: pytest.MonkeyPatch) -> None:
    _block(fresh_imports, *_SERVE_MODULES)

    for argv in (["--help"], ["serve", "--help"], ["tui", "--help"]):
        code, out, err = _run_cli(argv)
        assert code == 0, (argv, err)
        assert "usage:" in out


def test_cantus_tui_without_textual_or_the_serve_extra_prints_the_tui_hint(
    fresh_imports: pytest.MonkeyPatch,
) -> None:
    _block(fresh_imports, *_SERVE_MODULES, "textual")

    code, _, err = _run_cli(["tui", "--url", "http://127.0.0.1:8765"])

    assert code == 1
    assert err == H4_LINE + "\n"


def test_cantus_tui_runs_with_only_the_tui_extra(fresh_imports: pytest.MonkeyPatch) -> None:
    _block(fresh_imports, *_SERVE_MODULES)
    calls: list[tuple[str, str, float]] = []

    def fake_run(
        url: str, *, auth_mode: str = "none", poll_interval: float = 2.0, allow_token_over_http: bool = False
    ) -> int:
        calls.append((url, auth_mode, poll_interval))
        return 0

    import cantus.tui

    fresh_imports.setattr(cantus.tui, "_run_to_the_end", fake_run)

    code, _, err = _run_cli(["tui", "--url", "http://127.0.0.1:8765"])

    assert code == 0, err
    assert calls and calls[0][0] == "http://127.0.0.1:8765"


# --- hints raised at import, by a call, or printed by the CLI (H1-H17, D27, D28) --------


def _import_fresh(monkeypatch: pytest.MonkeyPatch, module: str, *blocked: str) -> BaseException:
    """Import ``module`` again with ``blocked`` modules hidden; return what it raised."""
    for name in list(sys.modules):
        if name == module or name.startswith(f"{module}."):
            monkeypatch.delitem(sys.modules, name)
    _block(monkeypatch, *blocked)
    with pytest.raises(ImportError) as info:
        importlib.import_module(module)
    return info.value


@pytest.mark.parametrize(
    ("module", "blocked", "expected"),
    [
        (
            "cantus.config",
            "pydantic_settings",
            f"cantus.config requires pydantic-settings. Run: {_cmd('serve')}",
        ),
        *[
            (
                "cantus.serve",
                name,
                "cantus.serve requires the FastAPI, Uvicorn, and pydantic-settings SDKs. "
                f"Run: {_cmd('serve')}",
            )
            for name in _SERVE_MODULES
        ],
        (
            "cantus.adapters.dspy",
            "dspy",
            f"cantus.adapters.dspy requires the dspy-ai SDK. Run: {_cmd('dspy')}",
        ),
        (
            "cantus.adapters.mcp",
            "mcp",
            f"cantus.adapters.mcp requires the mcp SDK. Run: {_cmd('mcp')}",
        ),
        (
            "cantus.adapters.langchain",
            "langchain_core",
            f"cantus.adapters.langchain requires the langchain-core SDK. Run: {_cmd('langchain')}",
        ),
        (
            "cantus.adapters.openhands",
            "openhands",
            f"cantus.adapters.openhands requires the openhands SDK. Run: {_cmd('openhands')}",
        ),
        (
            "cantus.adapters.huggingface",
            "smolagents",
            "cantus.adapters.huggingface requires the smolagents SDK. "
            f"Run: {_cmd('huggingface')}",
        ),
    ],
    ids=[
        "H1-config",
        "H2-serve-fastapi",
        "H2-serve-uvicorn",
        "H2-serve-pydantic_settings",
        "H6-dspy",
        "H7-mcp",
        "H10-langchain",
        "H11-openhands",
        "H12-huggingface",
    ],
)
def test_an_import_gate_names_the_install_command(
    fresh_imports: pytest.MonkeyPatch, module: str, blocked: str, expected: str
) -> None:
    error = _import_fresh(fresh_imports, module, blocked)

    assert str(error) == expected


@pytest.mark.parametrize(
    ("platform_name", "machine", "note"),
    [
        ("darwin", "arm64", ""),
        (
            "linux",
            "x86_64",
            " — note: MLX is supported only on Apple Silicon (macOS arm64); "
            "the current platform is not arm64 (linux/x86_64).",
        ),
    ],
    ids=["H17-apple-silicon", "H17-elsewhere"],
)
def test_the_mlx_gate_names_the_install_command_before_its_platform_note(
    monkeypatch: pytest.MonkeyPatch, platform_name: str, machine: str, note: str
) -> None:
    monkeypatch.setattr(sys, "platform", platform_name)
    monkeypatch.setattr(platform, "machine", lambda: machine)

    error = _import_fresh(monkeypatch, "cantus.model.providers.mlx", "mlx_lm")

    assert str(error) == f"MLXChatModel requires the mlx-lm package. Run: {_cmd('mlx')}" + note


@pytest.fixture
def mcp_without_entry_points(monkeypatch: pytest.MonkeyPatch) -> Iterator[types.ModuleType]:
    """``cantus.adapters.mcp`` imported against an ``mcp`` module that has neither entry point."""
    for name in list(sys.modules):
        if name == "cantus.adapters.mcp" or name == "mcp" or name.startswith("mcp."):
            monkeypatch.delitem(sys.modules, name)
    monkeypatch.setitem(sys.modules, "mcp", types.ModuleType("mcp"))
    adapters = importlib.import_module("cantus.adapters")
    before = vars(adapters).get("mcp")
    yield importlib.import_module("cantus.adapters.mcp")
    # Imported against the fake: no later test may see it. monkeypatch puts back the module
    # it recorded, and the package attribute goes back with it.
    del sys.modules["cantus.adapters.mcp"]
    if before is None:
        vars(adapters).pop("mcp", None)
    else:
        adapters.mcp = before  # type: ignore[attr-defined]


def test_mcp_without_a_server_entry_point_names_the_install_command(
    mcp_without_entry_points: types.ModuleType,
) -> None:
    with pytest.raises(RuntimeError) as info:
        mcp_without_entry_points._start_server(
            name="n",
            version="1",
            tools=[],
            backing_tools=[],
            transport="stdio",
            host="127.0.0.1",
            port=0,
        )

    assert str(info.value) == (
        "mcp SDK present but missing the expected `mcp.server.Server` entry point; "
        f"check the SDK changelog and install a compatible version: {_cmd('mcp')}"
    )


def test_mcp_without_a_client_entry_point_names_the_install_command(
    mcp_without_entry_points: types.ModuleType,
) -> None:
    with pytest.raises(RuntimeError) as info:
        mcp_without_entry_points._mcp_list_tools(transport="stdio", command_or_url="x")

    assert str(info.value) == (
        "mcp SDK present but missing the expected `mcp.client` entry point; "
        f"install a compatible version: {_cmd('mcp')}"
    )


@pytest.mark.parametrize(
    ("provider", "group"),
    [
        ("openai", "openai"),
        ("anthropic", "anthropic"),
        ("google", "google"),
        ("groq", "groq"),
        ("nvidia", "openai"),
        ("ollama", "openai"),
        ("mlx", "mlx"),
        ("omlx", "openai"),
    ],
)
def test_load_chat_model_names_the_install_command_for_the_provider(
    monkeypatch: pytest.MonkeyPatch, provider: str, group: str
) -> None:
    from cantus.model.factory import load_chat_model

    _block(monkeypatch, f"cantus.model.providers.{provider}")

    with pytest.raises(ImportError) as info:
        load_chat_model(f"{provider}/some-model")

    assert str(info.value) == (
        f"adapter for provider {provider!r} requires its optional extras. Run: {_cmd(group)}"
    )


def test_the_loader_names_the_install_command(monkeypatch: pytest.MonkeyPatch) -> None:
    from cantus.model.loader import _load_with_quant_config

    _block(monkeypatch, "torch")

    with pytest.raises(RuntimeError) as info:
        _load_with_quant_config("some/model", "e2b")

    assert str(info.value) == (
        f"Loader requires the `runtime` extras. Install with: {_cmd('runtime')}"
    )


def test_bm25_memory_names_the_install_command(monkeypatch: pytest.MonkeyPatch) -> None:
    from cantus.protocols.memory import BM25Memory, Turn

    _block(monkeypatch, "rank_bm25")
    memory = BM25Memory()
    memory.remember(Turn(user="hi", assistant="hello"))

    with pytest.raises(RuntimeError) as info:
        memory.recall("hi")

    assert str(info.value) == (
        f"BM25Memory requires the `rank-bm25` package. Install with: {_cmd('memory')}"
    )


def test_embedding_memory_names_the_install_command(monkeypatch: pytest.MonkeyPatch) -> None:
    from cantus.protocols.memory import EmbeddingMemory

    _block(monkeypatch, "sentence_transformers")

    with pytest.raises(RuntimeError) as info:
        EmbeddingMemory()._ensure_model()

    assert str(info.value) == (
        f"EmbeddingMemory requires `sentence-transformers`. Install with: {_cmd('memory')}"
    )


@pytest.mark.parametrize(
    ("argv", "blocked", "expected"),
    [
        (["serve", "--registry-import", "tests.cli.fixture_registry:registry"], "uvicorn", H3_LINE),
        (["tui", "--url", "http://127.0.0.1:8765"], "textual", H4_LINE),
    ],
    ids=["H3", "H4"],
)
def test_the_cli_prints_one_line_with_the_install_command(
    monkeypatch: pytest.MonkeyPatch, argv: list[str], blocked: str, expected: str
) -> None:
    _block(monkeypatch, blocked)

    code, _, err = _run_cli(argv)

    assert code == 1
    assert err == expected + "\n"


@pytest.mark.parametrize("columns", ["40", "200"])
def test_cantus_tui_help_names_the_install_command(
    monkeypatch: pytest.MonkeyPatch, columns: str
) -> None:
    monkeypatch.setenv("COLUMNS", columns)

    code, out, _ = _run_cli(["tui", "--help"])

    assert code == 0
    assert f"Requires the tui extra: {_cmd('tui')}." in " ".join(out.split())


# --- hints stated in docstrings and comments (P1-P11), and the scans (D29, X4) ------------

_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("path", "where", "expected"),
    [
        ("cantus/__init__.py", "#", 'pip install "cantus-agent[serve]"'),
        ("cantus/__init__.py", "__getattr__", 'pip install "cantus-agent[serve]"'),
        ("cantus/adapters/mcp.py", "module", 'pip install "cantus-agent[mcp]"'),
        ("cantus/adapters/mcp_server.py", "module", 'pip install "cantus-agent[mcp]"'),
        ("cantus/adapters/mcp_server.py", "#", 'pip install "cantus-agent[mcp]"'),
        ("cantus/adapters/huggingface.py", "module", 'pip install "cantus-agent[huggingface]"'),
        (
            "cantus/model/factory.py",
            "load_chat_model",
            'pip install "cantus-agent[<extras-group>]"',
        ),
        ("cantus/model/providers/nvidia.py", "module", 'pip install "cantus-agent[openai]"'),
        ("cantus/model/providers/ollama.py", "module", 'pip install "cantus-agent[openai]"'),
        ("cantus/model/providers/ollama.py", "module", 'pip install "cantus-agent[ollama]"'),
        ("cantus/model/providers/omlx.py", "module", 'pip install "cantus-agent[openai]"'),
        ("cantus/model/providers/omlx.py", "module", 'pip install "cantus-agent[omlx]"'),
        ("cantus/adapters/__init__.py", "module", "pip install cantus-agent"),
    ],
    ids=["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9a", "P9b", "P10a", "P10b", "P11"],
)
def test_a_stated_hint_names_the_distribution(path: str, where: str, expected: str) -> None:
    """Each docstring or comment that tells the reader an install command states it whole.

    The text must sit on one line of the docstring or comment, so a hint wrapped across two
    lines does not pass.
    """
    source = (_ROOT / path).read_text(encoding="utf-8")
    if where == "#":
        texts = [line for line in source.splitlines() if line.lstrip().startswith("#")]
    else:
        tree = ast.parse(source)
        node: ast.AST = tree
        if where != "module":
            node = next(
                n
                for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == where
            )
        docstring = ast.get_docstring(node, clean=False)  # type: ignore[arg-type]
        assert docstring is not None
        texts = docstring.splitlines()

    assert any(expected in text for text in texts), f"{path} ({where}) lacks {expected!r}"


def _package_files() -> list[Path]:
    """The tracked files under ``cantus/``, never an empty list.

    The variables that point git at another repository or index (set inside git hooks) are
    dropped, so the listing is this checkout's. An empty listing would let every scan pass
    without reading anything.
    """
    redirecting = {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"}
    env = {key: value for key, value in os.environ.items() if key not in redirecting}
    listed = subprocess.run(
        ["git", "ls-files", "-z", "cantus"], cwd=_ROOT, env=env, capture_output=True, check=True
    ).stdout.decode()
    files = [_ROOT / name for name in listed.split("\0") if name]
    listed_helper = any(path.name == "_install_hint.py" for path in files)
    assert listed_helper, "git ls-files did not list cantus/_install_hint.py"
    return files


def _lines_matching(pattern: re.Pattern[str]) -> list[str]:
    found = []
    for path in _package_files():
        if path.suffix == ".typed":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if pattern.search(line):
                found.append(f"{path.relative_to(_ROOT)}:{number}: {line.strip()}")
    return found


def test_no_file_in_the_package_names_the_wrong_distribution() -> None:
    """No ``cantus[...]`` and no ``pip install cantus`` anywhere under ``cantus/``, no exceptions."""
    assert _lines_matching(_WRONG_INSTALL_NAME) == []


_UNQUOTED_REQUIREMENT = re.compile(r"""install[ ]+(?:-[\w-]+[ ]+)*'?cantus-agent\[""")


def test_an_install_command_quotes_the_requirement_in_double_quotes() -> None:
    """``install cantus-agent[x]`` bare or in single quotes fails in some shell; double quotes do not."""
    assert _lines_matching(_UNQUOTED_REQUIREMENT) == []


def test_only_the_helper_spells_out_an_install_command() -> None:
    """Every raised or printed hint gets its command from ``install_command``.

    A string constant (f-string parts included) that is not a docstring and holds
    ``pip install`` is a hint written by hand, which would miss the uv form.
    """
    found = []
    for path in _package_files():
        if path.suffix != ".py" or path.name == "_install_hint.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        docstrings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                first = node.body[0] if node.body else None
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    docstrings.add(id(first.value))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docstrings
                and "pip install" in node.value
            ):
                found.append(f"{path.relative_to(_ROOT)}:{node.lineno}")
    assert found == []


class _FailingFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """A meta-path finder for which ``name`` is installed but raises ``error`` when it loads.

    It stands for a module that is there and cannot be imported, for example because one of
    its own dependencies is missing (stage 6 J-3, delta F1).
    """

    def __init__(self, name: str, error: ImportError) -> None:
        self.name = name
        self.error = error

    def find_spec(
        self, fullname: str, path: object, target: object = None
    ) -> importlib.machinery.ModuleSpec | None:
        return importlib.machinery.ModuleSpec(fullname, self) if fullname == self.name else None

    def exec_module(self, module: types.ModuleType) -> None:
        raise self.error


# How an installed module can fail to import. `cantus serve` only looks whether its modules are
# there, so each of these must come out as it is; `cantus tui` imports textual to find out, so
# its check has to tell all three from an absent textual, by the exception's type and its name.
_BROKEN: dict[str, Callable[[str], ImportError]] = {
    "missing-dependency": lambda module: ModuleNotFoundError(
        "No module named 'h11'", name="h11"
    ),
    "missing-submodule": lambda module: ModuleNotFoundError(
        f"No module named '{module}.sub'", name=f"{module}.sub"
    ),
    "other-import-error": lambda module: ImportError(
        f"cannot import name 'X' from partially initialized module '{module}'", name=module
    ),
}


def _install_failing_finder(
    monkeypatch: pytest.MonkeyPatch, module: str, error: ImportError
) -> None:
    for loaded in list(sys.modules):
        if loaded == module or loaded.startswith(f"{module}."):
            monkeypatch.delitem(sys.modules, loaded)
    monkeypatch.setattr(sys, "meta_path", [_FailingFinder(module, error), *sys.meta_path])


def _plain_registry(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, extra: str = "") -> str:
    """Write a registry module that imports nothing from the serve extra; return its spec."""
    source = f"{extra}\nfrom cantus.core.registry import Registry\n\nregistry = Registry()\n"
    (tmp_path / "plain_registry.py").write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(tmp_path)
    # Recorded as absent, so monkeypatch removes the imported module again.
    monkeypatch.setitem(sys.modules, "plain_registry", None)
    del sys.modules["plain_registry"]
    return "plain_registry:registry"


def test_cantus_serve_loads_the_registry_before_fastapi(
    fresh_imports: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Checking for the extra does not import FastAPI.

    FastAPI's own imports can fail or warn (with warnings as errors), and that must not stand
    in front of an error in the student's registry module.
    """
    for loaded in list(sys.modules):
        if loaded == "fastapi" or loaded.startswith("fastapi."):
            fresh_imports.delitem(sys.modules, loaded)
    check = "import sys\nraise ImportError(f\"fastapi loaded: {'fastapi' in sys.modules}\")"

    code, _, err = _run_cli(
        ["serve", "--registry-import", _plain_registry(fresh_imports, tmp_path, check)]
    )

    assert code == 1
    assert "fastapi loaded: False" in err


@pytest.mark.parametrize("kind", sorted(_BROKEN))
@pytest.mark.parametrize("module", _SERVE_MODULES)
def test_cantus_serve_shows_the_error_of_a_broken_install(
    fresh_imports: pytest.MonkeyPatch, tmp_path: Path, module: str, kind: str
) -> None:
    """Only an absent module of the extra means the extra is missing; any other failure shows."""
    spec = _plain_registry(fresh_imports, tmp_path)
    error = _BROKEN[kind](module)
    cli = importlib.import_module("cantus.cli")  # outside pytest.raises: `main` must raise
    _install_failing_finder(fresh_imports, module, error)

    with pytest.raises(ImportError) as info, redirect_stderr(io.StringIO()) as err:
        cli.main(["serve", "--registry-import", spec])

    assert info.value is error
    assert err.getvalue() == ""


@pytest.mark.parametrize("kind", sorted(_BROKEN))
def test_cantus_tui_shows_the_error_of_a_broken_textual(
    monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    error = _BROKEN[kind]("textual")
    cli = importlib.import_module("cantus.cli")
    _install_failing_finder(monkeypatch, "textual", error)

    with pytest.raises(ImportError) as info, redirect_stderr(io.StringIO()) as err:
        cli.main(["tui", "--url", "http://127.0.0.1:8765"])

    assert info.value is error
    assert err.getvalue() == ""
