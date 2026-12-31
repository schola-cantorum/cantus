"""Tests for the guardrails this repository claims to have.

A *claimed guardrail* is an automated check that one of this project's own
documents asserts exists. An *unimplemented guardrail* is a claimed guardrail
with no implementation — the failure mode this module exists to prevent, because
nothing else in the suite can tell that a documented tool has no implementation.

These tests assert observable facts about the repository's own configuration and
documentation. They say nothing about how the underlying tools behave: running
the linter in CI is the check on the linter, not this module's job. They must
therefore pass regardless of which lint findings happen to exist today. Where a
workflow step itself decides (the audit, the count of the memory tests, the
version of a release), a test
runs the step's shell on made-up input (T-0072).

Feature: unimplemented-guardrails (see .proj.specs/_legacy/unimplemented-guardrails.md)
"""

from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

if sys.version_info < (3, 11):
    pytest.skip("tomllib requires Python 3.11+", allow_module_level=True)

import tomllib

import yaml

from tests.version_form import is_release_or_dev

_ROOT = Path(__file__).resolve().parent.parent
_WORKFLOWS = _ROOT / ".github" / "workflows"
_CONTRIBUTING = _ROOT / "CONTRIBUTING.md"
_PYPROJECT = _ROOT / "pyproject.toml"

# A backticked token in the Code Style section is read as a claim that the
# project runs that tool — by default, so that a tool nobody taught this module
# about is still caught. Two things narrow it, both structural rather than
# curated: tools are lowercase distribution names, which excludes the section's
# protocol and exception-type names (they are CapWords); and this short set
# holds the lowercase words that are demonstrably not tools.
#
# An allowlist of known tool names was the first attempt and is the wrong shape:
# it only catches the tools it already knows, which is the maintenance
# obligation this invariant exists to remove.
_NOT_TOOLS = frozenset({"cantus", "python"})

# Backticked filenames are not tool claims. Excluded by suffix rather than by
# name so that naming a new config file never needs this module updated.
_FILENAME_SUFFIXES = (".toml", ".md", ".py", ".yml", ".yaml", ".json", ".cfg", ".ini", ".txt")


def _load_workflow(name: str) -> dict:
    path = _WORKFLOWS / name
    assert path.is_file(), f"{path.relative_to(_ROOT)} missing"
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _run_steps(job: dict) -> list[str]:
    """Every shell command the job runs, as raw strings."""
    return [step["run"] for step in job.get("steps", []) if "run" in step]


def _lint_jobs(workflow: dict) -> dict[str, dict]:
    """Jobs that invoke the linter's check mode."""
    return {
        name: job
        for name, job in workflow.get("jobs", {}).items()
        if any("ruff check" in cmd for cmd in _run_steps(job))
    }


def _dev_dependency_names() -> set[str]:
    with _PYPROJECT.open("rb") as fh:
        cfg = tomllib.load(fh)
    dev = cfg["project"]["optional-dependencies"]["dev"]
    # Strip version specifiers, extras and environment markers.
    return {re.split(r"[<>=!~;\[\s]", entry, maxsplit=1)[0].strip().lower() for entry in dev}


def _code_style_section(text: str) -> str:
    """The Code Style section of the contributor guide, heading excluded."""
    match = re.search(r"^## Code Style\s*$(.*?)^## ", text, re.MULTILINE | re.DOTALL)
    assert match, "CONTRIBUTING.md has no '## Code Style' section"
    return match.group(1)


def _tools_named_in(section: str) -> set[str]:
    """Tooling names the section claims the project uses.

    Args:
        section: Markdown body of the contributor guide's Code Style section.

    Returns:
        Every backticked lowercase token that is not a known non-tool. The
        default is to treat a token as a tool claim, so a tool this module has
        never heard of is still caught. Two structural exclusions: CapWords
        tokens (protocol names, exception types) and filenames.
    """
    tokens = set(re.findall(r"`([A-Za-z][\w.-]*)`", section))
    lowercase = {t for t in tokens if re.fullmatch(r"[a-z][a-z0-9_.-]*", t)}
    named = {t for t in lowercase if not t.endswith(_FILENAME_SUFFIXES)}
    return named - _NOT_TOOLS


# --- The lint guardrail ---------------------------------------------------


def test_test_workflow_declares_a_lint_job() -> None:
    """CI runs the linter, so 'CI enforces lint' describes something real."""
    workflow = _load_workflow("test.yml")
    lint = _lint_jobs(workflow)

    assert lint, (
        "no job in test.yml runs 'ruff check' — CONTRIBUTING claims CI enforces "
        "lint, so a job must exist that does"
    )


def test_lint_job_is_separate_from_the_test_job() -> None:
    """A lint failure and a test failure are different findings."""
    workflow = _load_workflow("test.yml")
    lint = _lint_jobs(workflow)

    for name, job in lint.items():
        assert not any(
            "pytest" in cmd for cmd in _run_steps(job)
        ), f"job '{name}' runs both the linter and the tests; keep them separate"


def test_lint_job_runs_once_not_across_a_matrix() -> None:
    """Lint results are platform-independent, so a matrix repeats identical work."""
    workflow = _load_workflow("test.yml")

    for name, job in _lint_jobs(workflow).items():
        assert not job.get("strategy", {}).get("matrix"), (
            f"lint job '{name}' declares a strategy matrix; lint results do not "
            "vary by platform or Python version"
        )
        assert isinstance(job.get("runs-on"), str), (
            f"lint job '{name}' must pin a single runner"
        )


def test_lint_job_does_not_enforce_formatting() -> None:
    """A formatter check is out of scope; it would report the whole tree."""
    workflow = _load_workflow("test.yml")

    for name, job in _lint_jobs(workflow).items():
        assert not any("ruff format" in cmd for cmd in _run_steps(job)), (
            f"lint job '{name}' runs a formatter check — that is a separate "
            "change with a separate diff"
        )


def test_the_lint_rule_set_is_declared_not_inherited() -> None:
    """A check whose verdict moves with its tool version is not a guardrail.

    Ruff's *default* selection widens between releases — 0.16 turned on isort,
    pyupgrade and several RUF rules that 0.15 left off. With an unpinned
    ``ruff>=...`` requirement that made the lint verdict depend on which version
    happened to resolve: clean locally, 146 findings in CI. Declaring the set
    fixes the answer regardless of which ruff runs.
    """
    with _PYPROJECT.open("rb") as fh:
        cfg = tomllib.load(fh)

    select = cfg.get("tool", {}).get("ruff", {}).get("lint", {}).get("select")

    assert select, (
        "[tool.ruff.lint].select is not declared, so the lint job checks "
        "whatever rule set the installed ruff happens to default to"
    )


# --- The invariant that catches the next stale tool reference -------------


def test_every_tool_named_in_code_style_is_installed() -> None:
    """Naming a tool in the contributor guide is a claim that it is available.

    This is the assertion that generalises. It caught `black` — named with a
    line length, present in no dependency group, configured nowhere — and it
    will catch whatever is named next without being taught about it.
    """
    section = _code_style_section(_CONTRIBUTING.read_text(encoding="utf-8"))
    declared = _dev_dependency_names()

    for tool in sorted(_tools_named_in(section)):
        assert tool in declared, (
            f"CONTRIBUTING's Code Style section names '{tool}', but '{tool}' is "
            f"not in the dev dependency group. Either add it there, or stop "
            f"claiming the project uses it. If '{tool}' is not a tool at all, "
            f"add it to _NOT_TOOLS."
        )


def test_the_invariant_detects_a_tool_that_is_not_installed() -> None:
    """The invariant is only worth having if it fails on the shape it targets."""
    synthetic = "- **Python** — `isort` with a profile, plus `ruff` default rules.\n"

    named = _tools_named_in(synthetic)

    assert named == {"isort", "ruff"}
    assert "isort" not in _dev_dependency_names()


def test_the_invariant_catches_a_tool_it_was_never_taught_about() -> None:
    """The point of the invariant: it must not need teaching.

    An allowlist of known tool names would pass every other test in this module
    and still miss this one, which is why the check defaults to treating a
    backticked lowercase token as a claim.
    """
    synthetic = "- **Python** — `refurb` for lint hints, `docformatter` for docstrings.\n"

    assert _tools_named_in(synthetic) == {"refurb", "docformatter"}


def test_the_invariant_ignores_backticked_filenames() -> None:
    """A config file named in prose is not a claim that a tool is installed."""
    synthetic = "- **Python** — rule set declared in `pyproject.toml`, run by `ruff`.\n"

    assert _tools_named_in(synthetic) == {"ruff"}


def test_the_invariant_ignores_backticked_non_tools() -> None:
    """Exception types and protocol names in the same section are not claims."""
    synthetic = (
        "- **Naming** — protocol classes stay unprefixed (`Tool`, `Memory`).\n"
        "- **No silent fallback** — prefer raising `ImportError` or `TypeError`.\n"
    )

    assert _tools_named_in(synthetic) == set()


# --- The supply-chain guardrail (ADR-0001) ---------------------------------

# The project declares mutually exclusive extras, so no single dependency set
# covers the whole install surface. These are the three groups that between them
# do, and the audit must keep covering all of them: dropping one silently
# narrows the guardrail without changing anything a reader would notice.
_AUDIT_GROUPS = frozenset({"main", "openhands", "mlx"})
# The distribution is `pip-audit`, the module `pip_audit`; a step may use either.
_AUDIT_TOOL = re.compile(r"\bpip[-_]audit\b")


