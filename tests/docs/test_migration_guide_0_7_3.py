"""The 0.7.2 to 0.7.3 migration guide does what it says (T-0089, TR-72 of epic 0006; S5, F1: T-0090, T-0097).

The format part always runs. The part that runs the blocks is skipped once cantus is neither 0.7.2 nor 0.7.3. What 0.7.2
printed is checked by hand, against the release on PyPI: `.proj.specs/0006-token-recipient/reports/T-0089/guide_blocks.py`.
"""

from __future__ import annotations

import re
import shlex

import pytest

import cantus
from tests.docs.guide import SERIES, Entry, anchors, check_format, parse_guide
from tests.docs.pages import ROOT
from tests.docs.runner import run_page_script
from tests.docs.test_migration_guide_0_7_2 import problems, script

GUIDE = ROOT / "docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md"

# The entries with code before and after: on 0.7.3 the old code ends with an exception, the new one with status 0.
ENDS = ["C2", "C3", "N1", "N3"]
EXEMPT = ["C1", "C4", "C6", "N2", "A1", "S3"]
PROSE = ["C5", "C7", "C8", "N4", "A2", "S1", "S2", "S4", "S5", "M1", "F1", "I1", "I2"]
CLASS_SERVER = "cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http"


def entries() -> dict[str | None, Entry]:
    return {entry.id: entry for entry in parse_guide(GUIDE.read_text(encoding="utf-8")).entries}


def test_the_guide_follows_the_format() -> None:
    assert check_format(parse_guide(GUIDE.read_text(encoding="utf-8"))) == []


def test_every_entry_is_of_the_kind_it_was_planned_as() -> None:
    """An exempt or prose entry is one that no test runs, so a change here is made on purpose only."""
    found = entries()

    assert [i for i, e in found.items() if [f.info for f in e.series_fences] == list(SERIES)] == ENDS
    assert [i for i, e in found.items() if e.exempt] == EXEMPT
    assert [i for i, e in found.items() if e.prose] == PROSE


def test_links_to_other_pages_go_to_headings_that_exist() -> None:
    links = re.findall(r"\]\((\.\./[^)#]+)(?:#([^)]+))?\)", GUIDE.read_text(encoding="utf-8"))

    assert links
    for target, anchor in links:
        page = (GUIDE.parent / target).resolve()
        assert page.is_file(), target
        assert not anchor or anchor in anchors(page.read_text(encoding="utf-8")), f"{target}#{anchor}"


def test_every_command_for_a_dashboard_is_one_that_works(monkeypatch: pytest.MonkeyPatch) -> None:
    """Row 7. The one for a class server is that of the TUI page, at the top and in C1."""
    from cantus import cli

    text = GUIDE.read_text(encoding="utf-8")
    commands = re.findall(r"^(?:> )?(cantus tui .*)$", text, re.MULTILINE)
    assert commands.count(CLASS_SERVER) == 2 and len(commands) == 4
    assert CLASS_SERVER in (ROOT / "docs/site/tui.md").read_text(encoding="utf-8")
    seen = []
    monkeypatch.setattr(cli, "_cmd_tui", lambda args: seen.append(args) or 0)
    assert [cli.main(shlex.split(command)[1:]) for command in commands] == [0, 0, 0, 0]
    assert [args.allow_token_over_http for args in seen] == ["--allow" in command for command in commands]
    assert {args.auth_mode for args in seen} == {"bearer"}


@pytest.mark.skipif(
    cantus.__version__ not in ("0.7.2", "0.7.3"),
    reason="the guide describes the upgrade to 0.7.3; a later release may print something else",
)
@pytest.mark.parametrize("entry", ENDS)
def test_the_blocks_of_an_entry_end_and_print_as_the_guide_says(entry: str) -> None:
    pytest.importorskip("textual")
    before, _, refused, after, output = entries()[entry].series_fences

    assert problems(run_page_script(script(before)), refused, 1, "stderr") == []
    assert problems(run_page_script(script(after)), output, 0, "stdout") == []
