"""scripts/lowest_versions.py: is an environment really at the declared lower bounds (T-0034)?

The job `lowest` runs it before the suite. Here it reads made-up metadata; that it holds for the
real packages is what the job shows.
"""

from __future__ import annotations

import importlib.util
from importlib import metadata
from pathlib import Path
from types import SimpleNamespace

import pytest

import cantus

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "lowest_versions.py"
_SPEC = importlib.util.spec_from_file_location("lowest_versions", _SCRIPT)
assert _SPEC and _SPEC.loader
script = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(script)

_REQUIRES = [
    "pydantic>=2.0",
    'httpx<1,>=0.27; extra == "serve"',
    'websockets>=13; extra == "serve"',
    'cantus-agent[openai,groq]; extra == "providers"',
    'openai<2,>=1.50; extra == "openai"',
    'groq>=0.11; extra == "groq"',
    'torch>=2.1.0; extra == "runtime"',
    "bitsandbytes>=0.43.0; sys_platform == 'linux' and extra == 'runtime'",
]


def _installed(monkeypatch: pytest.MonkeyPatch, **versions: str) -> None:
    def version(name: str) -> str:
        try:
            return versions[name.replace("-", "_")]
        except KeyError:
            raise metadata.PackageNotFoundError(name) from None

    monkeypatch.setattr(script.metadata, "version", version)
    monkeypatch.setattr(script.importlib, "import_module", lambda name: None)


def test_the_bounds_are_those_of_the_core_and_of_the_named_extras() -> None:
    assert script.declared(_REQUIRES, set()) == {"pydantic": "2.0"}
    assert script.declared(_REQUIRES, {"serve", "providers"}) == {
        "pydantic": "2.0",
        "httpx": "0.27",
        "websockets": "13",
        "openai": "1.50",
        "groq": "0.11",
    }
    with pytest.raises(SystemExit, match="cannot judge the marker"):
        script.declared(_REQUIRES, {"runtime"})
    with pytest.raises(SystemExit, match="cannot judge the marker"):
        script.declared(["tomli>=2; python_version < '3.11'"], set())
    with pytest.raises(SystemExit, match="httpx has two bounds, 0.27 and 0.28"):
        script.declared([*_REQUIRES, 'httpx>=0.28; extra == "tui"'], {"serve", "tui"})


def test_an_environment_at_its_bounds_has_no_problem(monkeypatch: pytest.MonkeyPatch) -> None:
    _installed(monkeypatch, httpx="0.27.0", websockets="13.0", pydantic="2.7.0")
    bounds = script.declared(_REQUIRES, {"serve"})
    assert script.problems(bounds, {"pydantic": "fastapi asks for more"}) == []


@pytest.mark.parametrize(
    ("versions", "lifted", "said"),
    [
        ({"httpx": "0.28.1"}, {}, "httpx is 0.28.1, not 0.27"),
        ({"httpx": "0.27.1"}, {}, "httpx is 0.27.1, not 0.27"),
        ({"httpx": "0.27.0"}, {"httpx": "nothing any more"}, "take it out of LIFTED"),
        ({}, {}, "httpx is not installed"),
    ],
    ids=["another minor", "another patch", "no longer lifted", "missing"],
)
def test_a_dependency_away_from_its_bound_is_named(
    versions: dict, lifted: dict, said: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    _installed(monkeypatch, **versions)
    [line] = script.problems({"httpx": "0.27"}, lifted)
    assert said in line


def test_a_dependency_without_a_bound_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    _installed(monkeypatch, httpx="0.27.0")
    assert script.problems({"httpx": None}, {}) == ["httpx has no lower bound"]


def test_a_package_that_cannot_be_imported_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    _installed(monkeypatch, pynacl="1.5.0")

    def broken(name: str) -> None:
        raise ImportError(f"no {name}")

    monkeypatch.setattr(script.importlib, "import_module", broken)
    [line] = script.problems({"pynacl": "1.5"}, {})
    assert "pynacl 1.5.0 cannot be used: ImportError: no nacl.signing" in line


def test_a_provider_whose_client_cannot_be_made_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    _installed(monkeypatch, groq="0.11.0")

    def client(api_key: str) -> None:
        raise TypeError("unexpected keyword argument 'proxies'")

    monkeypatch.setattr(script.importlib, "import_module", lambda name: SimpleNamespace(Groq=client))
    [line] = script.problems({"groq": "0.11"}, {})
    assert "groq 0.11.0 cannot be used: TypeError: unexpected keyword argument 'proxies'" in line


def test_every_provider_has_its_client() -> None:
    assert set(script.CLIENTS) | {"pydantic"} == set(script.declared(metadata.requires("cantus-agent"), {"providers"}))


def test_only_pydantic_is_let_off() -> None:
    """Every name here is a bound that the first line of the job does not test."""
    assert list(script.LIFTED) == ["pydantic"]


def test_a_tool_runs_through_an_agent() -> None:
    assert script.run_a_tool() == []


@pytest.mark.parametrize(("runs", "answer"), [(False, "42"), (True, "41")], ids=["tool not run", "wrong answer"])
def test_an_agent_that_goes_wrong_is_named(runs: bool, answer: str, monkeypatch: pytest.MonkeyPatch) -> None:
    class Wrong(cantus.Agent):
        def run(self, query: str) -> SimpleNamespace:  # type: ignore[override]
            if runs:
                super().run(query)
            return SimpleNamespace(stream=[SimpleNamespace(answer=answer)])

    monkeypatch.setattr(cantus, "Agent", Wrong)
    [line] = script.run_a_tool()
    assert "did not run the tool as asked" in line


@pytest.mark.parametrize("found", [[], ["httpx is not installed"]])
def test_a_problem_ends_the_script_with_1(found: list, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "problems", lambda bounds, lifted: found)
    monkeypatch.setattr(script, "run_a_tool", lambda: [])
    assert script.main(["serve"]) == script.main(["--core"]) == (1 if found else 0)


@pytest.mark.parametrize(
    ("extras", "names"), [([], {"pydantic"}), (["providers"], {"pydantic", "openai", "anthropic", "google-genai", "groq"})]
)
def test_the_core_has_no_lifted_package_and_runs_a_tool(extras: list, names: set, monkeypatch: pytest.MonkeyPatch) -> None:
    seen = []
    monkeypatch.setattr(script, "problems", lambda bounds, lifted: seen.append((bounds, lifted)) or [])
    monkeypatch.setattr(script, "run_a_tool", lambda: ["it did not run"])
    assert script.main(["--core", *extras]) == 1
    assert [(set(bounds), lifted) for bounds, lifted in seen] == [(names, {})]


@pytest.mark.parametrize("arguments", [[], ["--cores"], ["serve", "--core"], ["dev", "serv"], ["--core", "serv"]])
def test_a_mistyped_call_says_how_to_use_it(arguments: list) -> None:
    assert script.main(arguments) == 2