def _audit_jobs(workflow: dict) -> dict[str, dict]:
    return {
        name: job
        for name, job in workflow.get("jobs", {}).items()
        if any(_AUDIT_TOOL.search(cmd) for cmd in _run_steps(job))
    }


def test_supply_chain_workflow_exists_and_is_separate_from_tests() -> None:
    """A supply-chain red and a test red must be distinguishable at a glance."""
    workflow = _load_workflow("supply-chain.yml")

    assert _audit_jobs(workflow), (
        "supply-chain.yml declares no job running pip-audit — the ARCH-2 "
        "supply-chain item claims this control exists"
    )

    test_workflow = _load_workflow("test.yml")
    assert not _audit_jobs(test_workflow), (
        "the dependency audit runs inside test.yml; it belongs in its own "
        "workflow so its red badge is distinguishable from a test failure"
    )


def test_supply_chain_workflow_runs_on_pull_requests_and_a_schedule() -> None:
    """The schedule is what catches an advisory published after the last merge."""
    workflow = _load_workflow("supply-chain.yml")
    # PyYAML resolves the bare `on:` key to the boolean True.
    triggers = workflow.get("on", workflow.get(True, {}))

    assert "pull_request" in triggers, "supply-chain.yml is not triggered by pull requests"
    assert "schedule" in triggers, (
        "supply-chain.yml has no schedule; without one, an advisory published "
        "after the last merge is never noticed"
    )


def test_supply_chain_audit_covers_all_three_install_groups() -> None:
    """Mutually exclusive extras mean one combination cannot cover the surface."""
    workflow = _load_workflow("supply-chain.yml")

    covered: set[str] = set()
    for job in _audit_jobs(workflow).values():
        for entry in job.get("strategy", {}).get("matrix", {}).get("include", []):
            covered.add(str(entry.get("group")))

    missing = _AUDIT_GROUPS - covered
    assert not missing, (
        f"the dependency audit does not cover {sorted(missing)}. A single-"
        f"combination audit omits the transitive dependency the ARCH-2 item "
        f"was written about."
    )


def test_supply_chain_finding_fails_the_workflow() -> None:
    """A finding must fail, not warn — a warning nobody reads is not a guardrail."""
    workflow = _load_workflow("supply-chain.yml")

    for name, job in _audit_jobs(workflow).items():
        assert "continue-on-error" not in job, (
            f"job '{name}' is continue-on-error, so a finding cannot fail the "
            f"workflow"
        )
        for step in job.get("steps", []):
            if _AUDIT_TOOL.search(step.get("run", "")):
                assert "continue-on-error" not in step, (
                    f"the audit step in job '{name}' is continue-on-error"
                )


# --- The Python versions that CI covers (T-0072) ----------------------------
#
# Listing a version in a matrix proves nothing while a step still names another one, so these
# tests follow the version from the matrix to the step that installs it.

_TESTED = ["3.10", "3.11", "3.12", "3.13", "3.14", "3.15"]
_MAY_FAIL = "3.15"


def _job(workflow: str, name: str) -> dict:
    jobs = _load_workflow(workflow)["jobs"]
    assert name in jobs, f"{workflow} has no job '{name}'"
    return jobs[name]


