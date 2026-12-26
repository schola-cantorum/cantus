"""Run every code block of the 0.7.2 migration guide on the old release and on a build of the new one.

    .venv/bin/python guide_blocks.py <old python> <new python>

The repository's own test runs the new side only (tests/docs/test_migration_guide_0_7_2.py); this one uses
its comparison, and adds what the old release prints. Three runs for each series: the before block on
both, the after block on the new one. Each block runs alone, in an empty folder, under the page runner's
preamble (no sockets), without the checkout on its path. Exit status 0 when every run ends and prints as the
guide says.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from tests.docs.pages import Fence  # noqa: E402
from tests.docs.runner import RunResult  # noqa: E402
from tests.docs.test_migration_guide_0_7_2 import ALSO_ON_STDERR, ENDS, entries, lines, problems, script  # noqa: E402


# The same for the before blocks on 0.7.1: its crash report, and the report of an exception that was caught.
OLD_STDERR = {"C1": "InvalidURL: Invalid port: 'abc'", "A2": "LookupError: no canned answer"}


def run(python: str, *what: str, cwd: str) -> RunResult:
    env = {"PATH": os.environ["PATH"], "HOME": cwd}
    done = subprocess.run(
        [python, "-B", "-s", "-X", "utf8", *what],
        cwd=cwd, env=env, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
    )
    return RunResult(done.returncode, done.stdout, done.stderr)


def check(job: tuple[str, str, Fence, Fence, int, str, str | None]) -> bool:
    name, python, block, said, status, stream, also = job
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.py"
        page.write_text(script(block), encoding="utf-8")
        result = run(python, str(page), cwd=folder)
    found = problems(result, said, status, stream, also)
    print("FAIL" if found else "ok  ", f"{name}: status {result.returncode};",
          f"stdout {lines(result.stdout)}; stderr ends with {lines(result.stderr)[-1:]}", *found)
    return not found


def main(old: str, new: str) -> int:
    for side, python in (("old", old), ("new", new)):
        print(f"{side}:", run(python, str(HERE / "identity.py"), cwd="/").stdout.strip())
    jobs = []
    for entry, ends in ENDS.items():
        before, was, refused, after, output = entries()[entry].series_fences
        jobs += [
            (f"{entry} before on old", old, before, was, 0, "stdout", OLD_STDERR.get(entry)),
            (f"{entry} before on new", new, before, refused, *ends, None),
            (f"{entry} after on new", new, after, output, 0, "stdout", ALSO_ON_STDERR.get((entry, "after"))),
        ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        good = list(pool.map(check, jobs))
    print(f"{sum(good)} of {len(good)} runs as the guide says")
    return 0 if all(good) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
