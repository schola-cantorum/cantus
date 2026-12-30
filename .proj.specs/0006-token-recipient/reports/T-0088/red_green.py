"""T-0088: runs the tests of a slice on the product before that slice, and says for each why it failed.

usage: .venv/bin/python <this file> > red-green.txt, from the repository root. Copies in a temporary folder; no change here.
"""

import pathlib
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

BASE = "dc1d806"  # main with T-0087
SLICES = [  # name, commit of the product, commit of the tests (None: this checkout), test file, which tests
    ("the panes and `error`, rows 1 to 11", BASE, None, "tests/tui/test_masked.py", ""),
    # Left out: the tests of 1 MB and of a cut, because the old product works at them for minutes; and all circles but
    # two, because each is stopped after 10 s only.
    ("the report, rows 12 to 14 and 16 to 19", BASE, None, "tests/tui/test_crash_report.py", "has_the_mask or arrow or escaped_as or words_of_a_report or look_for_colours or 10000 or 50000 or 500_char or every_word or brackets or rings or three_lines or in_a_variable or ten_whole or led_to or tag_of or each_part or without_words"),
    ("a circle, row 15", BASE, None, "tests/tui/test_crash_report.py", "lead_back and two or circle_in_the_running or without_a_circle or lead_back and group"),
    ("what a pane keeps, row 17", BASE, None, "tests/tui/test_token_kept.py", "has_the_mask"),
    ("the pages, row 20", BASE, None, "tests/docs/test_tui_page.py", "masked"),
    ("the three points of the check of #153", BASE, None, "tests/tui/test_no_token_over_http.py", "judged_as_it or without_the_argument"),
]


def red(one):
    name, product, tests, file, which = one
    with tempfile.TemporaryDirectory() as folder:

        def take(commit, *paths):
            if commit is None:
                subprocess.run(["cp", "-R", *paths, folder], check=True)
                return
            packed = subprocess.run(["git", "archive", commit, *paths], capture_output=True, check=True).stdout
            subprocess.run(["tar", "x", "-C", folder], input=packed, check=True)

        take(product, "cantus", "docs", "scripts", "llms.txt", "pyproject.toml", "CHANGELOG.md", "README.md")
        take(tests, "tests")
        for one in pathlib.Path(folder, "tests/tui").glob("test_*.py"):  # what does not end is not waited for so long
            text = one.read_text(encoding="utf-8").replace("@limited", "@__import__('functools').partial(limited, seconds=8)")
            one.write_text(text.replace("seconds=60", "seconds=20"), encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--tb=short", file, "-k", which],
            cwd=folder, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": folder, "PYTHONPATH": folder},
        )  # fmt: skip
    part = r"^_+ (test_.*?) _+$"
    pieces = re.split(part, done.stdout, flags=re.M)[1:]
    lines, reasons = Counter(), {}  # a test is one line, with the reason of its first case
    for test, said in zip(pieces[::2], pieces[1::2], strict=True):
        why = [line[1:].strip() for line in said.splitlines() if line.startswith("E  ")]
        text = re.sub(r"[\u2500-\u257f]+", "", why[0]) if why else said.strip().splitlines()[0]  # pytest.fail()
        text = " ".join(text.replace(folder, ".").replace(str(pathlib.Path.cwd()), ".").split())
        # What failed in a chain of `and` stands at the end.
        test = test.split("[")[0]
        lines[test] += 1
        reasons.setdefault(test, text if len(text) < 170 else text[:80] + " ... " + text[-85:])
    summary = re.findall(r"=+ (.*?) in [\d.]+s", done.stdout) or [done.stdout[-500:]]
    where = tests or "this checkout"
    return f"== slice {name}: product of {product}, tests of {where}: {summary[-1]}\n" + "\n".join(f"  {n} x {line}\n      {reasons[line]}" for line, n in lines.items()) + "\n"


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        print("\n".join(pool.map(red, SLICES)))