def _setup_python(job: dict) -> dict:
    """The one ``actions/setup-python`` step of a job."""
    steps = [s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/setup-python")]
    assert len(steps) == 1, "a job installs exactly one Python"
    return steps[0]


def _every_step_runs_and_counts(job: dict) -> bool:
    """No step is conditional, and none may fail without failing the job."""
    return not any({"if", "continue-on-error"} & set(step) for step in job["steps"])


def test_the_suite_runs_on_every_python_and_only_the_newest_may_fail() -> None:
    job = _job("test.yml", "test")

    # Word for word: a cap on a package, another interpreter or a selection of tests would hide here.
    assert [cmd.splitlines() for cmd in _run_steps(job)] == [
        [
            "python -m pip install --upgrade pip",
            'python -m pip install -e ".[dev,serve,providers,tui,huggingface]"',
        ],
        ["pytest"],
    ]
    settings = [_load_workflow("test.yml"), job, *job["steps"]]
    assert not any("PYTEST_ADDOPTS" in str(where.get("env", "")) for where in settings), "it can select tests"
    assert job["strategy"]["matrix"] == {"python-version": _TESTED}
    assert job["strategy"]["fail-fast"] is False
    assert _setup_python(job)["with"]["python-version"] == "${{ matrix.python-version }}"
    assert "${{ matrix.python-version }}" in job["name"]
    assert job["continue-on-error"] == f"${{{{ matrix.python-version == '{_MAY_FAIL}' }}}}"
    assert "if" not in job
    assert _every_step_runs_and_counts(job)


def test_every_declared_python_is_tested_and_may_not_fail() -> None:
    with _PYPROJECT.open("rb") as fh:
        project = tomllib.load(fh)["project"]
    tested = _job("test.yml", "test")["strategy"]["matrix"]["python-version"]
    prefix = "Programming Language :: Python :: 3."
    declared = [c.rsplit(" ", 1)[1] for c in project["classifiers"] if c.startswith(prefix)]

    assert project["requires-python"] == f">={tested[0]}"
    assert declared, "no Python version is declared"
    assert set(declared) <= set(tested) - {_MAY_FAIL}


def test_the_whole_suite_runs_every_week_with_the_newest_packages() -> None:
    """Nothing is locked, so a run installs the newest versions; the schedule notices a change
    in a dependency while nobody pushes (FastAPI 0.170 broke tests/legacy in December 2026)."""
    workflow = _load_workflow("test.yml")
    triggers = workflow.get("on", workflow.get(True, {}))  # as in _trigger_names

    crons = [entry["cron"].split() for entry in triggers.get("schedule", [])]
    assert len(crons) == 1, "test.yml runs on one schedule"
    minute, hour, day, month, weekday = crons[0]
    assert minute.isdigit() and hour.isdigit() and (day, month) == ("*", "*") and weekday in set("0123456")
    assert "workflow_dispatch" in triggers

    job = _job("test.yml", "test")
    assert "if" not in job and _every_step_runs_and_counts(job)
    assert _run_steps(job)[-1].strip() == "pytest"


def test_the_install_smoke_runs_on_both_pythons_on_three_systems() -> None:
    job = _job("cross-platform-install.yml", "install-smoke")

    assert job["strategy"]["matrix"] == {
        "os": ["ubuntu-latest", "macos-latest", "windows-latest"],
        "python": ["3.12", "3.13"],
    }
    assert job["strategy"]["fail-fast"] is False
    assert job["runs-on"] == "${{ matrix.os }}"
    setup = _setup_python(job)
    assert setup["with"]["python-version"] == "${{ matrix.python }}"
    smoke = [step for step in job["steps"] if step.get("run") == "bash scripts/smoke_install.sh"]
    assert [step["env"]["SMOKE_PYTHON"] for step in smoke] == [
        f"${{{{ steps.{setup['id']}.outputs.python-path }}}}"
    ]
    assert "${{ matrix.os }}" in job["name"] and "${{ matrix.python }}" in job["name"]
    assert not {"if", "continue-on-error"} & set(job) and _every_step_runs_and_counts(job)


def test_the_leaving_job_uses_the_python_it_names() -> None:
    job = _job("cross-platform-install.yml", "leaving")

    systems = ["ubuntu-latest", "macos-latest", "windows-latest"]
    assert job["strategy"]["matrix"] == {"os": systems, "python": ["3.10", "3.13"]}
    assert job["runs-on"] == "${{ matrix.os }}"
    assert not {"if", "continue-on-error"} & set(job) and _every_step_runs_and_counts(job)
    assert "${{ matrix.python }}" in job["name"]
    assert _setup_python(job)["with"]["python-version"] == "${{ matrix.python }}"
    lines = [line for cmd in _run_steps(job) for line in cmd.splitlines()]
    assert lines and all(line.startswith("python -m ") for line in lines)


def test_the_audit_covers_both_pythons_and_audits_what_it_installed() -> None:
    job = _job("supply-chain.yml", "audit")
    entries = job["strategy"]["matrix"]["include"]

    # openhands is empty outside 3.12 and mlx outside macOS: there an audit would find nothing.
    assert sorted((e["group"], e["python"], e["os"]) for e in entries) == [
        ("main", "3.12", "ubuntu-latest"),
        ("main", "3.13", "ubuntu-latest"),
        ("mlx", "3.12", "macos-latest"),
        ("mlx", "3.13", "macos-latest"),
        ("openhands", "3.12", "ubuntu-latest"),
    ]
    expects = {"main": "transformers", "openhands": "openhands", "mlx": "mlx-lm"}
    extras = {"main": "all,serve,tui,mcp,langchain,dspy,huggingface", "openhands": "openhands", "mlx": "mlx"}
    for group in _AUDIT_GROUPS:
        same = [(e["extras"], e["expects"], e.get("acknowledged")) for e in entries if e["group"] == group]
        assert same == same[:1] * len(same), f"the entries of '{group}' differ"
        assert same[0][:2] == (extras[group], expects[group])
    assert job["strategy"]["fail-fast"] is False
    assert "${{ matrix.group }}" in job["name"] and "${{ matrix.python }}" in job["name"]

    setup = _setup_python(job)
    assert setup["with"]["python-version"] == "${{ matrix.python }}"
    python = f"${{{{ steps.{setup['id']}.outputs.python-path }}}}"
    for step in job["steps"]:
        if "AUDITED_PYTHON" in step.get("run", ""):
            assert step["env"]["AUDITED_PYTHON"] == python, step["name"]
    runs = _run_steps(job)
    installs = [cmd for cmd in runs if "uv pip install" in cmd]
    assert len(installs) == 2
    assert all('uv pip install --python "$AUDITED_PYTHON" ' in cmd for cmd in installs)
    assert ".[${{ matrix.extras }}]" in installs[0]
    [audit] = [cmd for cmd in runs if "pip_audit" in cmd]
    assert '"$AUDITED_PYTHON" -I -m pip_audit ' in audit
    shared = ["PYSEC-2026-2447", "PYSEC-2026-2193", "PYSEC-2026-2562", "GHSA-f4xh-w4cj-qxq8"]
    hint = "the shared list has no version check: put a new ID on its group's entry; to change the shared list, change `shared` too"
    assert re.findall(r"--ignore-vuln[ =]+[\"']?([\w-]+)", audit) == shared, hint
    assert audit.count("--ignore-vuln") == len(shared) + 1, hint  # and the one for the groups' own IDs
    # Neither the interpreter nor the pip that pip-audit starts takes modules from the checkout.
    calls = re.findall(r'"\$AUDITED_PYTHON" (-\w+)', "\n".join(runs))
    assert set(calls) == {"-I", "-VV"}
    [environment] = [step["env"] for step in job["steps"] if step.get("run") == audit]
    assert environment["PYTHONSAFEPATH"] == "1"
    assert not {"if", "continue-on-error"} & set(job)
    assert _every_step_runs_and_counts(job)


def _before_the_audit(tmp_path: Path, wanted: str, expects: str) -> subprocess.CompletedProcess:
    """Run the step that checks the interpreter, with this test's own as the audited one."""
    job = _job("supply-chain.yml", "audit")
    names = [step.get("name", "") for step in job["steps"]]
    check = names.index("Check what is about to be audited")
    assert check < names.index("Audit installed dependencies")
    step = job["steps"][check]
    assert step["env"]["WANTED_PYTHON"] == "${{ matrix.python }}"
    assert step["env"]["EXPECTS"] == "${{ matrix.expects }}"
    env = {**os.environ, "AUDITED_PYTHON": sys.executable, "WANTED_PYTHON": wanted, "EXPECTS": expects}
    return subprocess.run(["bash", "-e", "-c", step["run"]], env=env, cwd=tmp_path, capture_output=True, text=True)


@pytest.mark.skipif(sys.platform == "win32", reason="the step runs in bash on Linux and macOS")
def test_the_audit_stops_when_the_interpreter_or_the_group_is_not_there(tmp_path: Path) -> None:
    own = f"{sys.version_info.major}.{sys.version_info.minor}"

    right = _before_the_audit(tmp_path, own, "pytest")
    assert right.returncode == 0, right.stderr
    assert f"Python {own}." in right.stdout and f"pytest {pytest.__version__}" in right.stdout
    assert _before_the_audit(tmp_path, "3.9", "pytest").returncode != 0
    assert _before_the_audit(tmp_path, own, "not-installed-anywhere").returncode != 0


@pytest.mark.parametrize(
    ("found", "acknowledged", "status"),
    [(0, "", 0), (1, "", 1), (0, "pkg==1.0:CVE-1", 0), (0, "pkg==0.9:CVE-1", 1), (1, "pkg==1.0:CVE-1", 1)],
    ids=["clean", "a finding", "acknowledged", "stale", "acknowledged and another finding"],
)
@pytest.mark.skipif(sys.platform == "win32", reason="the step runs in bash on Linux and macOS")
def test_a_finding_or_a_stale_acknowledgement_fails_the_audit_step(
    tmp_path: Path, found: int, acknowledged: str, status: int
) -> None:
    """The step itself, with an interpreter that only knows pkg 1.0 and a pip-audit that ends as told."""
    [step] = [s for s in _job("supply-chain.yml", "audit")["steps"] if s["name"] == "Audit installed dependencies"]
    fake = tmp_path / "python"
    ignored = "--ignore-vuln CVE-1" if acknowledged else ""
    fake.write_text(
        f'#!/bin/sh\ncase "$*" in *pip_audit*"{ignored}"*) exit {found};; *pip_audit*) exit 1;;'
        " *pkg) echo 1.0;; *) exit 9;; esac\n"
    )
    fake.chmod(0o755)
    env = {**os.environ, "AUDITED_PYTHON": str(fake), "GROUP_ACKNOWLEDGED": acknowledged}
    done = subprocess.run(["bash", "-e", "-c", step["run"]], env=env, cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == status, done.stdout + done.stderr


def test_the_suite_also_runs_on_the_lowest_declared_versions() -> None:
    """The whole job, word for word: another shell, folder, commit or selection of tests would hide here."""
    with _PYPROJECT.open("rb") as fh:
        python = tomllib.load(fh)["project"]["requires-python"].removeprefix(">=")
    extras = "dev,serve,providers,tui,huggingface"
    lowest = "--resolution lowest-direct"
    job = _job("test.yml", "lowest")
    steps = [{key: value for key, value in step.items() if key != "name"} for step in job["steps"]]

    assert {key: value for key, value in job.items() if key != "steps"} == {
        "name": f"pytest on the lowest declared versions, Python {python}",
        "runs-on": "ubuntu-latest",
        "timeout-minutes": 40,
    }
    assert steps == [
        {"uses": "actions/checkout@v6", "with": {"persist-credentials": False}},
        {"uses": "actions/setup-python@v6", "with": {"python-version": python}},
        {"uses": "astral-sh/setup-uv@v8.1.0", "with": {"enable-cache": False}},
        {"run": f'uv pip install --system {lowest} -e ".[{extras}]"'},
        {"run": f"python scripts/lowest_versions.py {extras.replace(',', ' ')}"},
        {
            "run": 'uv venv --python "$(command -v python)" core\n'
            f"uv pip install --python core/bin/python {lowest} .\n"
            "core/bin/python scripts/lowest_versions.py --core\n"
            f'uv pip install --python core/bin/python {lowest} ".[providers]"\n'
            "core/bin/python scripts/lowest_versions.py --core providers\n"
        },
        {"run": "pytest"},
    ]
    assert f'".[{extras}]"' in _run_steps(_job("test.yml", "test"))[0], "both jobs test the same extras"
    workflow = _load_workflow("test.yml")
    triggers = workflow.get("on", workflow.get(True, {}))
    assert "pull_request" in triggers and not (triggers["pull_request"] or {}), "every pull request"
    assert triggers["push"] == {"branches": ["main"]} and not {"env", "defaults"} & set(workflow)


# --- The release checks its version before it builds (T-0093) ----------------

_RELEASE_TARGET = "${{ github.event_name == 'release' && 'pypi' || inputs.target }}"
_VERSION_CHECK = "Check the version and the tag"


def _version_check() -> dict:
    [step] = [step for step in _job("release.yml", "version")["steps"] if step.get("name") == _VERSION_CHECK]
    return step


def test_a_release_is_checked_before_the_approval_and_the_build() -> None:
    """`version` comes first and holds nothing that could publish. An environment asks for its
    approval before the job starts, so a step inside `publish` would come too late."""
    workflow = _load_workflow("release.yml")
    assert set(workflow["jobs"]) == {"version", "build", "publish"}, "another job could publish without the check"
    assert not {"env", "defaults"} & set(workflow), "they could change how the check runs"
    check, build, publish = (workflow["jobs"][name] for name in ("version", "build", "publish"))

    assert build["needs"] == "version" and publish["needs"] == ["version", "build"]
    for job in (check, build, publish):  # `if: always()` would run a job although the one before it failed
        assert not {"if", "continue-on-error"} & set(job)
    assert check["permissions"] == _READ_ONLY_CONTENTS and "environment" not in check
    assert _every_step_runs_and_counts(check)
    assert not {"env", "defaults"} & set(check) and check["runs-on"] == "ubuntu-latest"
    used = [step["uses"].partition("@")[0] for step in check["steps"] if "uses" in step]
    step = _version_check()
    assert used == ["actions/checkout", "actions/setup-python"] and _run_steps(check) == [step["run"]], (
        "`version` only checks: whatever builds or uploads belongs into another job"
    )
    assert "uses" in check["steps"][0] and check["steps"][-1] == step, "it needs the checkout and Python 3.11"

    assert set(step) == {"name", "env", "run"} and step["env"] == {"TARGET": _RELEASE_TARGET}
    assert "${{" not in step["run"], "the ref is read from the environment, not written into the script"
    assert publish["environment"] == _RELEASE_TARGET
    assert all(_RELEASE_TARGET in job["name"] for job in (check, publish))
    assert build["permissions"] == _READ_ONLY_CONTENTS and "environment" not in build


@pytest.mark.parametrize("key", ["container", "services", "strategy"])
def test_nothing_else_answers_for_the_version_check(key: str) -> None:
    """A container could bring a `python` of its own, which finds every version right. Any key that is
    new here fails, a harmless one too: whoever adds it reads this first."""
    assert _check_job_problems(_job("release.yml", "version")) == []
    assert _check_job_problems({**_job("release.yml", "version"), key: "x"}) == [key]
    other = _job("release.yml", "version")
    other["steps"][0]["with"]["path"] = "elsewhere"
    assert _check_job_problems(other) == ["with"]


def _check_job_problems(job: dict) -> list[str]:
    known = {"name", "runs-on", "permissions", "steps"}
    withs = [step["with"] for step in job["steps"] if "with" in step]
    problems = [] if withs == [{"persist-credentials": False}, {"python-version": "3.12"}] else ["with"]
    return problems + sorted(set(job) - known)


def test_neither_release_job_names_another_commit() -> None:
    """actions/checkout then takes the ref of the run, and stops when its tag has moved since."""
    for name in ("version", "build"):
        [(_, checkout)] = _checkout_steps({"jobs": {name: _job("release.yml", name)}})
        assert not {"ref", "repository"} & set(checkout["with"]), f"'{name}' checks out something else"


_in_bash = pytest.mark.skipif(sys.platform == "win32", reason="the step runs in bash on Linux")


# --- Nothing that can change without a commit here runs beside the token (T-0103)

_PINNED = re.compile(r"[\w-]+/[\w./-]+@[0-9a-f]{40}|docker://[\w./-]+@sha256:[0-9a-f]{64}")
_PYPI_IMAGE = "docker://ghcr.io/pypa/gh-action-pypi-publish@sha256:"
_TOOLS = _ROOT / ".github" / "release-tools.txt"
# The step names the image and not the action, so no default of the action applies, and the
# script in the image stops at a variable that is not set and takes a missing switch as "on".
_UPLOAD = {
    "user": "__token__",
    "password": "",
    "packages-dir": "dist",
    "verify-metadata": "true",
    "skip-existing": "false",
    "verbose": "true",
    "print-hash": "true",
    "attestations": "true",
}
_UPLOADS = [
    ("github.event_name == 'release' || (github.event_name == 'workflow_dispatch' && inputs.target == 'pypi')",
     "https://upload.pypi.org/legacy/"),
    ("github.event_name == 'workflow_dispatch' && inputs.target == 'testpypi'", "https://test.pypi.org/legacy/"),
]


_NOTE_SUMS = """\
sums=$(cd dist && sha256sum -- ./*)
printf 'sums<<END_OF_SUMS\\n%s\\nEND_OF_SUMS\\n' "$sums" | tee -a "$GITHUB_OUTPUT"
"""
_COMPARE = """\
test -n "$SUMS"
printf '%s\\n' "$SUMS" > sums.txt
(cd dist && sha256sum --check --strict ../sums.txt)
test "$(find dist -mindepth 1 | wc -l)" -eq "$(wc -l < sums.txt)"
"""


def _may_publish(permissions: object) -> bool:
    if isinstance(permissions, dict):
        return "id-token" in permissions
    return permissions != "read-all"  # not declared: whatever the repository's setting gives


def _token_problems(workflow: dict) -> list[str]:
    """Every way in which something that nobody here committed could run beside the token."""
    problems = [] if "permissions" not in workflow else ["the workflow: permissions belong to each job"]
    for name, job in workflow["jobs"].items():
        for step in job["steps"]:
            if "uses" in step and not _PINNED.fullmatch(step["uses"]):
                problems.append(f"{name}: {step['uses']} can change")
        if name != "publish" and _may_publish(job.get("permissions", workflow.get("permissions"))):
            problems.append(f"{name}: may ask for the token")
    publish = workflow["jobs"]["publish"]
    if publish.get("permissions") != {"id-token": "write"}:
        problems.append("publish: other permissions than the token")
    odd = {"env", "defaults", "container", "services", "strategy"} & set(publish)
    if odd or publish["runs-on"] != "ubuntu-latest":
        problems.append("publish: something changes how its steps run")
    if len(publish["steps"]) != 4:
        return [*problems, "publish: other steps than download, compare and the two uploads"]
    download, compare, *uploads = publish["steps"]
    if set(download) != {"name", "uses", "with"} or not download["uses"].startswith("actions/download-artifact@"):
        problems.append("publish: the first step does not download")
    elif download["with"] != {"name": "dist", "path": "dist"}:
        problems.append("publish: the download is another one")
    sums = {"SUMS": "${{ needs.build.outputs.sums }}"}
    if {key: compare[key] for key in compare if key != "name"} != {"env": sums, "run": _COMPARE}:
        problems.append("publish: the second step does not compare, or does more")
    if len({step.get("uses") for step in uploads}) != 1:
        problems.append("publish: the trial uses another image")
    for step, (condition, url) in zip(uploads, _UPLOADS):
        if set(step) != {"name", "if", "uses", "with"} or not step["uses"].startswith(_PYPI_IMAGE):
            problems.append("publish: an upload is something else than PyPA's image by its digest")
        elif (step["if"], step["with"]) != (condition, {**_UPLOAD, "repository-url": url}):
            problems.append("publish: an upload has another condition or other inputs")
    return problems


def test_only_what_is_committed_here_runs_beside_the_token() -> None:
    assert _token_problems(_load_workflow("release.yml")) == []


_COMMIT = "pypa/gh-action-pypi-publish@7245906fb61fa33a13554f9d5fb856fe61758086"


def _publish(w: dict) -> dict:
    return w["jobs"]["publish"]


def _step(w: dict, number: int) -> dict:
    return _publish(w)["steps"][number]


# What is changed in a copy of the workflow, and what the check has to say about it.
_WEAKER = {
    "a step more": (lambda w: _publish(w)["steps"].insert(0, {"name": "x", "run": "true"}), "other steps than"),
    "no comparison": (lambda w: _publish(w)["steps"].pop(1), "other steps than"),
    "the comparison last": (lambda w: _publish(w)["steps"].append(_publish(w)["steps"].pop(1)), "does not compare"),
    "the comparison may fail": (lambda w: _step(w, 1).update({"continue-on-error": True}), "does not compare"),
    "a line more in the comparison": (lambda w: _step(w, 1).update(run=_COMPARE + "true\n"), "does not compare"),
    "a value in the script": (
        lambda w: _step(w, 1).update(run="echo '${{ needs.build.outputs.sums }}'"),
        "does not compare",
    ),
    "download by tag": (lambda w: _step(w, 0).update(uses="actions/download-artifact@v8"), "can change"),
    "the action by commit": (lambda w: _step(w, 2).update(uses=_COMMIT), "something else than PyPA's image"),
    "the image by tag": (lambda w: _step(w, 2).update(uses=_PYPI_IMAGE.replace("@sha256:", ":v1.14.3")), "can change"),
    "another image for the trial": (
        lambda w: _step(w, 3).update(uses=_PYPI_IMAGE + "0" * 64),
        "the trial uses another image",
    ),
    "an input left out": (lambda w: _step(w, 2)["with"].pop("password"), "other inputs"),
    "the trial goes to PyPI": (
        lambda w: _step(w, 3)["with"].update({"repository-url": _UPLOADS[0][1]}),
        "other inputs",
    ),
    "a container": (lambda w: _publish(w).update(container="python:3.12"), "how its steps run"),
    "another runner": (lambda w: _publish(w).update({"runs-on": "self-hosted"}), "how its steps run"),
    "a branch": (lambda w: w["jobs"]["build"]["steps"][0].update(uses="actions/checkout@main"), "can change"),
    "a short commit": (lambda w: w["jobs"]["build"]["steps"][0].update(uses="actions/checkout@d23441a"), "can change"),
    "the token for build": (lambda w: w["jobs"]["build"]["permissions"].update({"id-token": "write"}), "ask for the token"),
    "build declares nothing": (lambda w: w["jobs"]["build"].pop("permissions"), "ask for the token"),
    "build may write all": (lambda w: w["jobs"]["build"].update(permissions="write-all"), "ask for the token"),
    "the token for the workflow": (lambda w: w.update(permissions={"id-token": "write"}), "the workflow"),
}


@pytest.mark.parametrize(("change", "says"), _WEAKER.values(), ids=_WEAKER)
def test_the_token_check_rejects(change, says: str) -> None:
    workflow = _load_workflow("release.yml")
    change(workflow)
    assert any(says in problem for problem in _token_problems(workflow)), _token_problems(workflow)


def _requirements(text: str) -> dict[str, str]:
    """Name to the whole entry of a requirements file. As for pip, a line that ends in a backslash goes
    on in the next one, but a comment ends the entry before it and never goes on."""
    tools: dict[str, str] = {}
    entry = ""
    for line in [*text.splitlines(), ""]:
        comment = line.lstrip().startswith("#")
        entry += "" if comment else line.removesuffix("\\")
        if (comment or not line.endswith("\\")) and entry.strip():
            name = re.split(r"[=<>!~ \[;]", entry.strip(), maxsplit=1)[0].lower()
            tools[name] = f"{tools.get(name, '')} {entry}".strip()
            entry = ""
    return tools


def _tool_problems(text: str, needed: list[str]) -> list[str]:
    tools = _requirements(text)
    problems = [
        f"{name}: no fixed version with a hash"
        for name, entry in tools.items()
        if not re.fullmatch(r"[\w.-]+==[\w.]+( +--hash=sha256:[0-9a-f]{64})+", entry)
    ]
    wanted = {"build", "twine", *(re.split(r"[=<>!~ \[;]", n, maxsplit=1)[0].lower() for n in needed)}
    return problems + [f"{name}: missing" for name in sorted(wanted - set(tools))]


def test_the_package_is_built_with_the_listed_tools_only() -> None:
    build = _job("release.yml", "build")
    assert build["runs-on"] == "ubuntu-latest" and not {"env", "defaults", "container", "services"} & set(build)
    steps = [{key: step[key] for key in step if key != "name"} for step in build["steps"]]
    for step in steps:
        step["uses" if "uses" in step else "run"] = step.get("uses", step.get("run", "")).partition("@")[0]
    assert steps == [
        {"uses": "actions/checkout", "with": {"persist-credentials": False}},
        {"uses": "actions/setup-python", "with": {"python-version": "3.12"}},
        {"run": "python -m pip install --require-hashes --only-binary :all: -r .github/release-tools.txt"},
        {"run": "python -m build --no-isolation"},
        {"run": "twine check --strict dist/*"},
        {"id": "sums", "run": _NOTE_SUMS},
        {"uses": "actions/upload-artifact", "with": {"name": "dist", "path": "dist/", "if-no-files-found": "error"}},
    ], "whatever is added here can change the package"
    assert build["outputs"] == {"sums": "${{ steps.sums.outputs.sums }}"}
    needed = tomllib.loads(_PYPROJECT.read_text(encoding="utf-8"))["build-system"]["requires"]
    text = _TOOLS.read_text(encoding="utf-8")
    assert _tool_problems(text, needed) == []
    assert _tool_problems(text, [*needed, "hatchling>=1"]) == ["hatchling: missing"]
    assert _tool_problems(text + "left-pad==1.0\n", needed) == ["left-pad: no fixed version with a hash"]
    index = "# a note \\\n--index-url https://example.org/simple\n"
    assert _tool_problems(index + text, needed), "pip reads the line below a comment, whatever the comment ends in"
    assert _tool_problems("twine>=1\n" + text, needed), "the same tool twice"
    split = "x==1 \\\n# a note\n--hash=sha256:" + "0" * 64 + "\n"
    assert _tool_problems(split + text, needed), "for pip a comment ends the entry before it"
    assert _tool_problems(re.sub(r"(?m)^twine==[\d.]+", "twine>=7", text), needed)


def _shell(script: str, folder: Path, **env: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-e", "-c", script], cwd=folder, env={**os.environ, **env}, capture_output=True, text=True)


@_in_bash
@pytest.mark.parametrize(
    ("change", "passes"),
    [
        (lambda dist: None, True),
        (lambda dist: (dist / "x-1.tar.gz").write_text("changed"), False),
        (lambda dist: (dist / "-").write_text("changed"), False),
        (lambda dist: (dist / "y-1.whl").write_text("extra"), False),
        (lambda dist: (dist / ".hidden").write_text("extra"), False),
        (lambda dist: (dist / "folder").mkdir(), False),
        (lambda dist: (dist / "x-1.whl").unlink(), False),
    ],
    ids=["same", "changed", "changed dash", "extra", "hidden", "folder", "missing"],
)
def test_only_the_files_that_were_built_are_uploaded(tmp_path: Path, change, passes: bool) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "x-1.tar.gz").write_text("source")
    (dist / "x-1.whl").write_text("wheel")
    (dist / "-").write_text("a name that sha256sum could take for its standard input")
    output = tmp_path / "output"
    [made] = [step["run"] for step in _job("release.yml", "build")["steps"] if step.get("id") == "sums"]
    assert _shell(made, tmp_path, GITHUB_OUTPUT=str(output)).returncode == 0
    first, *sums, last = output.read_text().splitlines()
    assert first == f"sums<<{last}" and len(sums) == 3
    change(dist)
    compare = _job("release.yml", "publish")["steps"][1]["run"]
    ended = _shell(compare, tmp_path, SUMS="\n".join(sums))
    assert (ended.returncode == 0) is passes, ended.stdout + ended.stderr
    assert _shell(compare, tmp_path, SUMS="").returncode != 0, "an empty list compares nothing"


def _check_version(folder: Path, version: str | None, **run: str) -> subprocess.CompletedProcess:
    """Run the step on a pyproject.toml with that version, in a run that is described by ``run``."""
    line = "" if version is None else f"version = {json.dumps(version)}\n"
    (folder / "pyproject.toml").write_text(f"[project]\nname = 'x'\n{line}", encoding="utf-8")
    known = {k: v for k, v in os.environ.items() if k not in ("TARGET", "GITHUB_REF_TYPE", "GITHUB_REF_NAME")}
    path = os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]])
    return subprocess.run(
        ["bash", "-e", "-c", _version_check()["run"]],
        env={**known, "PATH": path, **run},
        cwd=folder,
        capture_output=True,
        text=True,
    )


