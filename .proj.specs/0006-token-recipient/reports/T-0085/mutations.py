"""T-0085: each change to the product must make the named test fail, with the named message, and the same test passes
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
CLIENT, APP, CRASH = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/_crash.py"
KEPT, REPORT, INSIDE = "tests/tui/test_token_kept.py", "tests/tui/test_crash_report.py", "tests/tui/test_crash.py"
PAGE, BEHIND, LATE = "tests/docs/test_tui_page.py", "tests/tui/test_background.py", "tests/tui/test_client_deadline.py"
SENT = "**self._credential.headers()}"
STEP = "(self._read_token, (ValueError,), _NO_TOKEN.get(auth_mode)),"
HOLDER = "self.headers: Callable[[], dict[str, str]] = lambda: {name: value} if token else {}"
END = "App.exit(self, self.return_value, 1, made)"
IDENTITY = "if any(one is mine for mine in self.allowed):"
TB = "Traceback.extract(kind, error, frames, show_locals=False)"
GUARD = "        if not _for_textual():\n            super().print(*objects, **options)\n            return\n"
PANIC = "if crashed and any(isinstance(one, BaseException) for one in renderables):"
# With variables again the app ended only because of `_Kept`; now the report fails closed.
NOT_KEPT = (APP, "class _Kept:\n", "@__import__('dataclasses').dataclass(init=False)\nclass _Kept:\n    result: Any\n")
ONCE = (CLIENT, "\n    def _read_token(self)", "        self._once = self._http()\n\n    def _read_token(self)")
NEW = "stage 6, 7"  # rows that the reviews brought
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
    ("5", "one HTTP client for all requests", CLIENT, "            http = self._http()\n", "            http = self._once\n", KEPT, "proxy_settings_are_read", "ConnectError", ONCE),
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
    (
        "7",
        "the check of `timeout` comes after the token",
        CLIENT,
        "        # The upper bound refuses infinity",
        "        self._read_token()\n        # The upper bound refuses infinity",
        LATE,
        "blamed_before",
        "Regex",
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
        "assert",
    ),
    ("11", "our own drawing is told by its type", CRASH, IDENTITY, "if isinstance(one, Segments):", REPORT, "textual_makes_is_left_out and past", "assert ("),
    ("11", "the line is broken at 80 columns", CRASH, "else:\n                    super().print(LEFT_OUT, soft_wrap=True)", "else:\n                    super().print(LEFT_OUT)", REPORT, "80_columns", "assert"),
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
    ("12b", "the report goes through an `exit()` of the subclass", APP, END, "self.exit(self.return_value, 1, made)", REPORT, "overrides_exit and app", "err=''"),
    (
        "13",
        "an exception that draws itself is printed as it wants",
        APP,
        PANIC,
        "if False:",
        REPORT,
        "draws_itself",
        "assert",
    ),
    ("14", "a CSS mistake has its message only", CRASH, 'if kind.__module__.startswith("textual.")', "if False", REPORT, "mistake_in_css and value and CSS", "assert"),
    (
        "14",
        "a CSS mistake goes to `panic()` directly",
        APP,
        PANIC,
        "if False:",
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
    ("17", "only our report is let through", APP, '            self._allow(*getattr(self, "_exit_renderables", ())[-len(renderables) :])\n', "            pass\n", REPORT, "subclass_says and panic", "said by a subclass"),
    ("17", "a message of `exit()` is not let through", APP, "        self._allow(message)\n", "", REPORT, "subclass_says and exit", "said by a subclass"),
    ("17b", "the caller is not looked at", CRASH, GUARD, "", REPORT, "prints_there_itself", "a text of the program"),
    ("18", "Textual's note is printed whole", CRASH, 'super().print(f"\\nNOTE: {note[1]}.", soft_wrap=True)', "super().print(one, soft_wrap=True)", REPORT, "are_counted", "assert"),
    (
        "19",
        "an interrupt is caught in the app",
        APP,
        "    def _allow(self, *said",
        "    def run(self, **how: Any) -> Any:\n        import signal\n        def caught(*_: Any) -> None:\n            __import__('asyncio').get_running_loop().call_soon_threadsafe(self.exit, None, 7)\n        signal.signal(signal.SIGINT, caught)\n        return super().run(**how)\n\n    def _allow(self, *said",
        REPORT,
        "interrupt_from_outside",
        "status 7",
    ),
    (
        "20",
        "variables are taken out by the console",
        CRASH,
        TB,
        "Traceback.extract(kind, error, frames, show_locals=not isinstance(sys._getframe(1).f_locals['self'].error_console, LastWords))",
        REPORT,
        "plain_console",
        "assert",
    ),
    ("21", "an error of the console leaves", CRASH, "with suppress(Exception):  # stderr", "if True:  # stderr", REPORT, "takes_nothing", "left run()"),
    (
        "22",
        "Textual's bookkeeping is skipped",
        APP,
        "    def _allow(self, *said",
        "    def _handle_exception(self, error: Exception) -> None:\n        self._fatal_error()\n\n    def _allow(self, *said",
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
    ("24", "variables again, and no `_Kept`", CRASH, TB, "Traceback.extract(kind, error, frames, show_locals=True)", INSIDE, "cannot_be_printed", "the report was left out", NOT_KEPT),
    ("25", "the line has other words", CRASH, "the app crashed, and the report was left out", "the app crashed; its report was left out", PAGE, "in_place_of_a_report", "tui.md"),
    (NEW, "an exception that a program shows counts as a crash", APP, "self.return_code and sys.exc_info()[0]", "self.return_code", REPORT, "is_no_crash", "(1 == 2)"),
    (NEW, "`log()` names our line", CRASH, 'options.get("_stack_offset", 1) + 1', 'options.get("_stack_offset", 1)', REPORT, "its_own_line", "test_crash_report.py:"),
    (NEW, "a callback counts as Textual", CRASH, '("textual._callback", "textual.worker")', '("textual.worker",)', REPORT, "callback_of_textual", "said by a subclass"),
    (NEW, "the function of a thread worker counts as Textual", CRASH, '("textual._callback", "textual.worker")', '("textual._callback",)', REPORT, "callback_of_textual", "said by a subclass"),
    (NEW, "Rich between Textual and us hides Textual", CRASH, '.split(".")[0] == "rich":', '.split(".")[0] == "none":', REPORT, "no_method_of_the_console", "c4n4ry"),
    (NEW, "`log()` is not guarded", CRASH, "    def log(self, *objects", "    def _log(self, *objects", REPORT, "no_method_of_the_console", "c4n4ry"),
    (NEW, "any words are taken for a note", CRASH, r"((?:\d+ of )?\d+ errors shown(?: above)?)\.", r"(.*? errors shown(?: above)?)\.", REPORT, "numbers_of_a_note", "c4n4ry"),
    (NEW, "a broken pipe is left to Rich", CRASH, "    def on_broken_pipe(self)", "    def _on_broken_pipe(self)", REPORT, "nobody_reads", "status 1"),
    (NEW, "`panic()` looks at who calls it", APP, PANIC, "if __import__('sys')._getframe(1).f_globals['__name__'].startswith('textual'):", REPORT, "subclass_says and panic", "said by a subclass"),
    (NEW, "the same, and a subclass passes an exception on", APP, PANIC, "if __import__('sys')._getframe(1).f_globals['__name__'].startswith('textual'):", REPORT, "passes_a_panic", "assert"),
    (NEW, "an error leaves `log()`", CRASH, "with suppress(Exception):\n            super().print(LEFT_OUT", "if True:\n            super().print(LEFT_OUT", REPORT, "place_of_a_log", "no room"),
    (NEW, "a crashed app starts again", APP, END, END + "\n        self._exit = False", REPORT, "start_again", "mounted again"),
    (NEW, "`panic()` without words lets all through", APP, "        if renderables:\n            self._allow(", "        if True:\n            self._allow(", REPORT, "without_words", "of Textual"),
    (NEW, "the drawing of a CSS mistake has colours", CRASH, "Console(width=1000, color_system=None, legacy_windows=False)", "Console(width=1000, legacy_windows=False)", REPORT, "no_colour_code", "x1b"),
    (NEW, "the drawing has no line numbers", CRASH, "    return \"\\n\".join(line for line in lines if line)", "    return \"\\n\".join(re.sub(r':\\d+:\\d+', '', line) for line in lines if line)", REPORT, "mistake_in_css and CSS", "Tried.CSS:8"),
]


def tried(changes, file, wanted):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        for name in ("cantus", "tests", *(("docs", "scripts") if file == PAGE else ())):
            shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("pyproject.toml", "CHANGELOG.md", "README.md"):
            shutil.copy(ROOT / name, root / name)
        test = root / file  # a program that does not end is waited for, but not for a minute
        test.write_text(test.read_text(encoding="utf-8").replace("timeout=60", "timeout=20"), encoding="utf-8")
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
    lines = [line for line in output.splitlines() if line.startswith((">", "E "))]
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
