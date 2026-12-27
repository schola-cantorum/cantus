"""T-0069, A3 at stage 8: the program of an installed wheel ends while OpenSSL is at work. POSIX.

usage, from the repository root: .venv/bin/python <this file> <env>/bin/python <wheel> <commit>

The console, the server and the notes are those of tests/tui/test_leaving.py. The program runs with `-I` in a folder outside the checkout, so
that it can only import what is installed; what it imported is noted, and compared with the wheel and the commit as the harness does.
"""

import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path.cwd()
sys.path[:0] = [str(ROOT), str(ROOT / ".proj.specs/0005-tui-availability/reports/stage8-probe")]
import run  # noqa: E402

from tests.tui import test_leaving as leaving  # noqa: E402

PATH = 'sys.path.insert(0, os.environ["CANTUS_ROOT"])\n'
assert PATH in leaving.PROGRAM
PROGRAM = leaving.PROGRAM.replace(PATH, "").replace(
    "from cantus.cli import main\n",
    'from cantus.cli import main\nimport cantus\nwith open(os.path.join(folder, "file"), "w") as file:\n    file.write(cantus.__file__)\n',
)


class Folders:
    def mktemp(self, name):
        return pathlib.Path(tempfile.mkdtemp(prefix=name))


def main():
    python = pathlib.Path(sys.argv[1]).absolute()
    outside = pathlib.Path(tempfile.mkdtemp())
    build = run.identify(python, pathlib.Path(sys.argv[2]), sys.argv[3], outside)
    prefix = str(python.parent.parent)
    for key, value in build.items():
        print(f"{key}: {value.replace(prefix, '<env>')}")
    os.chdir(outside)
    server = leaving.url.__wrapped__(Folders())
    url = next(server)
    failed = 0
    for how, key, status in (("q", "q", 0), ("crash", "2", 1)):
        for _ in range(5):
            with tempfile.TemporaryDirectory() as folder:
                result = leaving.in_a_pseudo_terminal([str(python), "-I", "-c", PROGRAM, folder, how, url], key, pathlib.Path(folder, "begun"))
                notes = {name: pathlib.Path(folder, name).read_text() for name in ("end", "file", "fatal")}
            rest = result.pop("rest")
            said = "nothing" if not rest.strip() else f"{rest.count('Traceback (most recent call last)')} traceback, the test's own: {'made by the test' in rest}"
            good = (result["status"], result["settings"], result["screen"], notes["fatal"], notes["file"]) == (status, True, True, "", build["cantus.__file__"])
            good = good and said == ("nothing" if how == "q" else "1 traceback, the test's own: True") and "Exception ignored" not in rest
            good = good and result["pressed"] and notes["end"] == "1"  # else it shows nothing
            failed += not good
            print(f"{'ok  ' if good else 'FAIL'} {how:5} status {result['status']}, {result['seconds']:.2f} s after the key, terminal as before {result['settings'] and result['screen']}, "
                  f"threads at work at the end {notes['end']}, printed after it: {said}, cantus {notes['file'].replace(prefix, '<env>')}", flush=True)
    server.close()
    return failed


sys.exit(main())
