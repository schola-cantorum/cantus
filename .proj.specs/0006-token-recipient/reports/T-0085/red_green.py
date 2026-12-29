"""T-0085: runs the tests of a slice on the product before that slice, and says for each why it failed.

usage: .venv/bin/python <this file> > red-green.txt, from the repository root. Copies in a temporary folder; no change here.
"""

import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

SLICES = [  # name, commit of the product, commit of the tests (None: this checkout), test file
    ("1, the token (rows 1 to 8)", "68e8193", "3fafde8", "tests/tui/test_token_kept.py"),
    ("2, the report (rows 9 to 23)", "3fafde8", "58725e3", "tests/tui/test_crash_report.py"),
    ("3, the page (row 25)", "69b8d07", "61ed828", "tests/docs/test_tui_page.py"),
    ("4, the reviews of stages 6 and 7", "58725e3", None, "tests/tui/test_crash_report.py"),
]


def red(one):
    name, product, tests, file = one
    with tempfile.TemporaryDirectory() as folder:

        def take(commit, *paths):
            if commit is None:
                subprocess.run(["cp", "-R", *paths, folder], check=True)
                return
            packed = subprocess.run(["git", "archive", commit, *paths], capture_output=True, check=True).stdout
            subprocess.run(["tar", "x", "-C", folder], input=packed, check=True)

        take(product, "cantus", "docs", "scripts", "pyproject.toml", "CHANGELOG.md", "README.md")
        take(tests, "tests")
        subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--tb=short", file],
            cwd=folder, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": folder, "PYTHONPATH": folder},
        )  # fmt: skip
    part = r"^_+ (test_.*?) _+$"
    pieces = re.split(part, done.stdout, flags=re.M)[1:]
    lines = []
    for test, said in zip(pieces[::2], pieces[1::2], strict=True):
        why = [line[1:].strip() for line in said.splitlines() if line.startswith("E  ")]
        text = re.sub(r"[\u2500-\u257f]+", "", why[0]) if why else "?"
        text = " ".join(text.replace(folder, ".").replace(str(pathlib.Path.cwd()), ".").split())
        # What failed in a chain of `and` stands at the end.
        lines.append(f"  {test}\n      {text if len(text) < 170 else text[:80] + ' ... ' + text[-85:]}")
    summary = re.findall(r"=+ (.*?) in [\d.]+s", done.stdout) or [done.stdout[-500:]]
    where = tests or "this checkout"
    return f"== slice {name}: product of {product}, tests of {where}: {summary[-1]}\n" + "\n".join(lines) + "\n"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        print("\n".join(pool.map(red, SLICES)))
