"""Mutations of T-0090, each in a copy of the package. Usage: mutations.py <python>"""

import pathlib
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[4]
GUARD = "cantus/serve/_guard.py"
TESTS = ["tests/serve/test_channels_exemption.py"]
HEAD = '    if scope["type"] == "http" and scope.get("method") == "HEAD":\n'
CLASS = "_can_answer_head_as_get(route) and "
M = [
    ("control", None, "", ""),
    ("the old rule", GUARD, HEAD, "    if False:\n"),
    ("the old rule at the top level only", GUARD, "    route = _first_match(routes, scope)\n", '    route = _first_match(routes, {**scope, "method": "OTHER"} if scope.get("method") == "HEAD" else scope)\n'),
    ("the old rule in an included router only", GUARD, "        route = _first_match(_routes_of_included_router(route), scope)", '        route = _first_match(_routes_of_included_router(route), {**scope, "method": "OTHER"} if scope.get("method") == "HEAD" else scope)'),
    ("every method looked up again as GET", GUARD, HEAD, '    if scope["type"] == "http":\n'),
    ("a GET route before one that takes HEAD", GUARD, "    partial = []\n    for route in routes:\n", '    partial = []\n    if scope.get("method") == "HEAD":\n        scope = {**scope, "method": "GET"}\n    for route in routes:\n'),
    ("a route that declined counts", GUARD, "        if match is Match.PARTIAL:\n            partial.append(route)\n", "        partial.append(route)\n"),
    ("the class does not count", GUARD, CLASS, ""),
    ("no fallback to the first partial match", GUARD, "    return partial[0] if partial else None", "    return None"),
    ("the last partial match", GUARD, "    return partial[0] if partial else None", "    return partial[-1] if partial else None"),
    ("an included router cannot answer", GUARD, ' or not hasattr(route, "path")', ""),
    ("the original route is not looked at", GUARD, 'getattr(route, "original_route", route)', "route"),
    ("a partial match before a full one", GUARD, "        if match is Match.FULL:\n            return route\n        if match is Match.PARTIAL", "        if match is Match.FULL and not partial:\n            return route\n        if match is Match.PARTIAL"),
    ("a partial match shows a credential", GUARD, "                if match is Match.FULL:\n                    dependencies", "                if match is not Match.NONE:\n                    dependencies"),
    ("exempt when a matcher raises", GUARD, 'failed: %s", type(error).__name__)\n            return False', 'failed: %s", type(error).__name__)\n            return True'),
]


def one(mutation):
    name, file, old, new = mutation
    with tempfile.TemporaryDirectory() as folder:
        for part in ("cantus", "tests"):
            shutil.copytree(ROOT / part, pathlib.Path(folder, part), ignore=shutil.ignore_patterns("__pycache__"))
        if file:
            path = pathlib.Path(folder, file)
            text = path.read_text()
            assert text.count(old) == 1, (name, text.count(old))
            path.write_text(text.replace(old, new))
        done = subprocess.run(
            [sys.argv[1], "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", "--tb=line", *TESTS],
            cwd=folder, env={"PYTHONPATH": folder, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True,
        )
    failed = sorted({line.split("::")[1].split("[")[0].split(" ")[0] for line in done.stdout.splitlines() if line.startswith("FAILED")})
    verdict = "killed" if failed else "SURVIVED" if file else "passes"
    return f"{verdict:8} {name}: {done.stdout.strip().splitlines()[-1]}\n" + "".join(f"           {test}\n" for test in failed)


commit = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
print("commit", commit, "Python", subprocess.run([sys.argv[1], "-c", "import sys,fastapi,starlette;print(sys.version.split()[0],'fastapi',fastapi.__version__,'starlette',starlette.__version__)"], capture_output=True, text=True).stdout.strip())
with ThreadPoolExecutor(2) as pool:
    for text in pool.map(one, M):
        print(text, end="", flush=True)
