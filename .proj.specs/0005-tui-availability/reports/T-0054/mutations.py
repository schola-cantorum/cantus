"""The mutations of T-0054: each breaks one behaviour in a copy of the checkout and runs the tests that should notice.

usage, from the repository root: .venv/bin/python <this file> <empty folder>
The numbers are the rows of test-plan.md. Exit status 0 when every mutation was caught and the control passed.
"""

import concurrent.futures as cf
import pathlib
import re
import shutil
import subprocess
import sys

WORK, ROOT = pathlib.Path(sys.argv[1]), pathlib.Path.cwd()
C, A, R, M, W, G = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/__init__.py", "cantus/cli.py", "cantus/tui/widgets.py", "docs/site/zh-tw/tui.md"
S1, S2 = "tests/tui/test_no_secret.py", "tests/tui/test_crash.py"
MADE = "    text, members = (reason, []) if reason else _described(exc, _DEPTH)\n    return _of_type(type(exc), text, members)\n"
AT_BUILD = "                with suppress(Exception):\n                    clean = _without_values(failed, reason if isinstance(failed, expected) else None)\n                del failed\n"
AT_REQUEST = "        with suppress(Exception):\n            clean = _without_values(failed, reason if isinstance(failed, ValueError) else None)\n        del failed\n"
KEPT = "            failed = exc\n        clean: Exception | None = None\n"
SENDABLE = "    if not (token.isascii() and token.isprintable() and token == stripped):"
CERTIFICATES = "(self._load_certificates, (OSError,), _NO_CERTIFICATES)"
PORTS = "if not 0 <= (url.port or 0) <= 65535:"
REFUSED = '            print(f"cantus tui: error: {flag}{reason}", file=sys.stderr)\n            return 1\n'
STATUS = "    if status:\n        raise SystemExit(status)\n"
RUNS = "    return _run_to_the_end(args.url, auth_mode=args.auth_mode, poll_interval=args.poll_interval)\n"

