"""Each deliberate change alone, in a copy of the working tree, against the test that must see it (T-0034).

    python mutate.py <empty folder for the copies> <python with today's packages> <python on the lowest bounds>
"""
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
work, new, low = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
assert not any(work.iterdir()), "the folder has to be empty: the copies in it are deleted"
WF, PP, SC, G = ".github/workflows/test.yml", "pyproject.toml", "scripts/lowest_versions.py", "tests/test_guardrail_config.py"
JOB, BOUND, HOST = f"{G}::test_the_suite_also_runs_on_the_lowest_declared_versions", "tests/test_distribution_config.py", "tests/serve/test_host_check.py"
INSTALL = 'uv pip install --system --resolution lowest-direct -e ".[dev,serve,providers,tui,huggingface]"'
LOOKUP = "        return self._route_demands_credential(scope)\n"
# name, file, old text, new text, tests, python. LOWEST-PYTEST stands for the pytest step of the job; None for 3.13 instead of 3.10.
CASES = [
    ("1 the option taken out", WF, INSTALL, INSTALL.replace("--resolution lowest-direct ", ""), JOB, new),
    ("1 an extra taken out", WF, INSTALL, INSTALL.replace(",tui", ""), JOB, new),
    ("1 Python 3.13", WF, '          python-version: "3.10"\n\n      - name: Set up uv\n        uses: astral-sh/setup-uv@v8.1.0\n        with:\n          enable-cache: false\n\n      - name: Install the lowest', None, JOB, new),
    ("1 || true after pytest", WF, "LOWEST-PYTEST", "        run: pytest || true\n", JOB, new),
    ("1 another interpreter for pytest", WF, "LOWEST-PYTEST", "        run: core/bin/python -m pytest\n", JOB, new),
    ("1 the comparison and the imports taken out", WF, "        run: python scripts/lowest_versions.py dev serve providers tui huggingface\n", "        run: python --version\n", JOB, new),
    ("1 the core alone taken out", WF, "          core/bin/python scripts/lowest_versions.py --core\n", "", JOB, new),
    ("1 the job may fail", WF, "    name: pytest on the lowest declared versions, Python 3.10\n", "    name: pytest on the lowest declared versions, Python 3.10\n    continue-on-error: true\n", JOB, new),
    ("1 not on pull requests", WF, "  pull_request:\n", "", JOB, new),
    ("1b two bounds for one package", SC, "if bounds.setdefault(other, bound) != bound:", "if bounds.setdefault(other, bound) and False:", "tests/test_lowest_versions.py", new),
    ("1b a marker without an extra is passed over", SC, "if of is None or of[1] in extras:", "if of and of[1] in extras:", "tests/test_lowest_versions.py", new),
    ("1 the job needs another one", WF, "    name: pytest on the lowest declared versions, Python 3.10\n", "    name: pytest on the lowest declared versions, Python 3.10\n    needs: lint\n", JOB, new),
    ("1 defaults of the job", WF, "    name: pytest on the lowest declared versions, Python 3.10\n", "    name: pytest on the lowest declared versions, Python 3.10\n    defaults: {run: {shell: 'true {0}'}}\n", JOB, new),
    ("1 a shell that does nothing", WF, "LOWEST-PYTEST", "        run: pytest\n        shell: 'true {0}'\n", JOB, new),
    ("1 another folder", WF, "LOWEST-PYTEST", "        run: pytest\n        working-directory: docs\n", JOB, new),
    ("1 another commit", WF, "        uses: actions/checkout@v6\n        with:\n          persist-credentials: false\n\n      - name: Set up Python 3.10\n", "        uses: actions/checkout@v6\n        with:\n          persist-credentials: false\n\n      - name: Set up Python 3.10\n".replace("false\n", "false\n          ref: main\n", 1), JOB, new),
    ("1 the providers beside the lowest pydantic taken out", WF, "          core/bin/python scripts/lowest_versions.py --core providers\n", "", JOB, new),
    ("1b one more package let off", SC, "LIFTED = {\n", "LIFTED = {\n    \"uvicorn\": \"\",\n", "tests/test_lowest_versions.py", new),
    ("1b any answer of the agent will do", SC, "if ran != [(17, 25)] or getattr(last, \"answer\", None) != \"42\":", "if ran != [(17, 25)]:", "tests/test_lowest_versions.py", new),
    ("1b the tool need not run", SC, "if ran != [(17, 25)] or getattr", "if getattr", "tests/test_lowest_versions.py", new),
    ("1b --core lets pydantic off", SC, "{} if core else LIFTED", "LIFTED", "tests/test_lowest_versions.py", new),
    ("1b no client is made", SC, "if name in CLIENTS:", "if False:", "tests/test_lowest_versions.py", new),
    ("1b a provider without a client", SC, '"groq": "Groq", ', "", "tests/test_lowest_versions.py", new),
    ("3 openai", PP, '"openai>=1.55.3,<2"', '"openai>=1.50,<2"', BOUND, new),
    ("3 groq", PP, '"groq>=0.13,<1"', '"groq>=0.11,<1"', BOUND, new),
    ("3 pydantic", PP, '"pydantic>=2.0.3"', '"pydantic>=2.0"', BOUND, new),
    ("1b no comparison", SC, "elif _release(installed) != _release(bound) and name not in lifted:", "elif False:", "tests/test_lowest_versions.py", new),
    ("1b LIFTED may be out of date", SC, "elif _release(installed) == _release(bound) and name in lifted:", "elif False:", "tests/test_lowest_versions.py", new),
    ("1b no import", SC, "module = importlib.import_module(", "module = str(", "tests/test_lowest_versions.py", new),
    ("1b a missing package is passed over", SC, '            found.append(f"{name} is not installed")\n', "", "tests/test_lowest_versions.py", new),
    ("1b always status 0", SC, "return 1 if found or not bounds else 0", "return 0", "tests/test_lowest_versions.py", new),
    ("3 websockets", PP, '"websockets>=14.1"', '"websockets>=13"', BOUND, new),
    ("3 uvicorn", PP, '"uvicorn>=0.30.3,<1"', '"uvicorn>=0.30,<1"', BOUND, new),
    ("3 google-genai", PP, '"google-genai>=0.7,<1"', '"google-genai>=0.3,<1"', BOUND, new),
    ("3 pyyaml", PP, '"pyyaml>=6.0.2"', '"pyyaml>=6"', BOUND, new),
    ("3 pytest-cov", PP, '"pytest-cov>=7.0"', '"pytest-cov>=4.0"', BOUND, new),
    ("4 the guard lets it through, today's FastAPI", "cantus/serve/_guard.py", LOOKUP, "        return True\n", HOST, new),
    ("4 the guard lets it through, lowest FastAPI", "cantus/serve/_guard.py", LOOKUP, "        return True\n", HOST, low),
    ("4 the guard never leaves it to the route, lowest FastAPI", "cantus/serve/_guard.py", LOOKUP, "        return False\n", HOST, low),
    ("4 no credential check, lowest FastAPI", "cantus/serve/security.py", "    raise HTTPException(\n        status_code=status.HTTP_401_UNAUTHORIZED,", "    return\n    raise HTTPException(\n        status_code=status.HTTP_401_UNAUTHORIZED,", HOST, low),
    ("5 llms.txt recommends 3.12", "llms.txt", "Python 3.13 is recommended", "Python 3.12 is recommended", "tests/docs/test_quickstart_environment.py", new),
    ("5 llms.txt without the words on runtime", "llms.txt", "; use Python 3.13 or older: on 3.15 it does not install, on 3.14 only with `uv`, not with plain `pip` (tried on macOS)", "", "tests/docs/test_quickstart_environment.py", new),
    ("7 the real module is not put back", "tests/test_factory.py", "    monkeypatch.setitem(sys.modules, name, mod)\n", "    sys.modules[name] = mod\n", "tests/test_factory.py tests/providers/test_nvidia_adapter.py", new),
    ("7 the same on the lowest versions", "tests/test_factory.py", "    monkeypatch.setitem(sys.modules, name, mod)\n", "    sys.modules[name] = mod\n", "tests/test_factory.py tests/providers/test_nvidia_adapter.py", low),
]
TESTS = sorted({(t, p) for *_, t, p in CASES if "::" not in t})
CASES = [("control", None, None, None, t, p) for t, p in [(JOB, new), *TESTS]] + CASES


