"""A quickstart can be typed from an empty folder (T-0074).

``uv pip install`` stops with "No virtual environment found" until ``uv venv`` has
run, and ``python`` is the environment's own only once it is active. So a page that
installs with ``uv pip install`` first makes the environment and activates it, on
macOS/Linux and on Windows, and installs cantus before the first Python block that
imports it. The module that ``cantus serve --registry-import`` names is on the page too,
before the command. The tests read the text of the page; they run nothing.

The page and both READMEs name the Python to use, in words and in the command (T-0072):
without a version ``uv venv`` takes one that the computer has, or the newest.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.docs.pages import ROOT, SITE, parse_page

MAKE = "uv venv --python 3.13"
ENVIRONMENT = (
    MAKE,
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


INSTALL_PAGES = [*WITH_UV, ROOT / "README.md", ROOT / "README.zhTW.md"]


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


@pytest.mark.parametrize("page", INSTALL_PAGES, ids=_name)
def test_the_environment_is_made_with_the_python_that_is_recommended(page):
    made = [(n, line) for n, line in _shell_lines(page) if line.startswith("uv venv")]
    assert [line for _, line in made] == [MAKE]
    assert made[0][0] < _first_install(page)


@pytest.mark.parametrize("page", INSTALL_PAGES, ids=_name)
def test_the_page_says_which_python_and_why_not_3_10(page):
    """In one line: 3.13 is recommended, 3.10 or newer works, and what speaks against 3.10."""
    zh = "zh-tw" in page.parts or page.name == "README.zhTW.md"
    recommends, works, reason, before = (
        ("建議 Python 3.13", "3.10 以上都可以用", "安全修正不再支援 3.10", "建議 3.11")
        if zh
        else (
            "Python 3.13 is recommended",
            "3.10 or newer works",
            "no longer publish security fixes for 3.10",
            "3.11 or newer",
        )
    )
    text = page.read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if recommends in line]
    assert len(lines) == 1, f"{len(lines)} lines say {recommends!r}"
    assert works in lines[0], f"the line does not say {works!r}"
    assert reason in lines[0], f"the line does not say {reason!r}"
    assert before not in text, "the old advice is still there"


def test_llms_txt_gives_the_same_advice():
    """It is what an AI assistant reads about the installation (T-0034)."""
    [line] = [n for n in (ROOT / "llms.txt").read_text(encoding="utf-8").splitlines() if "Install with" in n]
    assert f"`{MAKE}`" in line
    assert "Python 3.13 is recommended, 3.10 or newer works" in line
    runtime = "`cantus-agent[runtime]` (local Gemma 4 loader; use Python 3.13 or older: on 3.15 it does not install, on 3.14 only with `uv`, not with plain `pip` (tried on macOS))"
    assert runtime in line
