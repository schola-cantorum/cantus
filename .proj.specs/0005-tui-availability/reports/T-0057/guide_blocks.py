"""Run every code block of a migration guide on the old release and on a build of the new one.

    .venv/bin/python guide_blocks.py <guide> <old python> <new python>

The repository's own test (tests/docs/guide.py) can run the new build only, so the first output of a
series, what the old release prints, is checked here. Each block runs alone, in a subprocess in an empty
folder, under the page runner's preamble (no sockets), without the checkout on its path.
Exit status 0 when every output is the one the guide gives.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from tests.docs.guide import SERIES, _printed_lines, _series, check_format, parse_guide  # noqa: E402
from tests.docs.pages import Fence, ParsedPage, PythonBlock  # noqa: E402
from tests.docs.runner import build_page_script  # noqa: E402


def run(python: str, block: Fence) -> list[str]:
    page = ParsedPage(fences=[block], python_blocks=[PythonBlock(0, block, None, [])], malformed=[])
    with tempfile.TemporaryDirectory() as folder:
        script = Path(folder) / "page.py"
        script.write_text(build_page_script(page).source, encoding="utf-8")
        env = {"PATH": os.environ["PATH"], "HOME": folder}
        done = subprocess.run(
            [python, "-B", "-s", "-X", "utf8", str(script)],
            cwd=folder, env=env, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
        )
    lines = _printed_lines(done.stdout)
    if done.returncode:
        lines.append(done.stderr.strip().split("\n")[-1])
    return lines


def version(python: str) -> str:
    code = "import cantus, sys; from importlib.metadata import version as v; print(cantus.__version__, 'Python', sys.version.split()[0], 'textual', v('textual'), 'httpx', v('httpx'))"
    return subprocess.run([python, "-I", "-c", code], capture_output=True, text=True, cwd="/").stdout.strip()


def main(path: str, old: str, new: str) -> int:
    guide = parse_guide(Path(path).read_text(encoding="utf-8"))
    print("old:", version(old))
    print("new:", version(new))
    problems = check_format(guide)
    jobs = []
    for entry in guide.entries:
        for number, fences in enumerate(_series(entry), start=1):
            if tuple(fence.info for fence in fences) != SERIES:
                continue
            before, was, refused, after, output = fences
            name = f"{entry.id}.{number}"
            jobs += [
                (f"{name} before on old", old, before, was),
                (f"{name} before on new", new, before, refused),
                (f"{name} after  on new", new, after, output),
            ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        found = list(pool.map(lambda job: run(job[1], job[2]), jobs))
    for (name, _, _, said), printed in zip(jobs, found):
        good = printed == _printed_lines("\n".join(said.lines))
        print("ok  " if good else "FAIL", name, "->", " | ".join(printed))
        if not good:
            problems.append(name)
    for problem in problems:
        print("problem:", problem)
    print(f"{guide.series} series, {guide.exempt} exempt, {guide.prose} prose; {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