# name, row, [(file, old, new)], the files, the tests: -k
MUTATIONS = [
    ("none (control)", "-", [], f"{S1} {S2} tests/docs/test_tui_page.py tests/tui/test_cli_tui.py", ""),
    ("the constructor lets the first one out", "1", [(C, AT_BUILD, "                raise failed\n")], S1, "while_the_client_is_built"),
    ("a request lets the first one out", "2", [(C, AT_REQUEST, "        raise failed\n")], S1, "during_a_request"),
    ("a request lets the first one out, in the app", "5, 13", [(C, AT_REQUEST, "        raise failed\n")], S2, "without_a_secret or failing_status"),
    ("the message is copied into the text", "1, 8, 9", [(C, MADE, "    return _of_type(type(exc), reason or str(exc), [])\n")], S1, "while_the_client_is_built or step_gives or type_stays"),
    ("the message is put behind the reason, a raw slash in the password", "8, 9", [(C, MADE, "    return _of_type(type(exc), f'{reason or _described(exc, 0)[0]} ({exc})', [])\n")], S1, "login_that_makes or proxy_that"),
    ("the arguments are kept", "3", [(C, "    return _of_type(type(exc), text, members)\n", "    made = _of_type(type(exc), text, members)\n    made.args += exc.args\n    return made\n")], S1, "hangs_on or type_stays"),
    ("raised inside of except", "3", [(C, KEPT + AT_REQUEST, "            raise _without_values(exc, None)\n        clean: Exception | None = None\n        failed = None\n        del failed\n")], S1, "hangs_on or during_a_request"),
    ("raised from None inside of except", "3", [(C, KEPT + AT_REQUEST, "            raise _without_values(exc, None) from None\n        clean: Exception | None = None\n        failed = None\n        del failed\n")], S1, "hangs_on or during_a_request"),
    ("the constructor calls the replacement without a guard", "3b", [(C, AT_BUILD, AT_BUILD.replace("suppress(Exception)", "suppress()"))], S1, "replacement_that_fails"),
    ("a request calls the replacement without a guard", "3b", [(C, AT_REQUEST, AT_REQUEST.replace("suppress(Exception)", "suppress()"))], S1, "replacement_that_fails"),
    ("the constructor keeps the first one in a variable", "3b", [(C, AT_BUILD, AT_BUILD.replace("                del failed\n", ""))], S1, "while_the_client_is_built or replacement_that_fails"),
    ("a request keeps the first one in a variable", "3b", [(C, AT_REQUEST, AT_REQUEST.replace("        del failed\n", ""))], S1, "during_a_request or replacement_that_fails"),
    ("the constructor makes the replacement inside of except", "3c", [(C, "                failed = exc\n            if failed is not None:\n                clean: Exception | None = None\n" + AT_BUILD, "                failed = exc\n                clean: Exception | None = None\n" + AT_BUILD.replace("                del failed\n", "")+ "            if failed is not None:\n                del failed\n")], S1, "interrupted or replacement_that_fails"),
    ("a request makes the replacement inside of except", "3c", [(C, KEPT + AT_REQUEST, "            failed = exc\n            clean: Exception | None = None\n            with suppress(Exception):\n                clean = _without_values(failed, reason if isinstance(failed, ValueError) else None)\n        del failed\n")], S1, "interrupted or replacement_that_fails"),
    ("the reason is looked for in the first one", "3d", [(C, MADE, "    if exc.args[0] in _REASONS:\n        reason = exc.args[0]\n" + MADE)], S1, "type_stays"),
    ("always RuntimeError", "4", [(C, "    for base in cls.__mro__:\n", "    for base in ():\n")], S1, "type_stays or while_the_client"),
    ("any int is a number", "4", [(C, "if type(number) is int else", "if isinstance(number, int) else")], S1, "type_stays"),
    ("RuntimeError when the type cannot be made again", "4b", [(C, "    for base in cls.__mro__:\n", "    for base in cls.__mro__[:1]:\n")], S1, "type_stays"),
    ("a type is taken that does not show the text", "4b", [(C, "            if str(exc) in (text, repr(text)):  # a KeyError shows the ``repr``\n                return exc\n", "            return exc\n")], S1, "type_stays"),
    ("KeyError is not taken", "4", [(C, "in (text, repr(text)):", "== text:")], S1, "type_stays"),
    ("an SSLError reads as a tuple", "4, 10", [(C, "            if isinstance(exc, ssl.SSLError):\n                exc.strerror = text  # without it ``str`` shows a tuple\n", "")], S1, "tls or certificates_that"),
    ("the group is taken for any type with members", "4c", [(C, "                if str(group).startswith(text):  # any other type takes both as arguments\n                    return group\n", "                return group\n")], S1, "looks_like_a_group"),
    ("a group loses its members", "4c", [(C, "        return text, []\n    if depth == 0:", "        return text, []\n    if depth <= 3:")], S1, "group or port_that"),
    ("a group keeps the first members", "4c", [(C, "        members.append(_of_type(type(one), said, its_members))\n", "        members.append(one)\n")], S1, "group or port_that"),
    ("the text does not tell of members left out", "4c", [(C, "    if len(inside) > _MEMBERS:\n", "    if False:\n")], S1, "group"),
    ("the depth limit is not told", "4c", [(C, "        return f\"{text} [{len(inside)} not shown]\", []\n", "        return text, []\n")], S1, "group"),
    ("the login is not masked", "6", [(C, "url={_masked(self._base_url)!r}", "url={self._base_url!r}")], S1, "without_the_login or during_a_request"),
    ("the mask ends at the first @", "6", [(C, "?.*@\"", "?.*?@\"")], S1, "without_the_login"),
    ("the URL stays in the constructor's variables", "6b", [(C, "        del url\n", "")], S1, "refused_timeout or no_text"),
    ("the URL is changed before it is deleted", "6b", [(C, "        self._base_url = url\n        del url\n        self._base_url = self._base_url.rstrip(\"/\")\n", "        self._base_url = url.rstrip(\"/\")\n        del url\n")], S1, "refused_timeout or no_text"),
    ("on_mount keeps the URL in a variable", "6c", [(A, "        self._set_status()\n        self._start_refresh()\n", "        url = self._url\n        self._set_status()\n        self._start_refresh()\n"), (A, "        self.set_interval(self._poll_interval, self._tick)\n", "        self.set_interval(self._poll_interval, self._tick)\n        assert not url\n")], S2, "crash_of_the_app"),
    ("the action of a key keeps the URL in a variable", "6c", [(A, "        self._start_refresh()\n\n    def action_toggle_pause", "        url = self._url\n        self._start_refresh()\n        assert url\n\n    def action_toggle_pause")], S2, "crash_of_the_app"),
    ("the wrong scheme is repeated", "11", [(C, "        except httpx.UnsupportedProtocol:\n", "        except ZeroDivisionError:\n")], S1, "scheme"),
    ("the wrong scheme is repeated, and the first answer is a plain variable", "6c", [(C, "        except httpx.UnsupportedProtocol:\n", "        except ZeroDivisionError:\n"), (A, "        kept = _Kept(await self._client.snapshot())\n", "        snap = await self._client.snapshot()\n        kept = _Kept(snap)\n")], S2, "crash_of_the_app"),
    ("the first answer is a plain variable", "stage 7", [(A, "        kept = _Kept(await self._client.snapshot())\n", "        snap = await self._client.snapshot()\n        kept = _Kept(snap)\n")], S2, "cannot_be_printed or crash_of_the_app"),
    ("a token that is not ASCII", "7", [(C, SENDABLE, SENDABLE.replace("token.isascii() and ", ""))], S1, "token"),
    ("a token with a control character", "7", [(C, SENDABLE, SENDABLE.replace("token.isprintable() and ", ""))], S1, "token"),
    ("a token with a space at its end", "7", [(C, SENDABLE, SENDABLE.replace(" and token == stripped", ""))], S1, "token"),
    ("no leading space with bearer", "7b", [(C, 'token.rstrip() if auth_mode == "bearer" else token.strip()', "token.strip()")], S1, "printable"),
    ("one character is left out", "7b", [(C, SENDABLE, SENDABLE.replace("(token.isascii()", "('~' not in token and token.isascii()"))], S1, "printable"),
    ("both tokens are looked at", "7c", [(C, "            (lambda: _try_token(auth_mode),", "            (lambda: [_try_token(m) for m in _TOKENS],")], S1, "only_the_token"),
    ("the app looks at the token itself", "7c", [(A, "        if self._client is None:\n            self._client =", "        from cantus.tui.client import _try_token\n\n        _try_token(self._auth_mode)\n        if self._client is None:\n            self._client =")], S1, "given_a_client"),
    ("the token is not looked at again", "7d", [(C, "            _try_token(self._auth_mode)  # the environment may have changed\n", "")], S1, "no_longer"),
    ("the lower bound of a port", "8", [(C, PORTS, "if not 1 <= (url.port or 1) <= 65535 or url.port == 0:")], S1, "url_that_can"),
    ("the upper bound of a port, too low", "8", [(C, PORTS, PORTS.replace("65535", "65534"))], S1, "url_that_can"),
    ("the upper bound of a port, too high", "8", [(C, PORTS, PORTS.replace("65535", "65536"))], S1, "url_that_can"),
    ("a negative port", "8", [(C, PORTS, "if (url.port or 0) > 65535:")], S1, "url_that_can"),
    ("no request is built for the URL", "8", [(C, 'self._http(trust_env=False).build_request("GET", "/health").url', "self._http(trust_env=False).base_url")], S1, "url_that_can"),
    ("the URL is tried with the environment", "9b", [(C, "self._http(trust_env=False)", "self._http()")], S1, "blamed or proxy_that"),
    ("the reason goes by the type", "1, 9b", [(C, "reason if isinstance(failed, expected) else None", "(_NO_CERTIFICATES if isinstance(failed, OSError) else _NO_PROXY if isinstance(failed, (ImportError, ValueError, httpx.InvalidURL)) else None)")], S1, "step_gives"),
    ("a reason for anything", "1", [(C, "reason if isinstance(failed, expected) else None", "reason")], S1, "step_gives"),
    ("the text of the exception is in the result", "9c", [(C, "            return FetchResult(ok=False, error=\"ConnectError: the proxy settings cannot be used\")", "            return FetchResult(ok=False, error=f\"ConnectError: {os.environ.get('HTTP_PROXY')}\")")], S1, "no_result"),
    ("only two types mean the certificates", "10", [(C, CERTIFICATES, CERTIFICATES.replace("(OSError,)", "(FileNotFoundError, ssl.SSLError)"))], S1, "certificates_that"),
    ("the URL is in the result of a failure", "11b", [(C, "            return FetchResult(ok=False, error=escape(f\"{type(exc).__name__}: {exc}\"", "            return FetchResult(ok=False, error=escape(f\"{type(exc).__name__}: {self._base_url}\"")], S1, "no_result"),
    ("the URL is in the result of a timeout", "11b", [(C, "            return FetchResult(ok=False, error=TIMED_OUT)\n", "            return FetchResult(ok=False, error=f\"{TIMED_OUT} {self._base_url}\")\n")], S1, "no_result"),
    ("the URL is in the result of a connection that is late", "11b", [(C, "not connected within {self._timeout:g} s", "not connected to {self._base_url}")], S1, "no_result"),
    ("the Location is kept", "11b", [(C, '    resp.headers.pop("Location", None)\n', "    pass\n")], S1, "no_result"),
    ("the app begins all the same", "12", [(R, REFUSED, REFUSED.replace("            return 1\n", ""))], S2, "one_line"),
    ("a setting that cannot be used is no failure", "12", [(R, REFUSED, REFUSED.replace("return 1", "return 0"))], S2, "one_line"),
    ("run_tui lets the first failure out", "13b", [(R, "        # Nobody foresaw it.", "        raise\n        # Nobody foresaw it.")], S2, "failing_status or status_0"),
    ("the output of a crash is dropped", "13", [(R, "    app.run()\n", "    app._print_error_renderables = lambda: None\n    app.run()\n")], S2, "failing_status"),
    ("a crash is no failure", "13", [(R, "    return app.return_code or 0\n", "    return 0\n")], S2, "failing_status"),
    ("leaving is a SystemExit", "14", [(R, STATUS, "    raise SystemExit(status)\n")], S2, "status_0"),
    ("leaving is a failure", "14", [(R, "    return app.return_code or 0\n", "    return 1\n")], S2, "status_0"),
    ("main raises", "15", [(M, RUNS, "    from cantus.tui import run_tui\n\n    run_tui(args.url, auth_mode=args.auth_mode, poll_interval=args.poll_interval)\n    return 0\n")], S2, "one_line or failing_status"),
    ("main returns 0", "15", [(M, RUNS, RUNS.replace("return ", "") + "    return 0\n")], S2, "one_line or failing_status"),
    ("every SystemExit is a value", "15", [(M, "    args = parser.parse_args(argv)\n", "    try:\n        args = parser.parse_args(argv)\n    except SystemExit as exc:\n        return int(exc.code or 0)\n")], "tests/tui/test_cli_tui.py", "help or wrong"),
    ("the CLI drops the interval", "check of the PR", [(M, ", poll_interval=args.poll_interval)", ")")], "tests/tui/test_cli_tui.py", "reach_the_app"),
    ("the app does not get the interval", "check of the PR", [(R, "poll_interval=poll_interval, client=client)", "client=client)")], "tests/tui/test_cli_tui.py", "reach_the_app"),
    ("the app does not get the client", "check of the PR", [(R, "poll_interval=poll_interval, client=client)", "poll_interval=poll_interval)")], "tests/tui/test_cli_tui.py", "reach_the_app"),
    ("a page quotes another line", "17", [(G, "| `cantus tui: error: --url is not an address", "| `cantus tui: error: --url is no address")], "tests/docs/test_tui_page.py", "does_not_start"),
    ("only downward moves are counted", "20", [(W, "        if old.row != new.row and not", "        if old.row < new.row and not")], "tests/tui/test_inspector.py", "up_between"),
    ("no guard while the mouse selects", "21", [(W, "        with suppress(IndexError):\n            return super().get_selection(selection)\n        return None\n", "        return super().get_selection(selection)\n")], "tests/tui/test_inspector.py", "from_the_border"),
]

