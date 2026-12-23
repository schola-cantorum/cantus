"""Format and execution of a migration guide's entries (T-0042, D46).

An entry is a ``###`` heading ending in an ID in parentheses. An entry with code holds one or
more *series*, five fences in this order::

    python before, text output, text refused, python after, text output

The before block is code for the old release and the first output is what the old release prints
for it, which this build cannot check. ``text refused`` is what this build prints for the same
block, and the last output what it prints for the after block. The first two outputs must differ:
otherwise there was nothing to migrate. Every other fence, except plain ``text`` and ``json``,
belongs to an entry and carries ``<!-- guide:exempt: <reason> -->`` on the line above it, and an entry without any code
``<!-- guide:prose: <reason> -->``.

This module is a helper imported by the docs test modules; it holds no tests.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from tests.docs.pages import Fence, ParsedPage, PythonBlock, parse_page
from tests.docs.runner import build_page_script, run_page_script

SERIES = ("python before", "text output", "text refused", "python after", "text output")
_HEADING = re.compile(r"^### (?P<title>.*?)(?: \((?P<id>[A-Z]+\d+)\))?$")
_INDEX_ITEM = re.compile(r"^- \[(?P<id>[A-Z]+\d+)\]\(#(?P<anchor>[^)]+)\)")
_PLAIN_INFOS = {"text", "json"}
# A reason has at least 8 characters that are not spaces, as `vv:skip` asks.
_EXEMPT = re.compile(r"^<!-- guide:exempt: (?=(?:\s*\S){8}).+ -->$")
_PROSE = re.compile(r"^<!-- guide:prose: (?=(?:\s*\S){8}).+ -->$")


@dataclass
class Entry:
    """One entry: its ID (``None`` when the heading has none), heading, and what it holds."""

    id: str | None
    title: str
    series_fences: list[Fence] = field(default_factory=list)
    exempt: int = 0
    prose: int = 0


@dataclass
class Guide:
    """A parsed guide: entries in order, the index, fences without a valid exemption, dead anchors."""

    entries: list[Entry]
    index: list[tuple[str, str]]
    bare_fences: list[Fence]
    dead_anchors: list[str]

    @property
    def series(self) -> int:
        """Number of complete series, for a guide whose format is correct."""
        return sum(len(entry.series_fences) for entry in self.entries) // len(SERIES)

    @property
    def exempt(self) -> int:
        """Number of exempt fences inside entries."""
        return sum(entry.exempt for entry in self.entries)

    @property
    def prose(self) -> int:
        """Number of entries marked as having no code."""
        return sum(entry.prose for entry in self.entries)


def parse_guide(text: str) -> Guide:
    """Split a guide into entries. Before the first one only plain ``text`` and ``json`` may stand."""
    lines = text.split("\n")
    fences = {fence.open_line: fence for fence in parse_page(text).fences}
    entries: list[Entry] = []
    index: list[tuple[str, str]] = []
    bare: list[Fence] = []
    number = 0
    while number < len(lines):
        number += 1
        line = lines[number - 1]
        fence = fences.get(number)
        if fence is not None:
            exempt = number > 1 and _EXEMPT.match(lines[number - 2]) is not None
            if fence.info in SERIES and entries:
                entries[-1].series_fences.append(fence)
            elif exempt and entries:
                entries[-1].exempt += 1
            elif fence.info not in _PLAIN_INFOS:
                bare.append(fence)
            number = fence.close_line
        elif heading := _HEADING.match(line):
            entries.append(Entry(id=heading["id"], title=heading["title"]))
        elif _PROSE.match(line) and entries:
            entries[-1].prose += 1
        elif item := _INDEX_ITEM.match(line):
            index.append((item["id"], item["anchor"]))
    linked = re.findall(r"\]\(#([^)]+)\)", without_fences(text))
    known = anchors(text)
    dead = [anchor for anchor in linked if anchor not in known]
    return Guide(entries=entries, index=index, bare_fences=bare, dead_anchors=dead)


def without_fences(text: str) -> str:
    """The text with every fence, markers included, left out."""
    inside = {
        number
        for fence in parse_page(text).fences
        for number in range(fence.open_line, fence.close_line + 1)
    }
    lines = enumerate(text.split("\n"), start=1)
    return "\n".join(line for number, line in lines if number not in inside)


def anchors(text: str) -> set[str]:
    """The anchors GitHub gives a Markdown text's headings."""
    found: set[str] = set()
    for heading in re.findall(r"^#{1,6} (.+)$", without_fences(text), flags=re.MULTILINE):
        slug = _slug(heading)
        repeated = sum(1 for a in found if re.fullmatch(re.escape(slug) + r"(-\d+)?", a))
        found.add(f"{slug}-{repeated}" if repeated else slug)
    return found