def one(numbered: tuple) -> str:
    number, (name, file, old, text, tests, python) = numbered
    copy = work / str(number)
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0")
    for path in filter(None, tracked):
        if path.startswith((".proj", "docs/codegraph", "assets", "docs/interactive")):
            continue
        (copy / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, copy / path)
    subprocess.run("git init -q && git add -A", shell=True, cwd=copy, check=True)  # some tests list the tracked files
    if file:
        source = (copy / file).read_text(encoding="utf-8")
        if old == "LOWEST-PYTEST":
            head, tail = source.split("  lowest:\n")
            changed = head + "  lowest:\n" + tail.replace("        run: pytest\n", text, 1)
        else:
            text = old.replace("3.10", "3.13") if text is None else text
            assert source.count(old) == 1, (name, source.count(old))
            changed = source.replace(old, text)
        assert changed != source, name
        (copy / file).write_text(changed, encoding="utf-8")
    done = subprocess.run(
        [python, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", *tests.split()],
        cwd=copy, capture_output=True, text=True, env={"PYTHONPATH": str(copy), "PATH": f"{Path(python).parent}:/usr/bin:/bin"},
    )
    shutil.rmtree(copy)  # a tree that this script made
    out = done.stdout.splitlines()
    last = re.sub(r"=+", "", out[-1]).strip()
    failed = [x[7:200] for x in out if x.startswith("FAILED ")]
    ok = done.returncode == 0 if name == "control" else bool(failed) and " error" not in last
    return "\n".join([f"{'ok ' if ok else 'BAD'} {name} [{tests if name == 'control' else file}] | {last}", *(f"      {x}" for x in failed)])


with ThreadPoolExecutor(4) as pool:
    print(*pool.map(one, enumerate(CASES)), sep="\n")
