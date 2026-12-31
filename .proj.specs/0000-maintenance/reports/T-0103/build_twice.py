"""Stage 8 of T-0103 without GitHub: the `run` steps of the job `build`, then the comparison of `publish`.

    <python with yaml> build_twice.py <clone of the commit> <folder with python and pip 3.12>
"""

import os
import subprocess
import sys
from pathlib import Path

import yaml

root, tools = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).absolute()
jobs = yaml.safe_load((root / ".github/workflows/release.yml").read_text(encoding="utf-8"))["jobs"]
output = root / "github-output"
env = {"PATH": f"{tools}:/usr/bin:/bin:/usr/sbin:/sbin", "HOME": os.environ["HOME"], "GITHUB_OUTPUT": str(output)}


def run(step, **more):
    ended = subprocess.run(["bash", "-e", "-c", step["run"]], cwd=root, env={**env, **more}, capture_output=True, text=True)
    last = (ended.stdout.strip() or ended.stderr.strip()).splitlines()[-3:]
    print(f"{step['name']}: status {ended.returncode}", *last, sep="\n    ")
    if ended.returncode:
        sys.exit(1)


for step in jobs["build"]["steps"]:
    if "run" in step:
        run(step)
sums = "\n".join(output.read_text().splitlines()[1:-1])
run(jobs["publish"]["steps"][1], SUMS=sums)