def _on(kind: str | None, name: str | None, target: str = "pypi") -> dict[str, str]:
    run = {"TARGET": target, "GITHUB_REF_TYPE": kind, "GITHUB_REF_NAME": name}
    return {key: value for key, value in run.items() if value is not None}




@_in_bash
@pytest.mark.parametrize("version", ["0.8.0", "10.20.30"])
def test_a_release_on_its_own_tag_goes_on(tmp_path: Path, version: str) -> None:
    done = _check_version(tmp_path, version, **_on("tag", f"v{version}"))
    assert done.returncode == 0, done.stderr
    assert is_release_or_dev(version)


@_in_bash
@pytest.mark.parametrize(
    "version",
    ["0.8.0.dev0", "0.8.0rc1", "0.8.0a1", "0.8.0b1", "0.8.0.post1", "0.8", "0.8.0.1", "v0.8.0", "00.8.0", "0.8.0 ", "0.8.0\n", "٠.٨.٠", "", None],
)
def test_a_version_that_is_no_release_does_not_reach_pypi(tmp_path: Path, version: str | None) -> None:
    done = _check_version(tmp_path, version, **_on("tag", f"v{version}"))
    assert done.returncode != 0
    assert f"has to be X.Y.Z, not {version!r}" in done.stderr
    # The step writes the form out. When tests/version_form.py takes one more of these, this asks what PyPI gets.
    assert not is_release_or_dev(str(version)) or ".dev" in str(version)


