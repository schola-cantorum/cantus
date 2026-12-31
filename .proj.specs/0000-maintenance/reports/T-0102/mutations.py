"""Mutations of T-0102: <python> mutations.py <clone of the commit> > mutations.txt. Changes the clone, not the checkout."""

import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
SHELL, ROLES = "tests/test_reviewer_shell.py", "tests/test_collaboration_workflow.py"
SCRIPT, READER = "scripts/reviewer_shell.py", ".claude/agents/harness-reviewer.md"
MUTATIONS = [
    ("row 11", "Bash for harness-reviewer", READER, "Read, Glob, Grep", "Read, Glob, Grep, Bash", ROLES),
    ("row 11", "the Codex role may write", ".codex/agents/harness-reviewer.toml", '"read-only"', '"workspace-write"', ROLES),
    ("row 10", "Bash for the role with a shell", ".claude/agents/harness-reviewer-shell.md", "copy__run", "copy__run, Bash", ROLES),
    ("row 9", "writes are free", SCRIPT, "(deny file-write*)\n", "", SHELL),
    ("row 9", "the network is free", SCRIPT, "(deny network*)\n", "", SHELL),
    ("row 9", "the wide rule of the prototype", SCRIPT, "network-bind network-inbound (local", "network* (local", SHELL),
    ("row 9", "no loopback", SCRIPT, '(allow network-outbound (remote ip "localhost:*"))\n', "", SHELL),
    ("row 9", "the environment of the parent", SCRIPT, 'env={"PATH"', 'env={**os.environ, "PATH"', SHELL),
    ("row 8", "a link is a copy", SCRIPT, "COPY.resolve() != COPY or ", "", SHELL),
    ("row 8", "no look for the sandbox", SCRIPT, "if not SANDBOX.exists():", "if False:", SHELL),
    ("row 7", "children go on", SCRIPT, "os.killpg(process.pid, signal.SIGKILL)", "process.kill()", SHELL),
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
for path in (SHELL, ROLES):
    print(f"control | {path} | {tests(path)[1]}")
for row, name, file, old, new, path in MUTATIONS:
    target = root / file
    text = target.read_text(encoding="utf-8")
    assert text.count(old) == 1, (name, text.count(old))
    target.write_text(text.replace(old, new), encoding="utf-8")
    failed, summary = tests(path)
    target.write_text(text, encoding="utf-8")
    print(f"{'caught' if failed else 'SURVIVED'} | {row} | {name} | {summary} | {', '.join(failed)}")
