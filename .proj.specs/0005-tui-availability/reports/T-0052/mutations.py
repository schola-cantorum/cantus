"""The mutations of T-0052: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder> [python 3.10 with httpx 0.27]
The numbers are the rows of test-plan.md; "v" are the gaps that the independent verification of pull request 100 found.
Exit status 0 when every mutation was caught, apart from the one that only Python 3.10 can notice.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, ROOT, PY313 = pathlib.Path(sys.argv[1]), pathlib.Path.cwd(), str(pathlib.Path.cwd() / ".venv/bin/python")
PY310 = sys.argv[2] if len(sys.argv) > 2 else None
C, A, P = "cantus/tui/client.py", "cantus/tui/app.py", "pyproject.toml"
DEADLINE, CLIENT = "tests/tui/test_client_deadline.py", "tests/tui/test_client.py"
CONNECTED = 'connected = info["request"].method != b"CONNECT"  # that one is the proxy\'s'
FAILED = 'return FetchResult(ok=False, error=escape(f"{type(exc).__name__}: {exc}"))'
WAITS = "            await asyncio.wait({task})\n        except asyncio.CancelledError:"
NO_TASK = [(C, "        task = asyncio.create_task(", "        return await self._fetch(path, scope)\n        task = asyncio.create_task(")]

# name, row, [(file, old, new)], tests, expression for -k
MUTATIONS = [
    ("none (control)", "-", [], [DEADLINE, CLIENT], ""),
    ("the late answer keeps a status", "3", [(C, "error=TIMED_OUT)", "error=TIMED_OUT, status=404)")], [DEADLINE], ""),
    ("half the deadline", "4", [(C, "+ self._timeout)", "+ self._timeout / 2)")], [DEADLINE], "whole_in_time"),
    ("default of 10 s", "5", [(C, "timeout: float = 5.0", "timeout: float = 10.0")], [DEADLINE], "five_seconds"),
    ("httpx's own 5 s left on", "5", [(C, "            timeout=None,\n", "")], [DEADLINE], "five_seconds"),
    ("CONNECT counts as connected", "7", [(C, CONNECTED, "connected = True")], [DEADLINE], ""),
    ("always timed out", "8", [(C, "if resp is None and connected:", "if resp is None:")], [DEADLINE], ""),
    ("proxy variables ignored", "8", [(C, "timeout=None,", "timeout=None, trust_env=False,")], [DEADLINE], "handshake_that"),
    ("every library error is a timeout", "9", [(C, FAILED, "return FetchResult(ok=False, error=TIMED_OUT)")], [DEADLINE], ""),
    ("a library error carries a status", "9", [(C, FAILED, FAILED[:-1] + ", status=200)")], [DEADLINE], ""),
    ("never timed out", "10", [(C, "if resp is None and connected:", "if False:")], [DEADLINE], "silent_later"),
    ("one HTTP client for all requests", "11", [
        (C, "                async with http as client:\n                    resp = await client.get(",
         "                self._one = getattr(self, '_one', None) or http\n                if True:\n"
         "                    resp = await self._one.get("),
    ], [DEADLINE], "unfinished"),
    ('"connected" kept on the client', "12", [
        (C, "        connected = False\n", "        self._c = getattr(self, '_c', False)\n"),
        (C, "nonlocal connected, stream", "nonlocal stream"),
        (C, "connected = info", "self._c = self._c or info"),
        (C, "resp is None and connected", "resp is None and self._c"),
    ], [DEADLINE], "two_requests"),
    ("the cancellation is caught", "13", [
        (C, "await asyncio.wait({task})\n            raise\n",
         "await asyncio.wait({task})\n            return FetchResult(ok=False, error=TIMED_OUT)\n"),
    ], [DEADLINE], "cancelling_closes"),
    ("the stream is not closed", "13", [(C, "await stream.aclose()", "pass")], [DEADLINE], "cancelling_closes"),
    ("no task of its own", "14", NO_TASK, [DEADLINE], "at_the_deadline"),
    ("aclose cancels nothing", "15", [(C, "            scope.cancel()\n        if self", "            pass\n        if self")], [DEADLINE], ""),
    ("requests allowed after aclose", "15", [(C, "        if self._closed:\n            return", "        if False:\n            return")], [DEADLINE], "closing"),
    ("certificates are not checked", "v1", [(C, "verify=self._ssl", "verify=False")], [DEADLINE], ""),
    ("a sent request goes on after its deadline", "v2", [
        (C, WAITS, WAITS.replace("{task})", "{task}, timeout=self._timeout)\n            if not task.done():\n"
                                 "                return FetchResult(ok=False, error=TIMED_OUT)", 1)),
        (C, "anyio.CancelScope(deadline=anyio.current_time() + self._timeout)", "anyio.CancelScope()"),
    ], [DEADLINE], "ended_by_itself"),
    ("aclose ends one request only", "v3", [(C, "in self._running.values()", "in list(self._running.values())[:1]")], [DEADLINE], ""),
    ("the app passes 50 s", "v4", [(A, "auth_mode=self._auth_mode)", "auth_mode=self._auth_mode, timeout=50.0)")], ["tests/tui/test_app.py"], ""),
    ('another text than "client closed"', "v5", [(C, '"client closed"', '"timed out"')], [DEADLINE], ""),
    ("aclose reports a timeout", "v5", [(C, "if resp is None and self._closed:", "if False:")], [DEADLINE], ""),
    ("aclose does not wait", "v5", [(C, "        if self._running:\n", "        if False:\n")], [DEADLINE], ""),
    ("aclose waits up to 5 s", "v5", [(C, "_CLOSING_LIMIT = 0.5", "_CLOSING_LIMIT = 5.0")], [DEADLINE], ""),
    ("the connection of an answer is kept", "v5", [
        (C, "async with http as client:\n                    resp = await client.get(", "if True:\n                    resp = await http.get("),
        (C, "if stream is not None:", "if stream is not None and resp is None:"),
    ], [DEADLINE], ""),
    ("ended requests are remembered", "v5", [(C, "        task.add_done_callback(self._running.pop)\n", "")], [DEADLINE], ""),
    ("httpcore not declared", "v5", [(P, '    "httpcore>=1.0.9,<2",\n', "")], ["tests/tui/test_tui_extra.py"], ""),
    ("anyio from 4.0", "v5", [(P, "anyio>=4.16,<5", "anyio>=4,<5")], ["tests/tui/test_tui_extra.py"], ""),
]
RUNS = [(m, PY313) for m in MUTATIONS] + [(m, PY310) for m in MUTATIONS if PY310 and m[1] in ("-", "14")]


def run(number):
    (name, row, edits, tests, only), python = RUNS[number]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copy(ROOT / P, copy)
    for file, old, new in edits:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [python, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", *tests, *(["-k", only] if only else [])]
    done = subprocess.run(line, cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    version = "3.10" if python != PY313 else "3.13"
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    expected = done.returncode == (0 if not edits or (row == "14" and version == "3.13") else 1)
    return expected, f"{row:3} {version} {name:42} {end}\n" + "".join(f"         {t}\n" for t in failed)


with cf.ThreadPoolExecutor(5) as pool:
    results = list(pool.map(run, range(len(RUNS))))
print("".join(text for _, text in results), end="")
print(f"{len(MUTATIONS) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