@_in_bash
@pytest.mark.parametrize(
    ("kind", "name"),
    [
        ("tag", "v0.7.2"),
        ("tag", "0.8.0"),
        ("tag", "V0.8.0"),
        ("tag", "v0.8.0-1"),
        ("branch", "v0.8.0"),
        ("branch", "main"),
        ("", ""),
        (None, None),
    ],
)
def test_a_run_for_pypi_stands_on_the_tag_of_the_version(
    tmp_path: Path, kind: str | None, name: str | None
) -> None:
    done = _check_version(tmp_path, "0.8.0", **_on(kind, name))
    assert done.returncode != 0
    assert "the tag v0.8.0" in done.stderr and repr(name or "") in done.stderr


@_in_bash
def test_a_trial_on_testpypi_takes_any_version_and_ref(tmp_path: Path) -> None:
    assert _check_version(tmp_path, "0.8.0.dev0", **_on("branch", "main", "testpypi")).returncode == 0
    for target in ("", "PyPI", "testpypi "):
        done = _check_version(tmp_path, "0.8.0", **_on("tag", "v0.8.0", target))
        assert done.returncode != 0 and "neither pypi nor testpypi" in done.stderr, target


@_in_bash
@pytest.mark.parametrize("text", ["v0.8.0;touch made", "$(touch made)", "`touch made`", "v0.8.0\ntouch made"])
def test_a_tag_is_data_and_is_not_run(tmp_path: Path, text: str) -> None:
    for version, name in (("0.8.0", text), (text, f"v{text}")):
        done = _check_version(tmp_path, version, **_on("tag", name))
        assert done.returncode == 1 and repr(text) in done.stderr, done.stderr
        assert not (tmp_path / "made").exists()


_MEMORY_TESTS = "tests/tui/test_client_answers.py"


def _memory_cases() -> int:
    """How many cases of the memory tests there are, counted in the source of their file."""
    text = (_ROOT / _MEMORY_TESTS).read_text(encoding="utf-8")
    marked = re.findall(r'@macos\n@pytest\.mark\.parametrize\("shape", (\[[^\]]*\])\)\ndef (test_\w+)', text)
    assert len(marked) == text.count("@macos\n") == 2, "the limits and their control"
    assert all("memory" in name for _, name in marked), "the job selects them by this word"
    return sum(len(ast.literal_eval(shapes)) for shapes, _ in marked)


def _memory_step() -> dict:
    [step] = [s for s in _job("test.yml", "memory")["steps"] if _MEMORY_TESTS in s.get("run", "")]
    return step


