"""The 0.7.1 to 0.7.2 migration guide does what it says (T-0057, TR-61 of epic 0005).

The format part always runs. The part that runs the blocks is skipped once cantus is neither 0.7.1
nor 0.7.2, as for the guide before it. What 0.7.1 printed is checked by hand, against the release on PyPI:
`.proj.specs/0005-tui-availability/reports/T-0057/guide_blocks.py`, which uses `ENDS` from here.
"""

from __future__ import annotations

import re

import pytest

import cantus
from tests.docs.guide import SERIES, Entry, anchors, check_format, parse_guide
from tests.docs.guide import _printed_lines as lines
from tests.docs.pages import ROOT, Fence, ParsedPage, PythonBlock
from tests.docs.runner import RunResult, build_page_script, run_page_script

GUIDE = ROOT / "docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md"

# How the before block of each series ends on 0.7.2: its exit status, and where its last line stands. The
# after blocks all end with status 0 and print to stdout.
ENDS = {
    "C1": (1, "stderr"),
    "C2": (1, "stderr"),
    "N1": (1, "stderr"),
    "N3": (1, "stderr"),
    "N5": (0, "stdout"),
    "A1": (0, "stdout"),
    "A2": (1, "stderr"),
    "A4": (0, "stdout"),
    "P1": (0, "stdout"),
    "P2": (0, "stdout"),
}
EXEMPT = ["C3", "N2", "A1", "A3"]
# What a block that ends with status 0 still prints to stderr, by its last line; the guide says so. The others
# print nothing there.
ALSO_ON_STDERR = {
    ("C1", "after"): "cantus tui: error: --url is not an address that can be used; check the host and the port",
    ("A2", "after"): "LookupError: no canned answer",
}
PROSE = ["C4", "C5", "N4", "N6", "P3", "P4", "I1"]


def entries() -> dict[str | None, Entry]:
    return {entry.id: entry for entry in parse_guide(GUIDE.read_text(encoding="utf-8")).entries}


def script(block: Fence) -> str:
    """One block, alone, under the page runner's preamble."""
    page = ParsedPage(fences=[block], python_blocks=[PythonBlock(0, block, None, [])], malformed=[])
    return build_page_script(page).source


def problems(run: RunResult, said: Fence, status: int, stream: str, also: str | None = None) -> list[str]:
    """What differs between a run and the guide: the exit status, all of stdout, and the last line of stderr.

    ``also``: what stands there beside the output that the guide shows.
    """
    expected = lines("\n".join(said.lines))
    found = [] if run.returncode == status else [f"exit status {run.returncode}, not {status}"]
    if stream == "stderr":
        if lines(run.stderr)[-1:] != expected:
            found.append(f"stderr ends with {lines(run.stderr)[-1:]}, the guide says {expected}")
        expected = []
    elif lines(run.stderr)[-1:] != ([also] if also else []):
        found.append(f"stderr ends with {lines(run.stderr)[-1:]}, not {also}")
    if lines(run.stdout) != expected:
        found.append(f"stdout is {lines(run.stdout)}, the guide says {expected}")
    return found


def test_the_guide_follows_the_format() -> None:
    assert check_format(parse_guide(GUIDE.read_text(encoding="utf-8"))) == []


def test_every_entry_is_of_the_kind_it_was_planned_as() -> None:
    """An exempt or prose entry is one that no test runs, so a change here is made on purpose only."""
    found = entries()

    assert [i for i, e in found.items() if [f.info for f in e.series_fences] == list(SERIES)] == list(ENDS)
    assert [i for i, e in found.items() if e.exempt] == EXEMPT
    assert [i for i, e in found.items() if e.prose] == PROSE


def test_links_to_other_pages_go_to_headings_that_exist() -> None:
    links = re.findall(r"\]\((\.\./[^)#]+)(?:#([^)]+))?\)", GUIDE.read_text(encoding="utf-8"))

    assert links
    for target, anchor in links:
        page = (GUIDE.parent / target).resolve()
        assert page.is_file(), target
        assert not anchor or anchor in anchors(page.read_text(encoding="utf-8")), f"{target}#{anchor}"


@pytest.mark.skipif(
    cantus.__version__ not in ("0.7.1", "0.7.2"),
    reason="the guide describes the upgrade to 0.7.2; a later release may print something else",
)
@pytest.mark.parametrize("entry", ENDS)
def test_the_blocks_of_an_entry_end_and_print_as_the_guide_says(entry: str) -> None:
    pytest.importorskip("textual")
    before, _, refused, after, output = entries()[entry].series_fences

    assert problems(run_page_script(script(before)), refused, *ENDS[entry]) == []
    also = ALSO_ON_STDERR.get((entry, "after"))
    assert problems(run_page_script(script(after)), output, 0, "stdout", also) == []
    if also:
        [text] = [e for e in GUIDE.read_text(encoding="utf-8").split("\n### ") if f" ({entry})\n" in e]
        assert "stderr" in text and also in text
