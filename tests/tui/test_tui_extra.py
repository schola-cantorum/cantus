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


def _extra() -> list[str]:
    """The requirements of the ``tui`` extra."""
    project = tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    return project["optional-dependencies"]["tui"]


def test_every_third_party_import_of_the_tui_is_declared_by_its_extra() -> None:
    declared = {re.split(r"[^A-Za-z0-9_-]", requirement)[0] for requirement in _extra()}

    assert _imported() >= {"httpx", "rich", "textual"}, "the search itself has to work"
    assert _imported() <= declared


def test_the_extra_asks_for_the_versions_the_client_was_measured_with() -> None:
    """Older ones answer nothing behind a SOCKS proxy, raise a bare SSLError or leave sockets open.

    ``cantus/tui/`` does not import httpcore, so the test above does not see it.
    """
    assert {"anyio>=4.16,<5", "httpcore>=1.0.9,<2"} <= set(_extra())
