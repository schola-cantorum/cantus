"""Change the records, one thing at a time, and see that the tests of T-0057 notice (rows 6 and 7).

    .venv/bin/python mutations.py <an empty folder>

Works on a copy of the checkout, so nobody who reads the checkout sees a mutation. The first and the last run
are controls without a change.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CL, GUIDE = "CHANGELOG.md", "docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md"
RECORDS, BLOCKS = "tests/docs/test_release_records.py", "tests/docs/test_migration_guide_0_7_2.py"

# file, text, its replacement, the test file, and a piece of the name of the test that has to fail
MUTATIONS = [
    ("README.md", "- [v0.7.1 → v0.7.2](./docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)\n", "", RECORDS, "is_linked_from_the_readme"),
    ("README.zhTW.md", "[v0.7.1 → v0.7.2]", "[v0.7.1 → v0.8.0]", RECORDS, "shows_the_versions"),
    ("docs/README.md", "[v0.7.1 → v0.7.2](migrations/MIGRATION_v0.7.1_to_v0.7.2.md)", "[v0.7.0 → v0.7.1](migrations/MIGRATION_v0.7.0_to_v0.7.1.md)", RECORDS, "most_recent"),
    (CL, "#the-client-needs-asyncio-n6", "#the-client-needs-asyncio-n9", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "[N6](docs", "[N5](docs", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "## 🔒 [0.7.1]", "## 🔒 [0.7.1]\n\n[x](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "`TOO_LARGE`、", "", RECORDS, "tr_61[CHANGELOG"),
    (CL, "`TOO_LARGE`、", "<!-- `TOO_LARGE` -->", RECORDS, "tr_61[CHANGELOG"),
    (CL, "，並送出 `Accept-Encoding: identity`", "", RECORDS, "tr_61[CHANGELOG"),
    (CL, "，`workers.cancel_all()` 也會停掉它們", "", RECORDS, "tr_61[CHANGELOG"),
    (CL, "，游標會移到第一列", "，游標會移走", RECORDS, "tr_61[CHANGELOG"),
    (GUIDE, "Accept-Encoding: identity", "a header", RECORDS, "tr_61[MIGRATION"),
    (GUIDE, "`status` is\n  `None`", "`status` is\n  missing", RECORDS, "tr_61[MIGRATION"),
    (GUIDE, "the highlight goes to the first row", "the highlight moves", RECORDS, "tr_61[MIGRATION"),
    (GUIDE, "the dashboard failed with status 1", "the dashboard failed with status 2", BLOCKS, "guide_says[C1]"),
    (GUIDE, "```text refused\nruns: 0", "```text refused\nruns: 1", BLOCKS, "guide_says[A1]"),
    (GUIDE, "    print(\"the dashboard failed with status\", stop.code)", "    print(\"the dashboard failed with status\", stop.code)\n    raise", BLOCKS, "guide_says[C1]"),
    (GUIDE, "from cantus.tui import run_tui\n\nrun_tui(", "from cantus.tui import run_tui\n\nprint(\"hello\")\nrun_tui(", BLOCKS, "guide_says[C1]"),
    (GUIDE, "](#the-client-needs-asyncio-n6)", "](#the-client-needs-asyncio-n9)", BLOCKS, "follows_the_format"),
    (GUIDE, "### The client needs asyncio (N6)", "### The client needs asyncio (N7)", BLOCKS, "planned_as"),
    (GUIDE, "tui.md#when-a-server-sends-a-lot", "tui.md#when-a-server-sends-much", BLOCKS, "links_to_other_pages"),
]


def failures(copy: Path, *tests: str) -> list[str]:
    env = {**os.environ, "PATH": f"{ROOT}/.venv/bin:{os.environ['PATH']}"}
    done = subprocess.run(
        [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", *tests],
        cwd=copy, env=env, capture_output=True, text=True,
    )
    # A test that could not run says nothing: an error, or no test at all, ends this script.
    if done.returncode not in (0, 1) or re.search(r"^ERROR|\d+ error", done.stdout, re.MULTILINE):
        raise SystemExit((done.stdout + done.stderr)[-2000:])
    return [line.split(" - ")[0].split("::")[1] for line in done.stdout.splitlines() if line.startswith("FAILED")]


def copied(copy: Path) -> Path:
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True)
    for name in files.stdout.splitlines():
        wanted = name.startswith(("cantus/", "tests/docs/", "docs/", "README", "CHANGELOG", "pyproject"))
        if (wanted or re.fullmatch(r"tests/[^/]+", name)) and (ROOT / name).is_file():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, copy / name)
    subprocess.run(["git", "init", "-q"], cwd=copy, check=True)  # tests/docs asks git for the state of the tree
    return copy


def mutate(copy: Path, before: list[str], mutation: tuple[str, str, str, str, str]) -> tuple[bool, str]:
    name, old, new, test, expected = mutation
    path = copy / name
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"not in {name}: {old!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    where = [test, "-k", expected.split("[")[1].rstrip("]")] if "guide_says" in expected else [test]
    found = [f for f in failures(copy, *where) if f not in before and expected in f]
    path.write_text(text, encoding="utf-8")
    return bool(found), f"{'caught' if found else 'MISSED'} {name}: {old[:50]!r} -> {new[:50]!r}: {found}"


def main(folder: str) -> int:
    copies = [copied(Path(folder) / f"copy-{n}") for n in range(4)]
    before = failures(copies[0], RECORDS, BLOCKS)
    print("control:", before or "all pass")

    def some(n: int) -> list[tuple[bool, str]]:
        return [mutate(copies[n], before, mutation) for mutation in MUTATIONS[n::4]]

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = [result for part in pool.map(some, range(4)) for result in part]
    for _, said in results:
        print(said)
    after = failures(copies[0], RECORDS, BLOCKS)
    print("control:", after or "all pass")
    caught = sum(good for good, _ in results)
    print(f"{caught} of {len(MUTATIONS)} caught")
    return 1 if caught < len(MUTATIONS) or before or after else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
