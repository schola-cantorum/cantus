"""S8-3 (blocks): every `python before` block on the installed cantus must print the first output.
usage: python -I on070.py <guide>   (cwd: outside every checkout; run with the 0.7.0 environment)"""

import re
import subprocess
import sys
import tempfile
import pathlib
from concurrent.futures import ThreadPoolExecutor
import cantus
import platform

text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
print(
    "python",
    platform.python_version(),
    platform.platform(),
    "| cantus",
    cantus.__version__,
    cantus.__file__,
)
pairs = re.findall(r"```python before\n(.*?)```\n\n[^\n]*\n\n```text output\n(.*?)```", text, re.S)
ids = [
    re.findall(r"^### .*\((\w+)\)$", text[: m.start()], re.M)[-1]
    for m in re.finditer(r"```python before\n", text)
]
assert len(pairs) == len(ids)


def one(code):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp, "b.py")
        p.write_text(code, encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "-I", "-B", str(p)], cwd=tmp, capture_output=True, text=True
        )
    out = [line.rstrip() for line in r.stdout.splitlines() if line.strip()]
    return out + ([r.stderr.strip().split("\n")[-1]] if r.returncode else [])


with ThreadPoolExecutor(4) as ex:
    outs = list(ex.map(one, [c for c, _ in pairs]))
bad = 0
for i, (_, want), got in zip(ids, pairs, outs):
    want = [line.rstrip() for line in want.splitlines() if line.strip()]
    ok = got == want
    bad += not ok
    print("ok  " if ok else "FAIL", i, got, "" if ok else f"guide says {want}")
print(f"{len(pairs) - bad}/{len(pairs)} blocks print the guide's 0.7.0 output")
sys.exit(bool(bad))