def test_the_memory_tests_run_on_macos_and_have_to_pass() -> None:
    """They are skipped on Linux, where the suite runs. A skip or a missing case fails the job."""
    job = _job("test.yml", "memory")

    assert job["runs-on"] == "macos-latest"
    assert job["strategy"]["matrix"] == {"python-version": ["3.10", "3.13"]}
    assert job["strategy"]["fail-fast"] is False
    assert "${{ matrix.python-version }}" in job["name"]
    assert not {"if", "continue-on-error"} & set(job) and _every_step_runs_and_counts(job)
    # The interpreter is uv's, of the matrix's version, and the only one that is used.
    assert not [s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/setup-python")]
    [make] = [s for s in job["steps"] if "uv venv" in s.get("run", "")]
    assert make["env"] == {"UV_PYTHON_PREFERENCE": "only-managed", "WANTED_PYTHON": "${{ matrix.python-version }}"}
    assert make["run"].splitlines() == [
        'uv venv --python "$WANTED_PYTHON" env',
        'uv pip install --python env/bin/python ".[tui,dev]"',
    ]
    checks = [s["env"] for s in job["steps"] if s.get("name", "").startswith("Check that it is uv's build")]
    assert checks == [{"WANTED_PYTHON": "${{ matrix.python-version }}"}]
    step = _memory_step()
    assert re.findall(r"^\S+", step["run"], re.MULTILINE)[:2] == ["env/bin/python"] * 2
    assert "-k memory" in step["run"]
    assert step["env"] == {"CASES": _memory_cases()}


def _environment(folder: Path, pytest_does: str = "exit 9") -> None:
    """An `env/bin/python` that is this test's interpreter, with a pytest that does as told."""
    python = folder / "env" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text(f'#!/bin/sh\nif [ "$2" = pytest ]; then {pytest_does}; else exec "{sys.executable}" "$@"; fi\n')
    python.chmod(0o755)


def test_every_workflow_takes_the_same_release_of_setup_uv() -> None:
    """setup-uv publishes no floating major tag; `@main` or a second release would go unnoticed."""
    used = {
        step["uses"].partition("@")[2]
        for name in _workflow_files()
        for job in _load_workflow(name)["jobs"].values()
        for step in job["steps"]
        if step.get("uses", "").startswith("astral-sh/setup-uv")
    }
    assert len(used) == 1 and re.fullmatch(r"v\d+\.\d+\.\d+", *used), used


@pytest.mark.parametrize("wrong", ["", "version", "build"])
@pytest.mark.skipif(sys.platform == "win32", reason="the step runs in bash")
def test_the_memory_job_stops_on_another_interpreter(tmp_path: Path, wrong: str) -> None:
    """The step itself, with a uv that names the folder of this test's Python as its own, or another one."""
    [step] = [
        s for s in _job("test.yml", "memory")["steps"] if s.get("name", "").startswith("Check that it is uv's build")
    ]
    _environment(tmp_path)
    managed = tmp_path if wrong == "build" else Path(sys.base_prefix).resolve().parent
    uv = tmp_path / "uv"
    uv.write_text(f"#!/bin/sh\necho '{managed}'\n")
    uv.chmod(0o755)
    own = f"{sys.version_info.major}.{sys.version_info.minor}"
    env = {**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}
    env["WANTED_PYTHON"] = "3.9" if wrong == "version" else own
    done = subprocess.run(["bash", "-e", "-c", step["run"]], env=env, cwd=tmp_path, capture_output=True, text=True)
    assert (done.returncode != 0) == bool(wrong), done.stdout + done.stderr
    assert sys.base_prefix in done.stdout, "the log names the build"


@pytest.mark.parametrize(
    ("more", "others", "status"),
    [(0, "0 0 0", 0), (0, "0 0 1", 1), (0, "0 1 0", 1), (-1, "0 0 0", 1), (1, "0 0 0", 1)],
    ids=["all passed", "one skipped", "one failed", "one missing", "one more"],
)
@pytest.mark.skipif(sys.platform == "win32", reason="the step runs in bash")
def test_the_memory_job_counts_its_cases(tmp_path: Path, more: int, others: str, status: int) -> None:
    """The step itself, with a pytest that only writes the given counts."""
    step = _memory_step()
    errors, failures, skipped = others.split()
    counts = f'tests="{step["env"]["CASES"] + more}" errors="{errors}" failures="{failures}" skipped="{skipped}"'
    _environment(tmp_path, f"echo '<testsuites><testsuite {counts}/></testsuites>' > memory.xml")
    env = {**os.environ, "CASES": str(step["env"]["CASES"])}
    done = subprocess.run(["bash", "-e", "-c", step["run"]], env=env, cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == status, done.stderr


# --- The ARCH-2 checklist tells the truth about item 7 --------------------

_ARCH2 = _ROOT / "docs" / "llm_wiki" / "architecture" / "arch_2_integration_audit.md"
_ADR_DIR = _ROOT / "docs" / "adr"


def _arch2_item_seven_lines(text: str) -> list[str]:
    """Every line of the checklist that speaks about audit item 7.

    Args:
        text: Full markdown source of the ARCH-2 checklist.

    Returns:
        The lines mentioning item 7. Scoped deliberately: the checklist covers
        ten items, and a phrase ban applied to the whole file would go red
        because some *other* item recorded a gap.
    """
    return [
        line
        for line in text.split("\n")
        if re.search(r"^7\. |#7\b|item #?7\b", line, re.IGNORECASE)
    ]


def test_arch2_supply_chain_item_points_at_a_control_that_exists() -> None:
    """The checklist may only claim a control that is on disk.

    This is the same invariant as the Code Style one, applied to the audit
    checklist: a claim is only allowed if the thing it names can be found.
    """
    text = _ARCH2.read_text(encoding="utf-8")

    # Only paths under the workflows directory are read as workflow claims, so
    # an unrelated YAML mentioned in prose is not mistaken for one.
    referenced = set(re.findall(r"\.github/workflows/([a-z0-9][\w.-]*\.yml)", text))
    assert "supply-chain.yml" in referenced, (
        "the ARCH-2 checklist does not name the supply-chain workflow, so its "
        "supply-chain item still describes a control nobody can point at"
    )
    for name in sorted(referenced):
        assert (_WORKFLOWS / name).is_file(), (
            f"the ARCH-2 checklist names workflow '{name}', which does not exist"
        )


def test_arch2_item_seven_no_longer_claims_a_framework_runtime_scan() -> None:
    """The control runs in CI. Claiming a startup scan would re-create the gap."""
    lines = _arch2_item_seven_lines(_ARCH2.read_text(encoding="utf-8"))
    assert lines, "no line in the ARCH-2 checklist mentions audit item 7"

    for line in lines:
        assert "At startup" not in line, (
            "the ARCH-2 checklist still claims a startup-time dependency scan "
            f"for item 7; no such scan exists in the cantus package: {line!r}"
        )
        assert "NOT IMPLEMENTED" not in line, (
            f"the ARCH-2 compliance table still records item 7 as unimplemented: {line!r}"
        )
        assert "open gap" not in line.lower(), (
            f"the ARCH-2 checklist still records item 7 as an open gap: {line!r}"
        )


def test_supply_chain_decision_is_recorded_and_cross_referenced() -> None:
    """A reader who wonders why the control is not in the framework can find out."""
    assert _ADR_DIR.is_dir(), "docs/adr/ missing"

    supply = [p for p in sorted(_ADR_DIR.glob("*.md")) if "supply" in p.name]
    assert supply, "no architecture decision record covers the supply-chain decision"

    adr = supply[0].read_text(encoding="utf-8")
    assert "supply-chain.yml" in adr, "the decision record does not name the control it decided on"

    arch2 = _ARCH2.read_text(encoding="utf-8")
    assert supply[0].name in arch2, (
        "the ARCH-2 checklist does not link to the decision record, so the two "
        "can drift apart unnoticed"
    )


# --- Gate D audit M6: every workflow pins the token it hands third-party code --


def _workflow_files() -> list[str]:
    return sorted(p.name for p in _WORKFLOWS.iterdir() if p.suffix in (".yml", ".yaml"))


def test_every_workflow_declares_a_permissions_block() -> None:
    """A workflow with no ``permissions:`` receives the repository default
    token scope. Every workflow here runs third-party code (``npm ci``,
    ``pip install``, actions), so each one states its scope explicitly."""
    missing = []
    for name in _workflow_files():
        wf = _load_workflow(name)
        at_top = "permissions" in wf
        on_every_job = all("permissions" in job for job in wf.get("jobs", {}).values())
        if not (at_top or on_every_job):
            missing.append(name)
    assert missing == [], f"workflows without a permissions block: {missing}"


def test_workflows_that_only_verify_get_read_only_contents() -> None:
    """Only the release workflow needs more than ``contents: read`` (it uploads
    to PyPI via OIDC). Everything else verifies and must not be able to write."""
    for name in _workflow_files():
        if name == "release.yml":
            continue
        perms = _load_workflow(name)["permissions"]
        assert perms == {"contents": "read"}, f"{name}: permissions = {perms!r}"


# --- The execution-context guardrail (ADR-0003) ------------------------------
#
# A pull request from a fork runs its own Python in the test job: pytest, and
# since ADR-0003 the documentation pages too. The controls that bound what such
# a run can do are the workflow's, not the harness's, and ADR-0003 names four:
# no privileged trigger, no secret reference, no persisted checkout credentials,
# a read-only token. Each is asserted from the YAML here, with a synthetic
# negative case so the assertion is known to fail on the shape it targets.

# Triggers that hand a pull request the base repository's token and secrets.
_PRIVILEGED_TRIGGERS = frozenset({"pull_request_target", "workflow_run"})
_READ_ONLY_CONTENTS = {"contents": "read"}
# `secrets.X` reads one secret; `secrets:` (a passthrough map, or `secrets:
# inherit`) forwards them to a reusable workflow. Neither may appear.
_SECRET_REFERENCE = re.compile(r"secrets[.:]")


def _trigger_names(workflow: dict) -> set[str]:
    """The event names a workflow runs on, whatever shape ``on:`` takes.

    Args:
        workflow: A parsed workflow document.

    Returns:
        The trigger names. PyYAML resolves a bare ``on:`` key to the boolean
        ``True``; the value may be a string, a list or a mapping.
    """
    triggers = workflow.get("on", workflow.get(True, {}))
    if isinstance(triggers, str):
        return {triggers}
    return {str(t) for t in triggers}


def _checkout_steps(workflow: dict) -> list[tuple[str, dict]]:
    """Every ``actions/checkout`` step, tagged with its job name."""
    return [
        (job_name, step)
        for job_name, job in workflow.get("jobs", {}).items()
        for step in job.get("steps", [])
        if str(step.get("uses", "")).startswith("actions/checkout")
    ]


def _kept_credentials(workflow: dict) -> list[str]:
    """One message for each checkout that leaves the token in ``.git/config``."""
    return [
        f"checkout: job '{job_name}' checks out without `persist-credentials: false`"
        for job_name, step in _checkout_steps(workflow)
        if (step.get("with") or {}).get("persist-credentials") is not False
    ]


def _execution_context_violations(workflow: dict, text: str) -> list[str]:
    """Every way a workflow breaks the ADR-0003 execution-context controls.

    Args:
        workflow: The parsed workflow document.
        text: The raw file contents, for the ``secrets.`` check, which is a
            textual rule: the string may appear nowhere, comments included.
            ``secrets:`` (a reusable-workflow passthrough) counts as well.

    Returns:
        One message per violation, each prefixed with the control it breaks,
        so a synthetic case can assert exactly which control tripped.
    """
    problems: list[str] = []

    privileged = _trigger_names(workflow) & _PRIVILEGED_TRIGGERS
    if privileged:
        problems.append(f"trigger: runs on {sorted(privileged)}")

    if _SECRET_REFERENCE.search(text):
        problems.append("secrets: the file references `secrets.`")

    problems += _kept_credentials(workflow)

    # Also asserted for every workflow further up; repeated here so this
    # function is the complete, self-contained statement of the ADR-0003 rule.
    perms = workflow.get("permissions")
    if perms != _READ_ONLY_CONTENTS:
        problems.append(f"permissions: {perms!r} is not `contents: read`")

    return problems


def test_test_workflow_satisfies_the_execution_context_controls() -> None:
    """ADR-0003 claims four controls on the workflow that runs untrusted code.

    Each is a fact about ``test.yml`` that a reviewer could otherwise only
    check by hand; the sibling synthetic tests show each one can fail.
    """
    path = _WORKFLOWS / "test.yml"
    text = path.read_text(encoding="utf-8")
    workflow = yaml.safe_load(text)

    assert _checkout_steps(workflow), "test.yml has no actions/checkout step"
    assert _execution_context_violations(workflow, text) == []


@pytest.mark.parametrize("name", _workflow_files())
def test_no_workflow_keeps_the_checkout_credentials(name: str) -> None:
    """Every workflow runs third-party code after its checkout, not only test.yml (T-0072)."""
    workflow = _load_workflow(name)

    assert _checkout_steps(workflow), f"{name} has no checkout; exempt it here by name if that is meant"
    assert _kept_credentials(workflow) == []


_CONFORMING_WORKFLOW = """\
on:
  pull_request:
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
        with:
          persist-credentials: false
      - run: pytest
"""


def _violations_of(text: str) -> list[str]:
    return _execution_context_violations(yaml.safe_load(text), text)


def test_the_execution_context_check_passes_a_conforming_workflow() -> None:
    assert _violations_of(_CONFORMING_WORKFLOW) == []


@pytest.mark.parametrize("trigger", sorted(_PRIVILEGED_TRIGGERS))
def test_the_execution_context_check_rejects_a_privileged_trigger(trigger: str) -> None:
    """``pull_request_target`` and ``workflow_run`` run fork code with the base
    repository's token and secrets; neither may appear in the trigger set."""
    synthetic = _CONFORMING_WORKFLOW.replace("pull_request:", f"{trigger}:")

    problems = _violations_of(synthetic)

    assert problems == [f"trigger: runs on ['{trigger}']"]


def test_the_execution_context_check_reads_list_and_string_triggers() -> None:
    """``on:`` may be written as a list or a bare string; both shapes count."""
    as_list = _CONFORMING_WORKFLOW.replace("  pull_request:\n", "").replace(
        "on:\n", "on: [pull_request, workflow_run]\n"
    )
    as_string = _CONFORMING_WORKFLOW.replace("  pull_request:\n", "").replace(
        "on:\n", "on: pull_request_target\n"
    )

    assert _violations_of(as_list) == ["trigger: runs on ['workflow_run']"]
    assert _violations_of(as_string) == ["trigger: runs on ['pull_request_target']"]


def test_the_execution_context_check_rejects_a_secret_reference() -> None:
    """A workflow that reads ``secrets.`` has something to leak; even a
    reference in a comment is a claim the file must not make."""
    in_a_step = _CONFORMING_WORKFLOW.replace(
        "      - run: pytest\n",
        "      - run: pytest\n        env:\n          TOKEN: ${{ secrets.API_KEY }}\n",
    )
    in_a_comment = _CONFORMING_WORKFLOW + "# TODO: pass secrets.API_KEY here\n"
    inherited = _CONFORMING_WORKFLOW + (
        "  reuse:\n    uses: ./.github/workflows/other.yml\n    secrets: inherit\n"
    )

    assert _violations_of(in_a_step) == ["secrets: the file references `secrets.`"]
    assert _violations_of(in_a_comment) == ["secrets: the file references `secrets.`"]
    assert _violations_of(inherited) == ["secrets: the file references `secrets.`"]


@pytest.mark.parametrize(
    "with_block",
    [
        "",
        "        with:\n          fetch-depth: 0\n",
        "        with:\n          persist-credentials: true\n",
    ],
    ids=["no-with", "with-but-no-key", "explicit-true"],
)
def test_the_execution_context_check_rejects_a_checkout_that_keeps_credentials(
    with_block: str,
) -> None:
    """``actions/checkout`` persists the token into ``.git/config`` unless told
    not to; absence of the key is the default and therefore a violation."""
    synthetic = _CONFORMING_WORKFLOW.replace(
        "        with:\n          persist-credentials: false\n", with_block
    )

    problems = _violations_of(synthetic)

    assert problems == [
        "checkout: job 'test' checks out without `persist-credentials: false`"
    ]


def test_the_execution_context_check_finds_every_checkout_not_just_the_first() -> None:
    """Two jobs, one compliant and one not: the non-compliant one is named."""
    synthetic = _CONFORMING_WORKFLOW + (
        "  lint:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v6\n"
        "      - run: ruff check .\n"
    )

    problems = _violations_of(synthetic)

    assert problems == [
        "checkout: job 'lint' checks out without `persist-credentials: false`"
    ]


@pytest.mark.parametrize(
    "permissions_block",
    [
        "",
        "permissions:\n  contents: write\n",
        "permissions:\n  contents: read\n  pull-requests: write\n",
        "permissions: write-all\n",
    ],
    ids=["absent", "contents-write", "extra-scope", "write-all"],
)
def test_the_execution_context_check_rejects_permissions_beyond_contents_read(
    permissions_block: str,
) -> None:
    """The token must be exactly ``contents: read``: absent means the
    repository default, and any extra scope is a capability fork code gets."""
    synthetic = _CONFORMING_WORKFLOW.replace(
        "permissions:\n  contents: read\n", permissions_block
    )

    problems = _violations_of(synthetic)

    assert len(problems) == 1
    assert problems[0].startswith("permissions: ")
    assert problems[0].endswith("is not `contents: read`")


# --- Every ADR declares a status; every accepted ADR and its control cite each
# other by number --------------------------------------------------------------
#
# The supply-chain test above checks one ADR by hand. This loop is the same
# invariant for all of them: an ADR that says it is in force must name a
# control that exists, and the control must cite the ADR back, so that naming
# a file that merely exists cannot pass. A `proposed` ADR is a decision not yet
# in force and is exempt. An accepted ADR enforced by a person rather than a
# file declares `enforcement: manual` and says who checks it under an
# `## Enforcement` heading (the 2026-11-10 amendment to ADR-0003).
# ADR-0003 defines the rule; this module is its control.

# The directories a control may live in. Anything else an ADR names (a package
# module, a prose page) is context, not a control.
_CONTROL_DIRS = (".github/workflows", "tests", "scripts")
_CONTROL_PATH = re.compile(
    r"(?<![\w/])((?:" + "|".join(re.escape(d) for d in _CONTROL_DIRS) + r")/[\w./-]*\w)"
)
_KNOWN_STATUSES = frozenset({"accepted", "proposed"})


def _adr_files() -> list[Path]:
    return sorted(_ADR_DIR.glob("*.md"))


def _adr_number(path: Path) -> str:
    """The four-digit prefix of an ADR filename, e.g. ``0002``."""
    match = re.match(r"(\d{4})-", path.name)
    assert match, f"{path.name} is not an NNNN-slug ADR filename"
    return match.group(1)


def _adr_status(text: str) -> str | None:
    """The ``status:`` declared in an ADR's YAML front matter.

    Args:
        text: Full markdown source of the ADR.

    Returns:
        The status word, or ``None`` when the file has no front matter or the
        front matter has no ``status:`` line. Only front matter counts, so the
        word "status" appearing in prose is never mistaken for a declaration.
    """
    return _adr_front_matter_value(text, "status")


def _adr_front_matter_value(text: str, field: str) -> str | None:
    """One ``field:`` value from an ADR's YAML front matter, or ``None``."""
    match = re.match(r"---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.DOTALL)
    if not match:
        return None
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip() == field:
            # Tolerate the YAML a hand would write: a trailing comment, quotes.
            value = value.split("#", 1)[0].strip().strip("'\"")
            return value or None
    return None


def _control_paths_named(text: str) -> set[str]:
    """Paths under the control directories that the ADR text names."""
    return set(_CONTROL_PATH.findall(text))


def _controls_citing(number: str, named: set[str], root: Path) -> set[str]:
    """The named paths that exist under ``root`` and cite ``ADR-<number>``."""
    literal = f"ADR-{number}"
    citing: set[str] = set()
    for rel in named:
        candidate = root / rel
        if candidate.is_file() and literal in candidate.read_text(encoding="utf-8"):
            citing.add(rel)
    return citing


def _adr_problem(path: Path, root: Path) -> str | None:
    """Why this ADR fails the loop, or ``None`` when it passes.

    Args:
        path: The ADR file.
        root: The repository root the named control paths are relative to.

    Returns:
        A message naming the ADR and the missing piece: no status, an unknown
        status word, or an accepted ADR with no control that cites it back.
    """
    text = path.read_text(encoding="utf-8")
    status = _adr_status(text)
    if status is None:
        return f"{path.name} declares no `status:` in its front matter"
    if status not in _KNOWN_STATUSES:
        return f"{path.name} has status {status!r}; expected one of {sorted(_KNOWN_STATUSES)}"
    if status != "accepted":
        return None
    enforcement = _adr_front_matter_value(text, "enforcement")
    if enforcement is not None:
        if enforcement != "manual":
            return (
                f"{path.name} has enforcement {enforcement!r}; "
                "the only recognised value is 'manual'"
            )
        if not re.search(r"^## Enforcement[ \t]*\r?$", text, re.MULTILINE):
            return (
                f"{path.name} declares `enforcement: manual` but has no "
                "`## Enforcement` section saying who checks it and when"
            )
        return None
    number = _adr_number(path)
    named = _control_paths_named(text)
    if not named:
        return (
            f"{path.name} is accepted but names no path under "
            f"{_CONTROL_DIRS} as its control"
        )
    if not _controls_citing(number, named, root):
        return (
            f"{path.name} is accepted and names {sorted(named)}, but none of "
            f"them both exists and contains the literal 'ADR-{number}'"
        )
    return None


@pytest.mark.parametrize("adr", _adr_files(), ids=lambda p: p.name)
def test_every_adr_declares_a_status_and_every_accepted_adr_has_a_citing_control(
    adr: Path,
) -> None:
    """An ADR in force points at its control, and the control points back."""
    assert _adr_problem(adr, _ROOT) is None


def test_the_adr_loop_covers_the_decision_records_it_was_written_for() -> None:
    """The loop is only a guardrail if it actually iterates the ADRs that exist."""
    numbers = {_adr_number(p) for p in _adr_files()}
    assert {"0001", "0002", "0003", "0004"} <= numbers


def _write_adr(directory: Path, number: str, body: str) -> Path:
    path = directory / f"{number}-synthetic.md"
    path.write_text(body, encoding="utf-8")
    return path


def test_the_adr_loop_rejects_an_adr_with_no_status_line(tmp_path: Path) -> None:
    no_front_matter = _write_adr(tmp_path, "0101", "# A decision\n\nProse.\n")
    front_matter_without_status = _write_adr(
        tmp_path, "0102", "---\nsupersedes: 0001\n---\n\n# A decision\n"
    )

    assert _adr_problem(no_front_matter, tmp_path) == (
        "0101-synthetic.md declares no `status:` in its front matter"
    )
    assert _adr_problem(front_matter_without_status, tmp_path) == (
        "0102-synthetic.md declares no `status:` in its front matter"
    )


def test_the_adr_loop_reads_front_matter_a_hand_would_write() -> None:
    """CRLF endings, no final newline, a trailing comment and quotes are all
    still a declaration, not a missing one."""
    assert _adr_status("---\r\nstatus: accepted\r\n---\r\n# T\n") == "accepted"
    assert _adr_status("---\nstatus: proposed\n---") == "proposed"
    assert _adr_status("---\nstatus: accepted  # since ticket 05\n---\n") == "accepted"
    assert _adr_status("---\nstatus: 'accepted'\n---\n") == "accepted"
    assert _adr_status("---\nstatus:\n---\n") is None


def test_the_adr_loop_ignores_the_word_status_in_prose(tmp_path: Path) -> None:
    """Only front matter declares a status; a sentence about status does not."""
    adr = _write_adr(tmp_path, "0103", "# A decision\n\nstatus: accepted, we said.\n")

    assert _adr_problem(adr, tmp_path) == (
        "0103-synthetic.md declares no `status:` in its front matter"
    )


def test_the_adr_loop_rejects_an_unknown_status_word(tmp_path: Path) -> None:
    """A typo such as ``acepted`` must not silently become an exemption."""
    adr = _write_adr(tmp_path, "0104", "---\nstatus: acepted\n---\n\n# A decision\n")

    problem = _adr_problem(adr, tmp_path)

    assert problem is not None
    assert problem.startswith("0104-synthetic.md has status 'acepted'")


def test_the_adr_loop_exempts_a_proposed_adr(tmp_path: Path) -> None:
    """A proposed decision is not in force, so it need not name a control yet."""
    adr = _write_adr(tmp_path, "0105", "---\nstatus: proposed\n---\n\n# Not yet built.\n")

    assert _adr_problem(adr, tmp_path) is None


def test_the_adr_loop_rejects_an_accepted_adr_naming_no_control(tmp_path: Path) -> None:
    adr = _write_adr(
        tmp_path,
        "0106",
        "---\nstatus: accepted\n---\n\n# Built.\n\nEnforced by `cantus/config.py`.\n",
    )

    problem = _adr_problem(adr, tmp_path)

    assert problem == (
        "0106-synthetic.md is accepted but names no path under "
        f"{_CONTROL_DIRS} as its control"
    )


def test_the_adr_loop_rejects_a_named_control_that_does_not_exist(tmp_path: Path) -> None:
    adr = _write_adr(
        tmp_path,
        "0107",
        "---\nstatus: accepted\n---\n\n# Built.\n\nEnforced by `tests/test_missing.py`.\n",
    )

    problem = _adr_problem(adr, tmp_path)

    assert problem == (
        "0107-synthetic.md is accepted and names ['tests/test_missing.py'], but "
        "none of them both exists and contains the literal 'ADR-0107'"
    )


def test_the_adr_loop_rejects_a_control_that_exists_but_does_not_cite_back(
    tmp_path: Path,
) -> None:
    """Naming a real file is not enough: the file must cite the ADR by number.

    This is the case the hand-written supply-chain test cannot tell apart from
    a pass, and the reason the loop demands the literal.
    """
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_thing.py").write_text(
        "# enforces the thing decided in ADR-0999\n", encoding="utf-8"
    )
    adr = _write_adr(
        tmp_path,
        "0108",
        "---\nstatus: accepted\n---\n\n# Built.\n\nControl: `tests/test_thing.py`.\n",
    )

    problem = _adr_problem(adr, tmp_path)

    assert problem == (
        "0108-synthetic.md is accepted and names ['tests/test_thing.py'], but "
        "none of them both exists and contains the literal 'ADR-0108'"
    )


def test_the_adr_loop_passes_when_one_named_control_cites_back(tmp_path: Path) -> None:
    """One citing control among several named paths is enough."""
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "check.sh").write_text("# ADR-0109\n", encoding="utf-8")
    adr = _write_adr(
        tmp_path,
        "0109",
        "---\nstatus: accepted\n---\n\n# Built.\n\n"
        "See `scripts/check.sh` and `.github/workflows/gone.yml`.\n",
    )

    assert _adr_problem(adr, tmp_path) is None


def test_the_control_path_pattern_reads_backticked_and_bare_paths() -> None:
    """Paths are read whether backticked, parenthesised or bare, and a path
    outside the control directories is not a control."""
    text = (
        "Enforced by `tests/serve/channels/test_exception_policy.py` and\n"
        "(.github/workflows/supply-chain.yml); scripts/check_no_dev_paths.sh too.\n"
        "Context lives in cantus/config.py and docs/adr/0001-x.md.\n"
    )

    assert _control_paths_named(text) == {
        "tests/serve/channels/test_exception_policy.py",
        ".github/workflows/supply-chain.yml",
        "scripts/check_no_dev_paths.sh",
    }


# --- Manual enforcement (amendment to ADR-0003, 2026-11-10) -------------------
#
# Some accepted decisions are enforced by a person at a pipeline stage, not by
# a file: who may merge into main, what must happen before a PyPI release. They
# declare `enforcement: manual` and must say, under an `## Enforcement` heading,
# who checks and when. The declaration is explicit so that "no control" is a
# visible claim rather than a silent gap.


def test_the_adr_loop_accepts_a_manual_adr_that_states_its_enforcement(tmp_path: Path) -> None:
    adr = _write_adr(
        tmp_path,
        "0108",
        "---\nstatus: accepted\nenforcement: manual\n---\n\n# Human gate.\n\n"
        "## Enforcement\n\nThe maintainer checks this before every merge.\n",
    )

    assert _adr_problem(adr, tmp_path) is None


def test_the_adr_loop_rejects_a_manual_adr_without_an_enforcement_section(tmp_path: Path) -> None:
    adr = _write_adr(
        tmp_path,
        "0109",
        "---\nstatus: accepted\nenforcement: manual\n---\n\n# Human gate.\n\nTrust us.\n",
    )

    assert _adr_problem(adr, tmp_path) == (
        "0109-synthetic.md declares `enforcement: manual` but has no "
        "`## Enforcement` section saying who checks it and when"
    )


def test_the_adr_loop_rejects_an_unknown_enforcement_word(tmp_path: Path) -> None:
    """Only `manual` opts out of the control check; a typo must not."""
    adr = _write_adr(
        tmp_path,
        "0110",
        "---\nstatus: accepted\nenforcement: manul\n---\n\n# Gate.\n\n## Enforcement\n\nx\n",
    )

    assert _adr_problem(adr, tmp_path) == (
        "0110-synthetic.md has enforcement 'manul'; the only recognised value is 'manual'"
    )
