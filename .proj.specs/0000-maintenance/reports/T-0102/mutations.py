"""Mutations of T-0102: <python> mutations.py <clone of the commit> > mutations.txt. Changes the clone, not the checkout."""

import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
RECORDS, ROLES = "tests/test_check_ticket_records.py", "tests/test_collaboration_workflow.py"
SCRIPT, READER = "scripts/check_ticket_records.py", ".claude/agents/harness-reviewer.md"
MUTATIONS = [
    ("row 11", "Bash for harness-reviewer", READER, "Read, Glob, Grep", "Read, Glob, Grep, Bash", ROLES),
    ("row 11", "the Codex role may write", ".codex/agents/harness-reviewer.toml", '"read-only"', '"workspace-write"', ROLES),
    ("row 4", "cantus/ brings no check", SCRIPT, '("cantus/", "tests/", "scripts/")', '("tests/", "scripts/")', RECORDS),
    ("row 4", "tests/ brings no check", SCRIPT, '("cantus/", "tests/", "scripts/")', '("cantus/", "scripts/")', RECORDS),
    ("row 4", "scripts/ brings no check", SCRIPT, '("cantus/", "tests/", "scripts/")', '("cantus/", "tests/")', RECORDS),
    ("row 5", "a record has to be committed", SCRIPT, ', ":(top,exclude).proj.*")', ",)", RECORDS),
]


def tests(path):
    ended = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-cov", "--tb=line", path], cwd=root, capture_output=True, text=True
    )
    lines = ended.stdout.splitlines()
    failed = [line.split("::", 1)[1].split(" - ")[0] for line in lines if line.startswith("FAILED")]
    return failed, lines[-1].strip("= ")


sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
print(f"commit {sha}, {sys.platform}, Python {sys.version.split()[0]}")
for path in (RECORDS, ROLES):
    print(f"control | {path} | {tests(path)[1]}")
for row, name, file, old, new, path in MUTATIONS:
    target = root / file
    text = target.read_text(encoding="utf-8")
    assert text.count(old) == 1, (name, text.count(old))
    target.write_text(text.replace(old, new), encoding="utf-8")
    failed, summary = tests(path)
    target.write_text(text, encoding="utf-8")
    print(f"{'caught' if failed else 'SURVIVED'} | {row} | {name} | {summary} | {', '.join(failed)[:120]}")
