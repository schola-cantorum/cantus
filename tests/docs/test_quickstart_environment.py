"""A quickstart can be typed from an empty folder (T-0074).

``uv pip install`` stops with "No virtual environment found" until ``uv venv`` has
run, and ``python`` is the environment's own only once it is active. So a page that
installs with ``uv pip install`` first makes the environment and activates it, on
macOS/Linux and on Windows, and installs cantus before the first Python block that
imports it. The module that ``cantus serve --registry-import`` names is on the page too,
before the command. The tests read the text of the shell and Python blocks; they run nothing.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.docs.pages import ROOT, SITE, parse_page

ENVIRONMENT = (
    "uv venv",
    "source .venv/bin/activate",
    r".venv\Scripts\activate",
    r".venv\Scripts\activate.bat",
)
INSTALL = "uv pip install "


def _shell_lines(page: Path) -> list[tuple[int, str]]:
    """Every line of the page's shell blocks, with its 1-based line number."""
    return [
        (fence.open_line + offset, line.strip())
        for fence in parse_page(page.read_text(encoding="utf-8")).fences
        if fence.is_shell
        for offset, line in enumerate(fence.lines, start=1)
    ]


def _first_install(page: Path, package: str = "") -> int | None:
    return next(
        (n for n, line in _shell_lines(page) if line.startswith(INSTALL) and package in line), None
    )


QUICKSTARTS = sorted([
    *SITE.glob("quickstart*.md"),
    *(SITE / "zh-tw").glob("quickstart*.md"),
    *(ROOT / "docs").glob("quickstart*.md"),
])
WITH_UV = [page for page in QUICKSTARTS if _first_install(page) is not None]


def _name(page: Path) -> str:
    return page.relative_to(ROOT).as_posix()


def test_the_pages_that_install_with_uv_are_found():
    expected = {"docs/quickstart-desktop.md"} | {
        f"docs/site/{tree}quickstart-{page}.md"
        for tree in ("", "zh-tw/")
        for page in ("agent", "desktop", "providers")
    }
    assert expected <= {_name(page) for page in WITH_UV}


@pytest.mark.parametrize("page", WITH_UV, ids=_name)
def test_the_environment_exists_and_is_active_before_the_first_install(page):
    install = _first_install(page)
    before = [line for n, line in _shell_lines(page) if n < install]
    assert [line for line in before if line in ENVIRONMENT] == list(ENVIRONMENT)


@pytest.mark.parametrize("page", WITH_UV, ids=_name)
def test_cantus_is_installed_before_the_first_python_block_that_imports_it(page):
    imports = [
        block.fence.open_line
        for block in parse_page(page.read_text(encoding="utf-8")).python_blocks
        if any(line.startswith(("from cantus", "import cantus")) for line in block.lines)
    ]
    install = _first_install(page, "cantus-agent")
    assert install is not None
    assert not imports or install < imports[0]


@pytest.mark.parametrize("page", [p for p in WITH_UV if p.name == "quickstart-desktop.md"], ids=_name)
def test_the_module_the_server_imports_is_shown_before_the_command(page):
    serve = [
        (n, found[1], found[2])
        for n, line in _shell_lines(page)
        if (found := re.search(r"--registry-import ([\w.]+):(\w+)", line))
    ]
    assert serve, "the page starts no server"
    blocks = parse_page(page.read_text(encoding="utf-8")).python_blocks
    for number, module, name in serve:
        files = [
            block.lines
            for block in blocks
            if block.fence.open_line < number
            and block.lines[:1] == [f"# {module.replace('.', '/')}.py"]
        ]
        assert len(files) == 1, f"line {number}: {module} is shown {len(files)} times before the command, not once"
        assert any(line.startswith(f"{name} = ") for line in files[0])
