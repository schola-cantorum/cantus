"""T-0085: each change to the product must make the named test fail, with the named message. Run from the repository root,
on copies in a temporary folder.

usage: .venv/bin/python <this file> [word] > mutations.txt        (two or three minutes)
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.cwd()
CLIENT, APP, CRASH = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/_crash.py"
KEPT, REPORT, INSIDE = "tests/tui/test_token_kept.py", "tests/tui/test_crash_report.py", "tests/tui/test_crash.py"
PAGE, BEHIND, LATE = "tests/docs/test_tui_page.py", "tests/tui/test_background.py", "tests/tui/test_client_deadline.py"
SENT = "**self._credential.headers()}"
STEP = "(self._read_token, (ValueError,), _NO_TOKEN.get(auth_mode)),"
HOLDER = "self.headers: Callable[[], dict[str, str]] = lambda: {name: value} if token else {}"
END = "App.exit(self, self.return_value, 1, made)"
IDENTITY = "if any(one is mine for mine in self.own):"
TB = "Traceback.extract(kind, error, frames, show_locals=False)"
GUARD = "        if not called_by_textual():\n            super().print(*objects, **options)\n            return\n"
MUTATIONS = [  # row, what, file, old, new, test file, test, what the failure has to say
    ("1", "the token is read at every request", CLIENT, SENT, "**_Credential(self._auth_mode).headers()}", KEPT, "each_server_gets", "assert (["),
    ("2", "a missing token is looked for later", CLIENT, SENT, "**(self._credential.headers() or _Credential(self._auth_mode).headers())}", KEPT, "without_a_token", "[None, None, None]"),
    (
        "3",
        "the check reads the variable once more",
        CLIENT,
        "        stripped = token.rstrip()",
        '        stripped = (os.environ.get(_TOKENS.get(auth_mode, ""), "") and token).rstrip()',
        KEPT,
        "what_was_checked",
        "len(",
    ),
    ("4", "a bad token is told at the first request only", CLIENT, STEP, "(lambda: None, (ValueError,), None),", INSIDE, "one_line and main and token", "assert"),
    ("5", "one HTTP client for all requests", CLIENT, "            http = self._http()\n", "            http = self.__dict__.setdefault('_one', self._first)\n", KEPT, "proxy_settings_are_read", None),
    (
        "6",
        "an app reads the token when it is made",
        APP,
        "self._client: _IntrospectionClient | None = client\n",
        "self._client: _IntrospectionClient | None = client or IntrospectionClient(url, auth_mode=auth_mode)\n",
        KEPT,
        "starts_to_run",
        "made with this one",
    ),
    ("7", "a `bool` is a `timeout`", CLIENT, "            isinstance(timeout, bool)\n            or not", "            not", LATE, "timeout", "DID NOT RAISE"),
    (
        "8",
        "the header is a plain dict",
        CLIENT,
        HOLDER,
        "self.headers: Any = type('H', (dict,), {'__call__': lambda h: h})({name: value} if token else {})",
        KEPT,
        "nothing_that_describes",
        "assert not [",
    ),
    ("9", "the report has variables", CRASH, TB, "Traceback.extract(kind, error, frames, show_locals=True)", INSIDE, "without_a_variable and sending", "a variable, or the URL"),
    ("9", "the same, for the app's own code", CRASH, TB, "Traceback.extract(kind, error, frames, show_locals=True)", REPORT, "the_place_and_no_variable", "not in"),
    (
        "9",
        "the message of the client has its URL",
        CLIENT,
        "    return _of_type(type(exc), text, members)\n\n\nclass _Cred",
        "    return _of_type(type(exc), text + ' at http://127.0.0.1', members)\n\n\nclass _Cred",
        INSIDE,
        "without_a_variable and sending",
        "a variable, or the URL",
    ),
    (
        "10",
        "the client lets the exception of the library out",
        CLIENT,
        "            clean = _without_values(failed, None)\n",
        "            clean = failed\n",
        INSIDE,
        "depend_on_any_secret and sending",
        None,
    ),
    ("11", "our own drawing is told by its type", CRASH, IDENTITY, "if isinstance(one, Segments):", REPORT, "textual_makes_is_left_out and past", "assert ("),
    ("11", "the line is broken at 80 columns", CRASH, "super().print(LEFT_OUT, soft_wrap=True)", "super().print(LEFT_OUT)", REPORT, "80_columns", "assert"),
    (
        "11, 12",
        "a crash without a report ends with status 0",
        APP,
        END,
        "App.exit(self, self.return_value, 0 if isinstance(made, str) else 1, made)\n        self._return_code = 0 if isinstance(made, str) else 1",
        REPORT,
        "cannot_be_made",
        "status",
    ),
    ("12", "the report is drawn at the end", CRASH, "return Segments(list(console.render(shown, console.options)))", "return shown  # type: ignore", REPORT, "cannot_be_made and notes", "assert"),
    ("12b", "the report goes through an `exit()` of the subclass", APP, END, "self.exit(self.return_value, 1, made)", REPORT, "overrides_exit", "still running"),
    (
        "13",
        "an exception that draws itself is printed as it wants",
        APP,
        "        if _crash.called_by_textual():\n            self._fatal_error()\n            return\n",
        "",
        REPORT,
        "draws_itself",
        "assert",
    ),
    ("14", "a CSS mistake has its message only", CRASH, 'if kind.__module__.startswith("textual.")', "if False", REPORT, "mistake_in_css and value and CSS", "assert"),
    (
        "14",
        "a CSS mistake goes to `panic()` directly",
        APP,
        "        if _crash.called_by_textual():\n            self._fatal_error()\n            return\n",
        "",
        REPORT,
        "mistake_in_css and value and CSS",
        "Traceback",
    ),
    (
        "15",
        "the report is of what Textual hands over",
        CRASH,
        "kind, error, frames = sys.exc_info()",
        "error = sys._getframe(2).f_locals['error']; kind, frames = type(error), error.__traceback__",
        REPORT,
        "the_place_and_no_variable and refresh",
        "assert",
    ),
    ("17", "only our report is let through", APP, '        self._own(*getattr(self, "_exit_renderables", ())[-len(renderables) :])\n', "", REPORT, "subclass_says and panic", "said by a subclass"),
    ("17", "a message of `exit()` is not let through", APP, "        self._own(message)\n", "", REPORT, "subclass_says and exit", "said by a subclass"),
    ("17b", "the caller is not looked at", CRASH, GUARD, "", REPORT, "prints_there_itself", "a text of the program"),
    ("18", "Textual's note is printed whole", CRASH, 'super().print(f"\\nNOTE: {note[1]}", soft_wrap=True)', "super().print(one, soft_wrap=True)", REPORT, "are_counted", "assert"),
    (
        "19",
        "an interrupt is caught in the app",
        APP,
        "    def _own(self, *said",
        "    def run(self, **how: Any) -> Any:\n        import signal\n        signal.signal(signal.SIGINT, signal.SIG_IGN)\n        signal.signal = lambda *a: None  # type: ignore\n        return super().run(**how)\n\n    def _own(self, *said",
        REPORT,
        "interrupt_from_outside",
        None,
    ),
    (
        "20",
        "variables are taken out by the console",
        CRASH,
        TB,
        "Traceback.extract(kind, error, frames, show_locals=called_by_textual(3) and not isinstance(sys._getframe(1).f_locals['self'].error_console, LastWords))",
        REPORT,
        "plain_console",
        "assert",
    ),
    ("21", "an error of the console leaves", CRASH, "with suppress(Exception):  # stderr", "if True:  # stderr", REPORT, "takes_nothing", "left run()"),
    (
        "22",
        "Textual's bookkeeping is skipped",
        APP,
        "    def _own(self, *said",
        "    def _handle_exception(self, error: Exception) -> None:\n        self._fatal_error()\n\n    def _own(self, *said",
        BEHIND,
        "crash_is_still_a_crash",
        "DID NOT RAISE",
    ),
    ("22", "an earlier result is dropped", APP, END, "App.exit(self, None, 1, made)", REPORT, "result_from_before", "a result"),
    (
        "23",
        "the message is logged",
        APP,
        'self.log.error(f"{type(pane).__name__}: {type(exc).__name__}")',
        'self.log.error(f"{type(pane).__name__}: {type(exc).__name__} {exc}")',
        REPORT,
        "log_has_the_type",
        "not in",
    ),
    ("24", "variables again, and no `_Kept`", CRASH, TB, "Traceback.extract(kind, error, frames, show_locals=True)", INSIDE, "cannot_be_printed", "KEPT"),
    ("25", "the line has other words", CRASH, "the app crashed, and the report was left out", "the app crashed; its report was left out", PAGE, "in_place_of_a_report", "tui.md"),
]
CONTROLS = [(KEPT, "test"), (REPORT, "place_and_no_variable or left_out or subclass or css"), (INSIDE, "sending or one_line"), (PAGE, "in_place")]


def tried(what, changes, file, wanted):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        for name in ("cantus", "tests", "docs", "examples", "scripts", ".proj.specs/0005-tui-availability"):
            if not (ROOT / name).exists():
                continue
            shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("pyproject.toml", "CHANGELOG.md", "README.md"):
            shutil.copy(ROOT / name, root / name)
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
        return summary[-1], done.stdout


def mutate(one):
    row, what, path, old, new, file, wanted, message = one
    changes = [(path, old, new)]
    if message == "KEPT":
        message = "the report was left out"  # it still ends: the report fails closed
        changes.append((APP, "class _Kept:\n", "@__import__('dataclasses').dataclass(init=False)\nclass _Kept:\n    result: Any\n"))
    if "_first" in new:  # one client for all needs one that is made first
        changes.append((CLIENT, "        self._threads = Threads()\n", "        self._threads = Threads()\n        self._late = True\n"))
        changes[0] = (path, old, "            if not hasattr(self, '_one'):\n                self._one = self._http(trust_env=False)\n            http = self._one\n")
    summary, output = tried(what, changes, file, wanted)
    failed = "failed" in summary
    said = message is None or message in "\n".join(line for line in output.splitlines() if line.startswith(("E ", "the app")))
    return ("caught" if failed and said else "OTHER REASON" if failed else "SURVIVED"), row, what, summary


if __name__ == "__main__":
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    chosen = [one for one in MUTATIONS if word in one[1] or word == one[0]]
    with ThreadPoolExecutor(4) as pool:
        results = [result for result in pool.map(mutate, chosen) if result]
        controls = list(pool.map(lambda c: (c[0], tried("control", [], *c)[0]), CONTROLS)) if not word else []
    for verdict, row, what, summary in results:
        print(f"{verdict:12} row {row:7} {what} ({summary})")
    for file, summary in controls:
        print(f"control      {file} ({summary})")
    print(f"{sum(r[0] == 'caught' for r in results)} of {len(results)} caught")