stale = [(name, old) for name, _, edits, *_ in MUTATIONS for file, old, _ in edits if (ROOT / file).read_text(encoding="utf-8").count(old) != 1]
if stale:
    sys.exit("\n".join(f"{name}: not once in the file: {old!r}" for name, old in stale))


def run(number):
    name, row, edits, files, which = MUTATIONS[number]
    tests = [*files.split(), *(["-k", which] if which else [])]
    copy = WORK / str(number)
    for part in ("cantus", "tests"):
        shutil.copytree(ROOT / part, copy / part)
    shutil.copytree(ROOT / "docs/site", copy / "docs/site", ignore=shutil.ignore_patterns("node_modules", ".vitepress"))
    shutil.copy(ROOT / "pyproject.toml", copy)
    subprocess.run(["git", "init", "-q", str(copy)], check=True)  # the tests of the pages ask git for the state of the tree
    held = copy / "tests/tui/held.py"
    held.write_text(held.read_text(encoding="utf-8").replace("seconds: float = 20", "seconds: float = 6"), encoding="utf-8")
    for file, old, new in edits:
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{name}: {text.count(old)} times {old!r}"
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
    line = [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--maxfail=3", *tests]
    done = subprocess.run(line, cwd=copy, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    failed = sorted({re.sub(r"\[.*", "", t) for t in re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, re.M)})
    reasons = sorted(set(re.findall(r"^E   ((?:Assertion|Attribute|Type|Name|Runtime)?Error\b.*|Failed: .*)", done.stdout, re.M)))[:2]
    end = done.stdout.strip().splitlines()[-1].strip("= ") if done.stdout.strip() else done.stderr[-300:]
    shutil.rmtree(copy)
    text = f"{row:9} {name:42} {end}\n" + "".join(f"          {t}\n" for t in failed) + "".join(f"            {r[:150]}\n" for r in reasons)
    return done.returncode == (1 if edits else 0), text


with cf.ThreadPoolExecutor(6) as pool:
    results = list(pool.map(run, range(len(MUTATIONS))))
print("".join(("" if ok else "NOT CAUGHT ") + text for ok, text in results), end="")
print(f"{len(MUTATIONS) - 1} mutations;", "as expected" if all(ok for ok, _ in results) else "NOT AS EXPECTED")
sys.exit(not all(ok for ok, _ in results))
