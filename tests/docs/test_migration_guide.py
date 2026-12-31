"""The 0.7.0 to 0.7.1 migration guide does what it says (T-0042, TR-69, D46).

The format part always runs. The part that runs the guide's blocks is skipped once cantus is
neither 0.7.0 nor 0.7.1: a guide describes one upgrade, and later releases may print other things.
"""

from __future__ import annotations

import textwrap

import pytest

import cantus
from tests.docs.guide import check_blocks, check_format, parse_guide
from tests.docs.pages import ROOT

GUIDE = ROOT / "docs/migrations/MIGRATION_v0.7.0_to_v0.7.1.md"

# A correct guide with two entries: one with code (plain Python, so it runs on any version) and
# an exempt shell block, one without code.
_OK = textwrap.dedent(
    """
    # Migrating

    ## Requests

    ### The answer changed (R1)

    ```python before
    print("asked")

    print("403 no")
    ```

    ```text output
    asked
    200 hi
    ```

    ```text refused
    asked
    403 no
    ```

    ```python after
    import sys

    print("a warning", file=sys.stderr)
    print("201 hi")
    ```

    ```text output
    201 hi
    ```

    <!-- guide:exempt: starts a server that keeps running -->
    ```bash
    cantus serve
    ```

    ### A socket (R2)

    <!-- guide:prose: needs a server on a Unix socket -->

    Turn authentication on.

    ## Index

    - [R1](#the-answer-changed-r1): the answer
    - [R2](#a-socket-r2): the socket
    """
)


def _problems(text: str) -> str:
    guide = parse_guide(text)
    return "\n".join([*check_format(guide), *check_blocks(guide)])


def test_a_correct_guide_has_no_problem_and_is_counted() -> None:
    guide = parse_guide(_OK)

    assert _problems(_OK) == ""
    assert (guide.series, guide.exempt, guide.prose) == (1, 1, 1)


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("```text refused\nasked\n403 no\n```\n", "", "R1: its fences are"),
        ("```text refused\nasked\n403", "```text refused\nasked\n400", "'python before' printed"),
        ("```text output\nasked\n200 hi", "```text output\nasked\n403 no", "nothing changed"),
        ("```text output\n201", "```text output\n200", "'python after' printed"),
        ('print("201 hi")', 'print("201 hi"); raise SystemExit(3)', "'python after' exits 3"),
        (
            "<!-- guide:exempt: starts a server that keeps running -->\n",
            "",
            "bash fence without an exemption",
        ),
        ("<!-- guide:exempt: starts a server that keeps running -->", "<!-- guide:exempt: -->",
         "bash fence without an exemption"),
        ("```bash", "```python", None),
        ("Turn authentication on.", "```powershell\ncantus serve\n```", "powershell fence without"),
        ("## Requests", "<!-- guide:exempt: before the first entry -->\n```bash\nls\n```", "bash fence without"),
        ("Turn authentication on.", "See [there](#nowhere).", "no heading for the link #nowhere"),
        ("(#a-socket-r2)", "(#the-answer-changed-r1)", "the index lists"),
        (
            "<!-- guide:prose: needs a server on a Unix socket -->",
            "",
            "R2: no code and no prose marker",
        ),
        ("```text output\nasked\n200 hi\n```", "```text output\n```", "'text output' is empty"),
        ("- [R2](#a-socket-r2): the socket\n", "", "the index lists"),
        ("### A socket (R2)", "### A socket", "heading without an ID"),
    ],
)
def test_a_guide_that_breaks_a_rule_is_reported(old: str, new: str, problem: str | None) -> None:
    assert _OK.count(old) == 1

    found = _problems(_OK.replace(old, new))

    if problem is None:  # an exempt Python fence is as good as an exempt shell fence
        assert found == ""
    else:
        assert problem in found


def test_a_before_block_that_fails_prints_the_last_line_of_its_error() -> None:
    text = _OK.replace('print("403 no")', 'raise ValueError("no")').replace(
        "```text refused\nasked\n403 no", "```text refused\nasked\nValueError: no"
    )

    assert _problems(text) == ""


# --- the real guide ---------------------------------------------------------------------


def test_the_guide_follows_the_format() -> None:
    guide = parse_guide(GUIDE.read_text(encoding="utf-8"))

    assert check_format(guide) == []
    # Raise these on purpose only: an exempt or prose entry is one no test runs.
    assert (guide.series, guide.exempt, guide.prose) == (12, 2, 8)


@pytest.mark.skipif(
    cantus.__version__ not in ("0.7.0", "0.7.1"),
    reason="the guide describes the upgrade to 0.7.1; a later release may print something else",
)
def test_the_guides_blocks_print_what_it_says_on_this_build() -> None:
    problems = check_blocks(parse_guide(GUIDE.read_text(encoding="utf-8")))

    assert not problems, "\n".join(problems)
