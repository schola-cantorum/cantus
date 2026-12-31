"""T-0087: each change to the product must make the named test fail, with the named message, and the same test passes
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
CLIENT, APP, INIT, CLI = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/__init__.py", "cantus/cli.py"
NEW, RULE, CRASH = "tests/tui/test_no_token_over_http.py", "tests/tui/test_this_machine.py", "tests/tui/test_crash.py"
PAGE, OLD, OPTION = "tests/docs/test_tui_page.py", "tests/tui/test_no_secret.py", "tests/tui/test_cli_tui.py"
RUNS = "tests/tui/test_client.py"
EN, ZH = "docs/site/tui.md", "docs/site/zh-tw/tui.md"
SCHEME = "            (lambda: _raise_if(_SCHEME in objections), (ValueError,), _SCHEME),\n"
LOGIN = "            (lambda: _raise_if(_LOGIN in objections), (ValueError,), _LOGIN),\n"
PLAIN = "            (lambda: _raise_if(_PLAIN in objections and not allow_token_over_http), (ValueError,), _PLAIN),\n"
URL = "            (lambda: objections.update(self._try_url()), (httpx.InvalidURL, ValueError), _NO_URL),\n"
PROXY = "            (self._http, (httpx.InvalidURL, ValueError, ImportError), _NO_PROXY),  # the URL was good\n"
MODE = '        if auth_mode not in ("none", *_TOKENS):\n            raise ValueError(_NO_MODE)\n'
BOOL = "        if not isinstance(allow_token_over_http, bool):\n            raise ValueError(_NO_BOOL)\n"
TIMEOUT = '            raise ValueError("timeout has to be a finite number of seconds above 0")\n'
NONE = "        if not self._credential.headers():\n            return set()\n"
HTTP = '_PLAIN: url.scheme == "http" and not self._direct'
LOCAL = '    if host == "localhost":\n'
HANDED = "auth_mode=auth_mode, allow_token_over_http=allow_token_over_http)"
MUTATIONS = [  # row, what, file, old, new, test file, test, what the failure has to say, more changes
    ("1", "a host that begins like the address is this computer", CLIENT, LOCAL, '    if host == "localhost" or host.startswith("127."):\n', NEW, "does_not_go_over_http", "FetchResult"),
    ("1, 11", "the check comes after the proxy settings", CLIENT, PLAIN + PROXY, PROXY + PLAIN, NEW, "does_not_go_over_http or mistakes", "the proxy settings cannot be used"),
    ("2", "the permission is for an address and no name", CLIENT, PLAIN, PLAIN.replace("not allow_token_over_http", "(not allow_token_over_http or 'invalid' in self._base_url)"), NEW, "with_the_permission", "a token is not sent"),
    ("2", "the permission is for `bearer` only", CLIENT, PLAIN, PLAIN.replace("not allow_token_over_http", "not (allow_token_over_http and auth_mode == 'bearer')"), NEW, "with_the_permission", "a token is not sent"),
    ("3", "the mode is looked at and not the token", CLIENT, NONE, '        if self._auth_mode == "none":\n            return set()\n', NEW, "without_a_token_nothing", "a token is not sent"),
    ("4", "only 127.0.0.1 is this computer", CLIENT, HTTP, '_PLAIN: url.scheme == "http" and url.host != "127.0.0.1"', NEW, "this_computer_needs", "a token is not sent"),
    ("4", "the permission brings the proxy back for this computer", CLIENT, "trust_env=trust_env and not self._direct,", "trust_env=trust_env and (not self._direct or self._allowed),", NEW, "this_computer_needs", "== (1, [], [], 0)", (CLIENT, "        self._timeout = timeout\n", "        self._timeout = timeout\n        self._allowed = allow_token_over_http\n")),
    ("4", "`https` needs the permission too", CLIENT, HTTP, "_PLAIN: not self._direct", NEW, "https_needs", "a token is not sent"),
    ("4", "the proxy gets the headers of the client", CLIENT, "            trust_env=trust_env and not self._direct,\n", "            trust_env=False,\n            proxy=httpx.Proxy(os.environ['HTTPS_PROXY'], headers=self._credential.headers()) if 'HTTPS_PROXY' in os.environ else None,\n", NEW, "https_needs", "CONNECT"),
    ("5", "`ws` and `wss` are let through", CLIENT, "_SCHEME: not web", '_SCHEME: url.scheme not in ("http", "https", "ws", "wss")', NEW, "needs_http_or_https or another_scheme", "url has to begin"),
    ("6", "SCHEME without a token", CLIENT, NONE, NONE.replace("return set()", "return set() if web else {_SCHEME}"), NEW, "any_scheme_makes", "url has to begin"),
    ("7", "an empty host is another computer", CLIENT, HTTP, '_PLAIN: url.scheme == "http" and not _is_this_machine(url.host)', NEW, "without_a_host", "a token is not sent"),
    ("7", "the same, for the command", CLIENT, HTTP, '_PLAIN: url.scheme == "http" and not _is_this_machine(url.host)', CRASH, "one_slash", "a token is not sent"),
    ("8", "only a password counts as a login", CLIENT, "bool(url.username or url.password)", "bool(url.password)", NEW, "login_beside", "url holds"),
    ("9", "LOGIN beside an API key too", CLIENT, 'login = self._auth_mode == "bearer" and bool(', "login = bool(", NEW, "sent_of_a_login", "url holds"),
    ("10", "whatever counts as true is a yes", CLIENT, "if not isinstance(allow_token_over_http, bool):", "if allow_token_over_http not in (True, False, 'False', '', None):", NEW, "true_or_false", "allow_token_over_http has to be"),
    ("10", "the mode in any case of letters", CLIENT, "if auth_mode not in (", "if str(auth_mode).lower() not in (", NEW, "unknown_mode", "auth_mode has to be"),
    ("10", "only a plain `str` is a mode", CLIENT, "if auth_mode not in (", "if type(auth_mode) is not str or auth_mode not in (", RULE, "modes_of_cantus_serve", "auth_mode has to be"),
    ("11", "BOOL before MODE", CLIENT, MODE + BOOL, BOOL + MODE, NEW, "mistakes", "allow_token_over_http has to be"),
    ("11", "`timeout` before BOOL", CLIENT, BOOL, "", NEW, "mistakes", "timeout has to be", (CLIENT, TIMEOUT, TIMEOUT + BOOL)),
    ("11", "SCHEME before the URL", CLIENT, URL + SCHEME, SCHEME + URL, NEW, "mistakes", "url holds"),
    ("11", "LOGIN before SCHEME", CLIENT, SCHEME + LOGIN, LOGIN + SCHEME, NEW, "mistakes", "url holds"),
    ("11", "PLAIN before LOGIN", CLIENT, LOGIN + PLAIN, PLAIN + LOGIN, NEW, "mistakes", "a token is not sent"),
    ("11", "`run_tui` looks at the interval first", INIT, "    client: IntrospectionClient | None = None\n", "    _check_interval(poll_interval)\n    client: IntrospectionClient | None = None\n", NEW, "keeps_its_place", "poll_interval has to be"),
    ("12", "PLAIN is not known as a reason", CLIENT, "_LOGIN, _PLAIN, *", "_LOGIN, *", CRASH, "one_line and plain", "cantus tui"),
    ("12", "MODE is not known as a reason", CLIENT, "frozenset({_NO_MODE, ", "frozenset({", CRASH, "one_line and mode", "cantus tui"),
    ("12", "the option is not named in SCHEME and LOGIN", INIT, 'reason.startswith("url ")', 'reason.startswith("url is ")', CRASH, "one_line and (scheme or login)", "--url"),
    ("13", "the app does not hand it on", APP, ", allow_token_over_http=self._allow_token_over_http", "", NEW, "entry_point and CantusTUI and True", "a token is not sent"),
    ("13", "`run_tui` does not", INIT, "poll_interval=poll_interval, allow_token_over_http=allow_token_over_http\n", "poll_interval=poll_interval\n", NEW, "entry_point and run_tui and True", "IndexError"),
    ("13", "nor does what runs the app", INIT, "IntrospectionClient(url, " + HANDED, "IntrospectionClient(url, auth_mode=auth_mode)", NEW, "entry_point and True", "IndexError"),
    ("13", "nor does the command", CLI, "        allow_token_over_http=args.allow_token_over_http,\n", "", NEW, "entry_point and command and True", "IndexError"),
    ("13", "an app with a client looks at the mode", APP, "        _check_interval(poll_interval)\n        super()", "        _check_interval(poll_interval)\n        if not isinstance(allow_token_over_http, bool):\n            raise ValueError\n        super()", NEW, "beside_a_client", "ValueError"),
    ("14", "a variable switches it on", CLI, '        action="store_true",\n        help=(\n            "Not needed', '        action="store_true",\n        default=bool(__import__("os").environ.get("CANTUS_TUI_ALLOW_TOKEN_OVER_HTTP")),\n        help=(\n            "Not needed', OPTION, "off_until", "[True] == [False]"),
    ("15", "redirects are followed", CLIENT, '            event_hooks={"response": [_drop_location]},\n', "            follow_redirects=True,\n", NEW, "redirect_does_not", "status=200"),
    ("15", "the id of a run goes into the URL as it is", CLIENT, 'quote(run_id, safe="").replace(".", "%2E")', "run_id", RUNS, "", "assert"),
    ("16", "the page has another text for PLAIN", EN, "because others on the way can read it; for a server", "because others can read it; for a server", PAGE, "why_the_tui and plain", "docs/site/tui.md"),
    ("16", "the command of the page lacks the option", ZH, "--auth-mode bearer --allow-token-over-http\n", "--auth-mode bearer\n", PAGE, "class_server and zh", "assert"),
    ("16", "the page does not say how to write one slash right", EN, ": write `http://127.0.0.1:8765` |", " |", PAGE, "explains_a_token and not zh", "write `http://127.0.0.1:8765`"),
    ("16", "the older warning on names lost its version", ZH, "token 就送到哪裡。從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦。", "token 就送到哪裡。", PAGE, "older_warnings and zh", "assert"),
    ("17", "`--poll-interval` has no lower bound", INIT, "_SHORTEST_INTERVAL = 0.01", "_SHORTEST_INTERVAL = -1e999", OPTION, "cannot_work", "DID NOT RAISE"),
    ("17", "`SSL_CERT_FILE` is not read", CLIENT, "httpx.create_ssl_context()", "httpx.create_ssl_context(trust_env=False)", OLD, "certificates_that_cannot", "DID NOT RAISE"),
    ("17", "a folder of certificates has to exist", CLIENT, "        self._ssl = httpx.create_ssl_context()  # shared, because it is slow\n", "        self._ssl = httpx.create_ssl_context()\n        os.listdir(os.environ.get('SSL_CERT_DIR', '.'))\n", NEW, "folder_of_certificates", "Error"),
    ("20", "a text repeats the URL", CLIENT, LOGIN, LOGIN.replace(", _LOGIN)", ", _LOGIN + self._base_url)"), OLD, "refusal_shows", "== set()"),
    ("21", "a host under `localhost` is this computer", CLIENT, LOCAL, '    if host == "localhost" or host.endswith(".localhost"):\n', RULE, "rule_for_this_computer", "is False"),
    ("the old tests", "a crash is refused in place of the failure meant", CRASH, "auth_mode=mode, poll_interval=60, allow_token_over_http=True)", "auth_mode=mode, poll_interval=60)", CRASH, "depend and sending", "LookupError at"),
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
