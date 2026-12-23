"""The mutations of T-0053: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder>
The numbers are the rows of test-plan.md. Exit status 0 when every mutation was caught.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, ROOT = pathlib.Path(sys.argv[1]), pathlib.Path.cwd()
C, A = "cantus/tui/client.py", "cantus/tui/app.py"
CLIENT, PANES = "tests/tui/test_client_answers.py", "tests/tui/test_failed_answers.py"
JAR = "            cookies=CookieJar(DefaultCookiePolicy(netscape=False, rfc2965=False)),\n"
HOOK = '            event_hooks={"response": [_drop_location]},\n'

# name, row, [(file, old, new)], tests
MUTATIONS = [
    ("none (control)", "-", [], [CLIENT, PANES]),
    ("one byte less", "1", [(C, "_BODY_LIMIT = 1024 * 1024", "_BODY_LIMIT = 1024 * 1024 - 1")], [CLIENT]),
    ("one byte more", "1", [(C, "_BODY_LIMIT = 1024 * 1024", "_BODY_LIMIT = 1024 * 1024 + 1")], [CLIENT]),
    ("counted after reading it all", "2", [(C, "            return TOO_LARGE\n    return bytes(body)", "            pass\n    return bytes(body) if len(body) <= _BODY_LIMIT else TOO_LARGE")], [CLIENT]),
    ("the declared length is believed", "3", [(C, "    body = bytearray()\n", '    if int(resp.headers.get("Content-Length", 0)) > _BODY_LIMIT:\n        return TOO_LARGE\n    body = bytearray()\n')], [CLIENT]),
    ("no status with the two reasons", "4, 7", [(C, "error=body, status=status)", "error=body)")], [CLIENT]),
    ("a large 404 is no trace", "4, 7", [(C, " and result.error not in (TOO_LARGE, COMPRESSED)", "")], [CLIENT]),
    ("httpx's own Accept-Encoding", "5, 13", [(C, '"Accept-Encoding": "identity", ', "")], [CLIENT]),
    ("any Content-Encoding is refused", "6", [(C, "if any(coding.lower() not in (\"\", \"identity\") for coding in codings):", "if codings:")], [CLIENT]),
    ("only gzip is refused", "7", [(C, 'coding.lower() not in ("", "identity")', 'coding.lower() == "gzip"')], [CLIENT]),
    ("only the first coding counts", "7", [(C, "for coding in codings)", "for coding in codings[:1])")], [CLIENT]),
    ("refused after the body", "7", [(C, "        return COMPRESSED\n    body = bytearray()", "        async for _ in resp.aiter_raw():\n            pass\n        return COMPRESSED\n    body = bytearray()")], [CLIENT]),
    ("Location stays", "8", [(C, HOOK, "")], [CLIENT]),
    ("redirects are followed", "8", [(C, HOOK, "            follow_redirects=True,\n")], [CLIENT]),
    ("only a 302 loses its Location", "8", [(C, '    resp.headers.pop("Location", None)', '    if resp.status_code == 302:\n        resp.headers.pop("Location", None)')], [CLIENT]),
    ("a TLS error is not caught", "9", [(C, "except (httpx.HTTPError, ssl.SSLError, ImportError) as exc:", "except (httpx.HTTPError, ImportError) as exc:")], [CLIENT]),
    ("only failed connections are caught", "10", [(C, "except (httpx.HTTPError, ssl.SSLError, ImportError) as exc:", "except (httpx.ConnectError, ssl.SSLError, ImportError) as exc:")], [CLIENT]),
    ("no deadline", "10", [(C, "anyio.CancelScope(deadline=anyio.current_time() + self._timeout)", "anyio.CancelScope()")], [CLIENT]),
    ("the default cookie jar", "11", [(C, JAR, "")], [CLIENT]),
    ("one HTTP client for all, default jar", "12", [
        (C, JAR, ""),
        (C, "async with http, http.stream(", 'http = self.__dict__.setdefault("_one", http)\n                async with http.stream('),
    ], [CLIENT]),
    ("compressed answers are unpacked", "5, 7, 13", [
        (C, '"Accept-Encoding": "identity", ', ""), (C, "        return COMPRESSED\n", "        pass\n"),
        (C, "resp.aiter_raw()", "resp.aiter_bytes()"), (C, "_BODY_LIMIT = 1024 * 1024", "_BODY_LIMIT = 10**9"),
    ], [CLIENT]),
    ("a large answer with 200 reads as invalid", "14, 15", [(A, "    if result.error == TOO_LARGE:\n", "    if result.error == TOO_LARGE and result.status != 200:\n")], [PANES]),
    ("compressed reads as a status", "14, 15", [(A, "    if result.error == COMPRESSED:\n", "    if False:\n")], [PANES]),
    ("a failed refresh empties the panes", "16", [(A, "        if snapshot is not None:\n", "        snapshot = snapshot or {}\n        if True:\n")], [PANES]),
    ("the Inspector hides the reason", "17", [(A, "in (TIMED_OUT, TOO_LARGE, COMPRESSED):", "== TIMED_OUT:")], [PANES]),
    ("no look at spaces", "21", [(C, "        if _ENDLESS_SPACES.search(tail + data):", "        if False:")], [CLIENT]),
    ("each piece is looked at alone", "21", [(C, "        tail = (tail + data)[-_SPACES:]\n", "")], [CLIENT]),
    ("line ends are no spaces", "21", [(C, 'rb":\\s{%d}"', 'rb":[ \\t]{%d}"')], [CLIENT]),
    ("spaces anywhere are refused", "21", [(C, 'rb":\\s{%d}"', 'rb"\\s{%d}"')], [CLIENT]),
    ("800 spaces are too many", "21", [(C, "_SPACES = 1000", "_SPACES = 800")], [CLIENT]),
    ("not over TLS", "21", [(C, '                _refuse_endless_spaces(info["return_value"])', "                pass")], [CLIENT]),
    ("not before TLS", "21", [(C, "                _refuse_endless_spaces(stream)", "                pass")], [CLIENT]),
    ("HTTP/2 is not caught", "22", [(C, "ssl.SSLError, ImportError)", "ssl.SSLError)")], [CLIENT]),
    ("a reason of any length", "23", [(C, '{exc}", _MESSAGE_LIMIT))', '{exc}"))')], [CLIENT]),
    ("a status changes the text of /introspection", "15", [(A, "    if result.error == TOO_LARGE:\n", '    if result.error == TOO_LARGE and (path == "/health" or result.status == 200):\n')], [PANES]),
    ("the reasons are not exported", "18", [(C, '    "TOO_LARGE",\n    "COMPRESSED",\n]', "]")], [CLIENT]),
]


def run(number):
    name, row, edits, tests = MUTATIONS[number]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copy(ROOT / "pyproject.toml", copy)
    for file, old, new in edits:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", *tests]
    done = subprocess.run(line, cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    return done.returncode == (1 if edits else 0), f"{row:9} {name:42} {end}\n" + "".join(f"          {t}\n" for t in failed)


with cf.ThreadPoolExecutor(6) as pool:
    results = list(pool.map(run, range(len(MUTATIONS))))
print("".join(text for _, text in results), end="")
print(f"{len(MUTATIONS) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
