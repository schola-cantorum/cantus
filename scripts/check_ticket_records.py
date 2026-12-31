#!/usr/bin/env python3
"""Stop stage 6 when a record of a ticket is missing or not from the commit under review.

    python scripts/check_ticket_records.py T-NNNN [--base origin/main]

Python 3.10+, read-only and offline; run it on the ticket's branch. What it wants, and where, is in
docs/agents/workflow.md, stage 5. It does not judge what a record says. Status 0: every record that
the ticket needs is there. Status 1: the lines say what is missing, or why it cannot tell.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SHA = "[0-9a-f]{7,40}"
SHIPPED = (":(top)", ":(top,exclude).proj.*")


class CannotTell(Exception):
    pass


def git(*arguments: str) -> str:
    ended = subprocess.run(["git", *arguments], capture_output=True, encoding="utf-8", errors="replace")
    if ended.returncode:
        raise CannotTell((ended.stderr.strip().splitlines() or ["git failed"])[-1])
    return ended.stdout


def current(sha: str) -> bool:
    """`sha` is on this branch, and nothing outside `.proj.*` has changed since."""
    try:
        git("merge-base", "--is-ancestor", sha, "HEAD")
        return not git("diff", "--name-only", sha, "HEAD", "--", *SHIPPED).strip()
    except CannotTell:
        return False


def cells(line: str) -> list[str]:
    return [cell.strip(" *`") for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def kinds(plan: str) -> set[str]:
    """The R, G and P in the column `Kind` of the plan's tables."""
    found: set[str] = set()
    column = None
    for line in plan.splitlines():
        row = cells(line) if line.lstrip().startswith("|") else []
        if "Kind" in row:
            column = row.index("Kind")
        elif not row:
            column = None
        elif column is not None and column < len(row):
            found.update(re.findall(r"\b[RGP]\b", row[column]))
    return found


def has_row(coverage: str) -> bool:
    """A row with two filled cells stands below the line that ends a table's head."""
    below = False
    for line in coverage.splitlines():
        if not line.lstrip().startswith("|"):
            below = False
        elif re.fullmatch(r"[\s|:-]+", line):
            below = True
        elif below and sum(bool(re.search(r"\w", cell)) for cell in cells(line)) > 1:
            return True
    return False


def has_result(mutations: str) -> bool:
    return bool(re.search(r"^(caught|survived)\b", mutations, re.MULTILINE | re.IGNORECASE))


def has_item(entry: str) -> bool:
    """Words stand after the colon that follows the commit, or in a list item indented below."""
    label, *below = entry.splitlines() or [""]
    items = re.findall(rf"\bcommit `?{SHA}`?[^:]*:(.*)", label)
    items += [line for line in below if re.match(rf"\s+(-|\d+\.) (?!holds at `?{SHA})", line)]
    return any(re.search(r"[^\W\d_]", item) for item in items)


def problem(name: str, record: str, filled: bool) -> str | None:
    """What is wrong with a record, whose first line names the commit it was made on."""
    if not record.strip():
        return f"{name}: missing"
    if not filled:
        return f"{name}: no content in the form that workflow.md, stage 5, names"
    named = re.search(r"\bcommit (\S+)", record.splitlines()[0])
    made = re.findall(rf"^{SHA}$", named[1].strip("`,:;")) if named else []
    held = re.findall(rf"^\s*(?:- )?holds at `?({SHA})`?: *\S", record, re.MULTILINE)
    if not made:
        return f"{name}: its first line does not name a `commit <sha>`"
    if not any(current(sha) for sha in made + held):
        return f"{name}: not from the commit under review (it names {', '.join(made + held)})"
    return None


def section(text: str, start: str, end: str) -> str:
    found = re.search(rf"^{start}.*?(?=^{end}|\Z)", text, re.MULTILINE | re.DOTALL)
    return found[0] if found else ""


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def problems(ticket_id: str, base: str) -> list[str]:
    """What is wrong with the ticket's records."""
    root = Path(git("rev-parse", "--show-toplevel").strip())
    tickets = list(root.glob(f".proj.tickets/[0-9]*/{ticket_id}-*.md"))
    if not re.fullmatch(r"T-\d{4}", ticket_id) or len(tickets) != 1:
        raise CannotTell(f"no ticket, or more than one, has the id {ticket_id}")
    if not git("branch", "--show-current").startswith(f"tickets/{ticket_id}/"):
        raise CannotTell(f"this is not a branch tickets/{ticket_id}/...")
    start = git("rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").strip()
    if start == git("rev-parse", "HEAD").strip():
        raise CannotTell(f"{base} is the commit under review itself")
    changed = git("diff", "--name-only", "--no-renames", "-z", f"{start}...HEAD").split("\0")
    pending = git("-C", str(root), "status", "--porcelain", "-uall", "--", *SHIPPED).splitlines()
    found: list[str | None] = [f"not committed: {line[3:]}" for line in pending]
    reports = root / ".proj.specs" / tickets[0].parent.name / "reports" / ticket_id
    plan = read(reports / "test-plan.md")
    if plan:
        if not kinds(plan):
            found.append("test-plan.md: no table with R, G or P in a column `Kind`")
        coverage = section(plan, "## Coverage", "## ")
        found.append(problem("coverage report", coverage, has_row(coverage)))
        if "G" in kinds(plan):
            mutations = read(reports / "mutations.txt")
            found.append(problem("mutation record", mutations, has_result(mutations)))
        if any(name.startswith("cantus/") for name in changed):
            contract = section(read(tickets[0]), r"- [^\n]*\*\*Contract list\*\*", "(?:- (?!holds at)|#)")
            found.append(problem("contract list", contract, has_item(contract)))
    elif any(name.startswith(("cantus/", "tests/", "scripts/")) for name in changed):
        found.append("test-plan.md: missing")
    elif not found:
        print("no record needed: no change in cantus/, tests/ or scripts/, and no test plan")
    return [line for line in found if line]


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("ticket")
    parser.add_argument("--base", default="origin/main")
    options = parser.parse_args()
    try:
        found = problems(options.ticket, options.base)
    except CannotTell as reason:
        print(f"cannot tell: {reason}")
        return 1
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
