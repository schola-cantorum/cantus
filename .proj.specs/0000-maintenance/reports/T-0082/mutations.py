"""Mutations of T-0082. Run from the repository root of a clone of its own, with the project's Python; every file is put back.

A pattern mutation must make `test_any_other_version_text_is_refused` fail. A version mutation must fail the tests named, and no other.
"""

import platform
import subprocess
import sys
from pathlib import Path

FORM, PROJECT, MODULE = Path("tests/version_form.py"), Path("pyproject.toml"), Path("cantus/__init__.py")
DEV = r"(\.dev{_NUMBER})?"
OTHER = "test_any_other_version_text_is_refused"
PUBLIC, DIST, EQUAL = "test_the_version_is_a_release_or_a_development_version", "test_pyproject_version_is_a_release_or_a_development_version", "test_dunder_version_aligned_with_pyproject"


def version(new: str, *files: Path) -> dict[Path, tuple[str, str]]:
    old = MODULE.read_text().split('__version__ = "')[1].split('"')[0]
    return {f: (f'ersion{"" if f is PROJECT else "__"} = "{old}"', f'ersion{"" if f is PROJECT else "__"} = "{new}"') for f in files}


CASES: dict[str, tuple[dict[Path, tuple[str, str]], set[str]]] = {
    "control": ({}, set()),
    "no .devN, as before": ({FORM: (DEV, "")}, {"test_x_y_z_and_x_y_z_dev_n_are_accepted"}),
    "no end": ({FORM: (DEV, DEV + "(?s:.*)")}, {OTHER}),
    "any text after .dev": ({FORM: (DEV, r"(\.dev.*)?")}, {OTHER}),
    "letters in any case": ({FORM: (DEV + '")', DEV + '", re.IGNORECASE)')}, {OTHER}),
    "rc as well": ({FORM: (DEV, DEV + r"(rc\d+)?")}, {OTHER}),
    "numbers as before, \\d+": ({FORM: ("(0|[1-9][0-9]*)", r"(\\d+)")}, {OTHER}),
    "0.8.0rc1 in both files": (version("0.8.0rc1", PROJECT, MODULE), {PUBLIC, DIST}),
    "0.8.0.dev0 in pyproject.toml only": (version("0.8.0.dev0", PROJECT), {EQUAL}),
    "0.8.0.dev0 in cantus/__init__.py only": (version("0.8.0.dev0", MODULE), {EQUAL}),
    "0.8.0.dev0 in both files": (version("0.8.0.dev0", PROJECT, MODULE), set()),
}
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
print(f"commit {commit}, {platform.platform()}, Python {platform.python_version()}")
wrong = 0
for name, (edits, expected) in CASES.items():
    before = {f: f.read_text() for f in edits}
    try:
        for f, (old, new) in edits.items():
            assert before[f].count(old) == 1, (name, f, old)
            f.write_text(before[f].replace(old, new))
        run = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "tests/test_public_api.py", "tests/test_distribution_config.py"]
        done = subprocess.run(run, capture_output=True, text=True)
    finally:
        for f, text in before.items():
            f.write_text(text)
    failed = [line.split("::")[1].split(" - ")[0] for line in done.stdout.splitlines() if line.startswith("FAILED")]
    ok = {f.split("[")[0] for f in failed} == expected and done.returncode == bool(expected)
    wrong += not ok
    print(f"{'as expected' if ok else 'WRONG      '} | {name} | failed: {', '.join(ascii(f)[1:-1] for f in failed) or 'none'} | {done.stdout.splitlines()[-1].strip('= ')}")
sys.exit(bool(wrong))
