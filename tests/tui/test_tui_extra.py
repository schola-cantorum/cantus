"""The ``tui`` extra declares what ``cantus/tui/`` imports (T-0052, TR-84)."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest

if sys.version_info < (3, 11):
    pytest.skip("tomllib requires Python 3.11+", allow_module_level=True)

import tomllib

_ROOT = Path(__file__).resolve().parents[2]


def _imported() -> set[str]:
    """Top-level names of the third-party modules imported anywhere under ``cantus/tui/``."""
    names: set[str] = set()
    for source in (_ROOT / "cantus" / "tui").rglob("*.py"):
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names |= {alias.name.partition(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names.add(node.module.partition(".")[0])
    return names - set(sys.stdlib_module_names) - {"cantus"}


def test_every_third_party_import_of_the_tui_is_declared_by_its_extra() -> None:
    project = tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    declared = {
        re.split(r"[^A-Za-z0-9_-]", requirement)[0]
        for requirement in project["optional-dependencies"]["tui"]
    }

    assert _imported() >= {"httpx", "rich", "textual"}, "the search itself has to work"
    assert _imported() <= declared