def _slug(heading: str) -> str:
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def _series(entry: Entry) -> Iterator[list[Fence]]:
    """The entry's fences, five at a time."""
    for start in range(0, len(entry.series_fences), len(SERIES)):
        yield entry.series_fences[start : start + len(SERIES)]


def check_format(guide: Guide) -> list[str]:
    """Every rule of the format the guide breaks; nothing is run."""
    problems = [
        f"line {fence.open_line}: {fence.info} fence without an exemption in an entry"
        for fence in guide.bare_fences
    ]
    for entry in guide.entries:
        if entry.id is None:
            problems.append(f"{entry.title!r}: heading without an ID")
        for fences in _series(entry):
            roles = tuple(fence.info for fence in fences)
            if roles != SERIES:
                problems.append(f"{entry.id}: its fences are {roles}, not {SERIES}")
                continue
            problems += [
                f"{entry.id}: line {fence.open_line}: {fence.info!r} is empty"
                for fence in fences
                if not _printed_lines("\n".join(fence.lines))
            ]
            if _printed_lines("\n".join(fences[1].lines)) == _printed_lines(
                "\n".join(fences[2].lines)
            ):
                problems.append(f"{entry.id}: line {fences[2].open_line}: nothing changed")
        has_code = bool(entry.series_fences or entry.exempt)
        if not has_code and not entry.prose:
            problems.append(f"{entry.id}: no code and no prose marker")
        if has_code and entry.prose:
            problems.append(f"{entry.id}: has code and a prose marker")
    problems += [f"no heading for the link #{anchor}" for anchor in guide.dead_anchors]
    ids = [(e.id, _slug(f"{e.title} ({e.id})")) for e in guide.entries if e.id is not None]
    if guide.index != ids:
        problems.append(f"the index lists {guide.index}, the headings are {ids}")
    return problems


def check_blocks(guide: Guide) -> list[str]:
    """Run every before and after block and compare what it prints with the guide.

    Each block runs alone, in its own subprocess, under the page runner's preamble. A before
    block must print its ``text refused`` fence, an after block exit 0 and print its output.
    """
    pairs: list[tuple[str | None, Fence, Fence]] = []
    for entry in guide.entries:
        for fences in _series(entry):
            if tuple(fence.info for fence in fences) == SERIES:
                before, _, refused, after, output = fences
                pairs += [(entry.id, before, refused), (entry.id, after, output)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        found = list(pool.map(lambda pair: _check_block(*pair), pairs))
    return [problem for problem in found if problem is not None]


def _check_block(entry: str | None, block: Fence, said: Fence) -> str | None:
    # `python before` is no Python block to parse_page, so one is made for build_page_script.
    page = ParsedPage(
        fences=[block], python_blocks=[PythonBlock(0, block, None, [])], malformed=[]
    )
    run = run_page_script(build_page_script(page).source)
    where = f"{entry}: line {block.open_line}: {block.info!r}"
    if block.info == "python after" and run.returncode != 0:
        return f"{where} exits {run.returncode}: {run.stderr.strip()}"
    printed = _printed_lines(run.stdout)
    if run.returncode != 0:
        printed.append(run.stderr.strip().split("\n")[-1])
    expected = _printed_lines("\n".join(said.lines))
    if printed != expected:
        return f"{where} printed {printed}, the guide says {expected}"
    return None


def _printed_lines(text: str) -> list[str]:
    return [line.rstrip() for line in text.splitlines() if line.strip()]
