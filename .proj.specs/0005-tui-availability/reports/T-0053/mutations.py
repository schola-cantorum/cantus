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
C, A, F = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/_framing.py"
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
    ("a TLS error is not caught", "9", [(C, "except (httpx.HTTPError, ssl.SSLError) as exc:", "except httpx.HTTPError as exc:")], [CLIENT]),
    ("only failed connections are caught", "10", [(C, "except (httpx.HTTPError, ssl.SSLError) as exc:", "except (httpx.ConnectError, ssl.SSLError) as exc:")], [CLIENT]),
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
    ("no look at spaces", "21", [(F, "if self._costly(framing) or _SPACES.search(framing, max(0, self._looked - _TOO_MANY)):", "if self._costly(framing):")], [CLIENT]),
    ("each piece is looked at alone", "21", [(F, "max(0, self._looked - _TOO_MANY)", "self._looked")], [CLIENT]),
    ("line ends are no spaces", "21", [(F, 'rb"\\s{%d}"', 'rb"[ \\t]{%d}"')], [CLIENT]),
    ("80 spaces are too many", "21", [(F, "_TOO_MANY = 100\n", "_TOO_MANY = 80\n")], [CLIENT]),
    ("lines of chunks are not looked at", "21", [(F, "elif self._part == \"head\" and _CHUNKED.search(framing):", "elif False:")], [CLIENT]),
    ("only the first chunk is", "21", [(F, '                self._chunk = length + len(b"\\r\\n")\n', '                self._part = "rest"\n')], [CLIENT]),
    ("what follows the last chunk is not", "21", [(F, '"rest" if length is None else "trailer"', '"rest"')], [CLIENT]),
    ("a 100 is the last answer", "21", [(F, "elif self._part == \"head\" and _INTERIM.match(framing):", "elif False:")], [CLIENT]),
    ("bodies are looked at as well", "21", [(F, "        while self._part != \"rest\" and self._data:", "        if _SPACES.search(data):\n            raise httpcore.RemoteProtocolError(\"x\")\n        while self._part != \"rest\" and self._data:")], [CLIENT]),
    ("the line of a chunk may have any length", "21", [(F, "return len(framing) > _LONGEST_CHUNK_LINE", "return False")], [CLIENT]),
    ("1000 spaces are too few", "21", [(F, "_TOO_MANY = 100\n", "_TOO_MANY = 1000\n")], [CLIENT]),
    ("a chunk's line may have 4097 bytes", "21", [(F, "_LONGEST_CHUNK_LINE = 4096", "_LONGEST_CHUNK_LINE = 4097")], [CLIENT]),
    ("the client does not begin anew", "21", [(C, "                framing.restart()\n", "                pass\n")], [CLIENT]),
    ("a status line may have any length", "24", [(F, "costly = end > _LONGEST_STATUS_LINE", "costly = False")], [CLIENT]),
    ("a header may have any number of spaces", "24", [(F, " > _MOST_SPACES", " > 10**9")], [CLIENT]),
    ("one space more in a header", "24", [(F, "_MOST_SPACES = 4096", "_MOST_SPACES = 4097")], [CLIENT]),
    ("a status line of 24,000", "24", [(F, "_LONGEST_STATUS_LINE = 4096", "_LONGEST_STATUS_LINE = 24_000")], [CLIENT]),
    ("one character more in a status line", "24", [(F, "_LONGEST_STATUS_LINE = 4096", "_LONGEST_STATUS_LINE = 4097")], [CLIENT]),
    ("tabs do not count", "24", [(F, ' + framing.count(b"\\t", begin, end)', "")], [CLIENT]),
    ("spaces do not count", "24", [(F, 'framing.count(b" ", begin, end) + ', "")], [CLIENT]),
    ("each line that continues a header is one", "24", [(F, r'rb"\n(?=[^ \t])"', r'rb"\n(?=.)"')], [CLIENT]),
    ("a line feed at the end of a piece is a line's end", "24", [(F, r'rb"\n(?=[^ \t])"', r'rb"\n(?![ \t])"')], [CLIENT]),
    ("a header begins with each piece", "24", [(F, "            self._line = begin\n", "            self._line = end\n")], [CLIENT]),
    ("a line feed at the end of a piece is forgotten", "24", [(F, "finditer(framing, max(0, self._looked - 1))", "finditer(framing, self._looked)")], [CLIENT]),
    ("all headers count together", "24", [(F, "zip([self._line, *ends], [*ends, len(framing)])", "zip([self._line], [len(framing)])")], [CLIENT]),
    ("a head may have any number of lines", "26", [(F, "if self._lines >= _MOST_LINES:", "if False:")], [CLIENT]),
    ("3000 lines are too many", "26", [(F, "_MOST_LINES = 4096", "_MOST_LINES = 3000")], [CLIENT]),
    ("8192 lines", "26", [(F, "_MOST_LINES = 4096", "_MOST_LINES = 8192")], [CLIENT]),
    ("the lines of each piece count for themselves", "26", [(F, "self._lines += len(ends)", "self._lines = len(ends)")], [CLIENT]),
    ("the lines of all heads count together", "26", [(F, "self._looked = self._line = self._lines = 0\n", "self._looked = self._line = 0\n")], [CLIENT]),
    ("a trailer has no limit", "24", [(F, '        if self._part == "chunk line":\n            return len(framing)', '        if self._part == "trailer":\n            return False\n        if self._part == "chunk line":\n            return len(framing)')], [CLIENT]),
    ("a line feed ends the line of a chunk", "21", [(F, "return len(framing) > _LONGEST_CHUNK_LINE", 'return framing.find(b"\\n") < 0 and len(framing) > _LONGEST_CHUNK_LINE')], [CLIENT]),
    ("only lowercase announces chunks", "21", [(F, "re.IGNORECASE | re.MULTILINE", "re.MULTILINE")], [CLIENT]),
    ("a head ends with both characters only", "21", [(F, r'rb"\n\r?\n"', r'rb"\r\n\r\n"')], [CLIENT]),
    ("a chunk line ends with a line feed", "21", [(F, r'self._data.find(b"\r\n", max(0, self._looked - 1))', r'self._data.find(b"\n", max(0, self._looked - 1)) - 1'), (F, "None if at < 0 else at + 2", "None if at < -1 else at + 2")], [CLIENT]),
    ("a connection that nobody looks at is used", "25", [(C, "if framing is None or (request.url.scheme == b\"https\" and not tls):", "if framing is None:\n                    framing = Framing()\n                if False:")], [CLIENT]),
    ("TLS that nobody looks at is used", "25", [(C, " or (request.url.scheme == b\"https\" and not tls)", "")], [CLIENT]),
    ("the TLS to a proxy stands for the one behind it", "25", [(C, "                tls = False  # behind", "                pass  # behind")], [CLIENT]),
    ("a CONNECT needs no look", "25", [(C, 'request.url.scheme == b"https" and not tls', 'request.url.scheme == b"https" and request.method != b"CONNECT" and not tls')], [CLIENT]),
    ("4097 lines", "26", [(F, "_MOST_LINES = 4096", "_MOST_LINES = 4097")], [CLIENT]),
    ("an answer that nobody looked at is taken", "25", [(C, 'if "network_stream" in resp.extensions and not (framing and framing.seen):', "if False:")], [CLIENT]),
    ("a check that saw nothing will do", "25", [(C, "not (framing and framing.seen)", "not framing")], [CLIENT]),
    ("a stream that cannot be looked at ends the app", "25", [(C, "except (AttributeError, TypeError) as exc:", "except ZeroDivisionError as exc:")], [CLIENT]),
    ("a new answer keeps the count of lines", "24", [(F, "        self._lines = 0  # how many", "        self._lines = getattr(self, \"_lines\", 0)  # how many")], [CLIENT]),
    ("a new answer keeps the line", "24", [(F, "        self._line = 0  # where its", "        self._line = getattr(self, \"_line\", 0)  # where its")], [CLIENT]),
    ("a new answer keeps what was looked at", "24", [(F, "        self._looked = 0  # how much", "        self._looked = getattr(self, \"_looked\", 0)  # how much")], [CLIENT]),
    ("a new answer keeps the old data", "24", [(F, "        self._data = bytearray()  # of", "        self._data = getattr(self, \"_data\", bytearray())  # of")], [CLIENT]),
    ("a new answer keeps the rest of a chunk", "24", [(F, "        self._chunk = 0  # what", "        self._chunk = getattr(self, \"_chunk\", 0)  # what")], [CLIENT]),
    ("a new answer counts as seen", "25", [(F, "        self.seen = False  # whether", "        self.seen = getattr(self, \"seen\", False)  # whether")], [CLIENT]),
    ("looked for after the request", "25", [(C, 'elif name.endswith("send_request_headers.started"):', 'elif name.endswith("send_request_headers.complete"):')], [CLIENT]),
    ("a similar header announces chunks", "21", [(F, 'rb"^transfer-encoding:"', 'rb"transfer-encoding"')], [CLIENT]),
    ("a new answer goes on with the old", "21", [(F, "        self._part = \"head\"  # then", "        self._part = getattr(self, \"_part\", \"head\")  # then")], [CLIENT]),
    ("not over TLS", "21", [(C, 'framing, tls = _looked_at(info["return_value"]), True', "tls = True")], [CLIENT]),
    ("not before TLS", "21", [(C, "                framing = _looked_at(stream)", "                pass")], [CLIENT]),
    ("HTTP/2 is taken", "22", [(C, '                refuse_http_2(info["return_value"])\n', "")], [CLIENT]),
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
