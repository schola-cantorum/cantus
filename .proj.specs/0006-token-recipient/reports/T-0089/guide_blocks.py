"""T-0089, row 11: every before and after block of the guide, on 0.7.2 from PyPI and on a build of this branch.

usage, from the repository root: .venv/bin/python <this file> <python with 0.7.2> <python with the build> [...pairs]
"""

import subprocess
import sys
import tempfile

sys.path.insert(0, ".")
from tests.docs.test_migration_guide_0_7_3 import ENDS, entries

ABOUT = "import cantus, sys, hashlib, pathlib, cantus.tui.client as c; p = cantus.__file__.split('site-packages'); print(sys.version.split()[0], cantus.__version__, '(its environment)/site-packages' + p[1] if p[1:] else p, 'client.py', hashlib.sha256(pathlib.Path(c.__file__).read_bytes()).hexdigest()[:16])"


def run(python, code):
    done = subprocess.run([python, "-I", "-c", code], capture_output=True, text=True, cwd=tempfile.gettempdir(), timeout=60)
    return done.returncode, (done.stderr if done.returncode else done.stdout).strip().splitlines()[-1]


bad = 0
for old, new in zip(sys.argv[1::2], sys.argv[2::2], strict=True):
    print("Python, version, hash of cantus/tui/client.py: before", run(old, ABOUT)[1], "| after", run(new, ABOUT)[1])
    for entry in ENDS:
        before, printed, refused, after, output = entries()[entry].series_fences
        code = ["\n".join(block.lines) for block in (before, before, after)]
        for what, python, text, said, status in zip(("before, on 0.7.2", "before, on the build", "after, on the build"), (old, new, new), code, (printed, refused, output), (0, 1, 0), strict=True):
            good = run(python, text) == (status, said.lines[-1])
            bad += not good
            print(f"  {'ok ' if good else 'BAD'} {entry} {what}")
print(f"{bad} differ")
