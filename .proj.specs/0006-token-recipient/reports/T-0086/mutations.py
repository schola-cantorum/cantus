"""T-0086: each change to the product must make the named test fail, with the named message, and the same test passes
without the change. Run from the repository root, on copies in a temporary folder.

usage: .venv/bin/python <this file> [row or word ...] > mutations.txt
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version

ROOT = pathlib.Path.cwd()
CLIENT = "cantus/tui/client.py"
SERVER, RULE, KEPT = "tests/tui/test_which_server.py", "tests/tui/test_this_machine.py", "tests/tui/test_token_kept.py"
PAGE, OLD, PLACES = "tests/docs/test_tui_page.py", "tests/tui/test_no_secret.py", "tests/tui/test_client_answers.py"
DIRECT = "trust_env=trust_env and not self._direct,"
ODD = "decided = not refused"
LATE = "decided = anyio.current_time() >= scope.deadline"
SENT = "_guard_sending(stream, lambda: self._first_only)"
MADE = "                self._first_only = self._first_only or asked == _FIRST\n"
SEND = "                            answer = await http.send(request, stream=True)\n"
EACH = "                    for asked in (_FIRST, _OTHER) if self._localhost else (\"\",):\n"
MUTATIONS = [  # row, what, file, old, new, test file, test, what the failure has to say, more changes
    ("1", "proxy settings are asked for at a request", CLIENT, DIRECT, "trust_env=trust_env and (not self._direct or hasattr(self, '_made')),", SERVER, "past_the_proxy", "FetchResult", (CLIENT, "    def _load_certificates(self)", "    async def __aenter__(self) -> Any:\n        return self\n\n    def _load_certificates(self)"), (CLIENT, "        if self._closed:\n            return FetchResult(ok=False, error=_CLOSED)\n        scope", "        self._made = True\n        if self._closed:\n            return FetchResult(ok=False, error=_CLOSED)\n        scope")),
    ("2", "the system is asked, and its answer not used", CLIENT, "        return httpx.AsyncClient(\n", "        __import__('httpx')._utils.getproxies()\n        return httpx.AsyncClient(\n", SERVER, "system_is_not_asked", "== (0, 0)"),
    ("3", "a broken setting stops the client when it is made", CLIENT, DIRECT, "trust_env=trust_env and (not self._direct or not self._running),", SERVER, "cannot_be_used and before", "proxy settings cannot be used"),
    ("4", "no proxy setting is asked for at all", CLIENT, DIRECT, "trust_env=False,", PLACES, "proxy_that_refuses", "ProxyError"),
    ("4", "the same, for a setting that cannot be used", CLIENT, DIRECT, "trust_env=False,", OLD, "a_proxy_that_cannot_be_used and HTTP_PROXY and abc and none", "DID NOT RAISE"),
    ("5, 17", "the name is left to the library", CLIENT, 'self._localhost = web and url.host == "localhost"', "self._localhost = False", SERVER, "only_127_0_0_1", "::1"),
    ("17", "the same, for the resolver", CLIENT, 'self._localhost = web and url.host == "localhost"', "self._localhost = False", SERVER, "resolver_is_not_asked", "assert"),
    ("6", "after [::1] it stays the first", CLIENT, EACH, "                    for asked in getattr(self, '_order', (_FIRST, _OTHER)) if self._localhost else (\"\",):\n                        self._order = (asked, _FIRST) if asked == _OTHER else (_FIRST, _OTHER)\n", SERVER, "after_a_refusal_the_other", "assert"),
    ("7", "only a connection sets the flag", CLIENT, ODD, "decided = False", SERVER, "after_anything_but and (socket or odd)", "assert"),
    ("7", "only an `OSError` sets it", CLIENT, ODD, "decided = not refused and isinstance(failed, httpcore.ConnectError)", SERVER, "after_anything_but and odd", "assert"),
    ("7", "a refusal that the caller is handling counts", CLIENT, "        exc = exc.__cause__\n", "        exc = exc.__cause__ or exc.__context__\n", SERVER, "caller_is_handling", "assert"),
    ("7", "a connection does not set it", CLIENT, MADE, "", SERVER, "after_anything_but and answers", "assert"),
    ("8", "[::1] is asked after any failure to connect", CLIENT, "if asked != _FIRST or self._first_only or not refused:", "if asked != _FIRST or stream is not None:", SERVER, "after_anything_but and socket", "assert"),
    ("9", "a deadline decides nothing", CLIENT, LATE, "decided = False", SERVER, "deadline_at_the_first", "ConnectError"),
    ("9", "a deadline at [::1] decides too", CLIENT, 'name.endswith("connect_tcp.failed") and asked == _FIRST:', 'name.endswith("connect_tcp.failed"):', SERVER, "deadline_at_the_other", "status=200"),
    ("9", "the second attempt has a deadline of its own", CLIENT, SEND, "                            scope.deadline = anyio.current_time() + self._timeout\n" + SEND, SERVER, "deadline_at_the_other", "ConnectTimeout"),
    ("10", "every end without a connection sets the flag", CLIENT, LATE, "decided = True", SERVER, "cancelled_decides_nothing", "status=200"),
    ("10", "a cancellation after the deadline counts as one", CLIENT, "                scope.deadline = math.inf ", "                pass ", SERVER, "cancelled_decides_nothing and after", "status=200"),
    ("10", "a cancellation takes the deadline away", CLIENT, "            if not scope.cancel_called:\n", "            if True:\n", SERVER, "caller_cancels_just_then", "assert"),
    ("22", "the line on proxies without its versions", "docs/site/tui.md", "; in version 0.7.2 it does |", " |", PAGE, "no_proxy and not zh", "the proxy settings"),
    ("11", "nobody looks", CLIENT, SENT, "pass", SERVER, "nothing_more_is_sent or with_tls", "not_sent"),
    ("11", "one look, before the head is handed over", CLIENT, SENT, "pass", SERVER, "with_tls and (before or after)", "not_sent", (CLIENT, "                framing.restart()\n", "                framing.restart()\n                if asked == _OTHER and self._first_only:\n                    raise httpcore.ConnectError('127.0.0.1 did not refuse another request, so [::1] gets nothing more')\n")),
    ("11", "the flag is set when the other request has succeeded", CLIENT, MADE, "", SERVER, "nothing_more_is_sent and connected", "not_sent", (CLIENT, "                        status, body = resp.status_code, await _body(resp)\n", "                        status, body = resp.status_code, await _body(resp)\n                        self._first_only = self._first_only or asked == _FIRST\n")),
    ("12", "the flag belongs to the class", CLIENT, MADE, MADE.replace("self._first_only =", "type(self)._first_only ="), SERVER, "one_client_reached", "assert", (CLIENT, "        self._first_only = False\n", "        type(self)._first_only = False\n")),
    ("13", "a failure at [::1] sets the flag", CLIENT, SEND, "                            self._first_only = self._first_only or asked == _OTHER\n" + SEND, SERVER, "failure_at_the_other", "assert"),
    ("14", "an exception of the second attempt gets out", CLIENT, "                        except httpx.ConnectError:\n", "                        except httpx.ConnectError:\n                            if asked == _OTHER:\n                                raise RuntimeError('out') from None\n", SERVER, "neither_address", "RuntimeError"),
    ("15", "TLS asks for the address", CLIENT, '                            request.extensions["sni_hostname"] = "localhost"\n', "", SERVER, "certificate_has_to_be", "assert"),
    ("16", "the address stands in `Host`", CLIENT, "                            request.url = request.url.copy_with(host=asked)\n", "                            request.url = request.url.copy_with(host=asked)\n                            request.headers['Host'] = request.url.netloc.decode()\n", SERVER, "one_of_0_7_2 or usual_port", "localhost"),
    ("18", "a name that begins like the address", CLIENT, 'if host == "localhost":', 'if host == "localhost" or host.startswith("127."):', RULE, "rule_for_this_computer", "is False"),
    ("18", "brackets of a mapped address", CLIENT, "    return \"%\" not in host and (getattr(address, \"ipv4_mapped\", None) or address).is_loopback", "    return address.version == 4 and address.is_loopback", SERVER, "written_oddly", "assert"),
    ("19", "a mapped address is another computer", CLIENT, "(getattr(address, \"ipv4_mapped\", None) or address).is_loopback", "getattr(address, \"ipv4_mapped\", None) is None and address.is_loopback", RULE, "rule_of_cantus_serve", "::ffff:127.0.0.1"),
    ("19", "a zone is not looked at", CLIENT, "    return \"%\" not in host and ", "    return ", RULE, "rule_for_this_computer", "is False"),
    ("21", "only the request is stopped, and the setting read", CLIENT, "self._direct = self._nowhere or (web and", "self._direct = (web and", SERVER, "no_host", "assert", (CLIENT, "        if self._nowhere:\n            return FetchResult(ok=False, error=\"ConnectError: the URL has no host\")\n        try:\n            http = self._http()\n", "        try:\n            http = self._http()\n            if self._nowhere:\n                return FetchResult(ok=False, error=\"ConnectError: the URL has no host\")\n")),
    ("22", "a page has the old advice", "docs/site/quickstart-desktop.md", "If your computer uses a proxy and you have version 0.7.2 or older, set", "If your computer uses a proxy, set", PAGE, "no_proxy and site and quickstart", "assert"),
    ("22", "one more sentence without a version", "docs/site/tui.md", "whatever the proxy settings say, and you need not set anything.", "whatever the proxy settings say, and you need not set anything. Always set `NO_PROXY`.", PAGE, "no_proxy and not zh", "Always set"),
    ("21", "no host counts without a token too", CLIENT, "self._nowhere = web and not url.host and bool(self._credential.headers())", "self._nowhere = web and not url.host", SERVER, "no_token_and_no_host", "assert"),
    ("21", "the rule is for every scheme", CLIENT, 'web = url.scheme in ("http", "https")', "web = True", SERVER, "another_scheme", "DID NOT RAISE"),
    ("24", "a refresh sends nothing", "cantus/tui/app.py", "        kept = _Kept(await self._client.snapshot())\n", "        return\n        kept = _Kept(await self._client.snapshot())\n", KEPT, "starts_to_run and bearer", "not over within"),
]


def tried(changes, file, wanted):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        for name in ("cantus", "tests", *(("docs", "scripts") if file == PAGE else ())):
            shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("pyproject.toml", "CHANGELOG.md", "README.md", "llms.txt"):
            shutil.copy(ROOT / name, root / name)
        test = root / file  # a program that does not end is waited for, but not for a minute
        test.write_text(test.read_text(encoding="utf-8").replace("@limited", "@__import__('functools').partial(limited, seconds=8)").replace("seconds=60", "seconds=20"), encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)  # tests/docs asks Git for changes
        for path, old, new in changes:
            text = (root / path).read_text(encoding="utf-8")
            if text.count(old) != 1:
                return f"NOT TRIED: {text.count(old)} places for {old[:50]!r}", ""
            (root / path).write_text(text.replace(old, new), encoding="utf-8")
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", file, "-k", wanted],
            cwd=root, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": folder, "PYTHONPATH": folder},
        )  # fmt: skip
        summary = re.findall(r"=+ (.*?) in [\d.]+s", done.stdout) or [done.stdout[-300:] + done.stderr[-300:]]
        said = done.stdout.replace(str(ROOT), ".").replace(str(root.resolve()), "copy").replace(str(root), "copy")
        return summary[-1], said


def mutate(one):
    row, what, path, old, new, file, wanted, message, *more = one
    summary, output = tried([(path, old, new), *more], file, wanted)
    lines = [line for line in output.splitlines() if line.startswith((">", "E ", "not over"))]
    seen = next((line for line in lines if message in line), None)
    verdict = "SURVIVED" if "failed" not in summary else "caught" if seen else "OTHER REASON"
    return verdict, row, what, summary, seen or "\n".join(lines[:12])


if __name__ == "__main__":
    words = sys.argv[1:] or [""]
    chosen = [one for one in MUTATIONS if any(word in one[1] or word == one[0] for word in words)]
    pairs = list(dict.fromkeys((one[5], one[6]) for one in chosen))
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(mutate, chosen))
        controls = list(pool.map(lambda pair: tried([], *pair)[0], pairs))
    commit = subprocess.run(["git", "describe", "--always", "--dirty", "--abbrev=9"], capture_output=True, text=True).stdout.strip()
    print(f"commit {commit}, {sys.platform}, Python {sys.version.split()[0]}, textual {version('textual')}, rich {version('rich')}\n")
    for verdict, row, what, summary, seen in results:
        print(f"{verdict:12} row {row:10} {what} ({summary})\n{'':13}{' '.join(seen.split())[:170]}")
    print("\nThe same tests without a change:")
    for (file, wanted), summary in zip(pairs, controls, strict=True):
        print(f"control      {file} -k {wanted!r} ({summary})")
    print(f"\n{sum(r[0] == 'caught' for r in results)} of {len(results)} caught, {sum('failed' not in c and 'passed' in c for c in controls)} of {len(controls)} controls pass")
