"""T-0088: each change to the product must make the named test fail, with the named message, and the same test passes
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
CLIENT, APP, INIT = "cantus/tui/client.py", "cantus/tui/app.py", "cantus/tui/__init__.py"
TEXT, WIDGETS, CRASH = "cantus/tui/_text.py", "cantus/tui/widgets.py", "cantus/tui/_crash.py"
M, C, KEPT = "tests/tui/test_masked.py", "tests/tui/test_crash_report.py", "tests/tui/test_token_kept.py"
HTTP, PAGE = "tests/tui/test_no_token_over_http.py", "tests/docs/test_tui_page.py"
EN, ZH = "docs/site/tui.md", "docs/site/zh-tw/tui.md"
THREE = "        self._sessions._mask = self._tools._mask = self._queue._mask = mask\n"
FOUR = "(self._permissions, self._dataflow, self._inspector, self._health)"
SAID = "            said = self._credential.mask.everywhere(str(exc))\n"
FIELDS, BACK = "every_field and once", "lead_back and"
SLOTS = '    __slots__ = ("everywhere", "start")\n'
MUTATIONS = [  # row, what, file, old, new, test file, test, what the failure has to say, more changes
    *(("1", f"no mask for {name}", APP, THREE, THREE.replace(f"self._{name}._mask = ", ""), M, FIELDS, "assert") for name in ("sessions", "tools", "queue")),
    *(("1", f"no mask for {name}", APP, FOUR, FOUR.replace(f"self._{name}, ", "").replace(f", self._{name})", ")"), M, FIELDS, "assert") for name in ("permissions", "dataflow", "inspector", "health")),
    ("2", "a value is cut first", TEXT, "self.mask.start(text, len", "self.mask.start(text[: (limit or 10**9) + 1], len", M, "every_field and across", "assert"),
    ("2", "an id is cut first", WIDGETS, "mask.start(str(value), width)[:width]", "mask.start(str(value)[:width], width)", M, "every_field and across", "assert"),
    ("2", "the header compares raw text", APP, "session, self._inspector._mask)", "session, NO_MASK)", M, "header_of", "before"),
    ("2", "a detail is cut first", CLIENT, "mask.start(detail, _DETAIL_LIMIT)", "mask.start(detail[:_DETAIL_LIMIT], _DETAIL_LIMIT)", M, "detail_of_a_refusal", "assert"),
    ("3", "a masked number is malformed", TEXT, "if is_count(value) else MALFORMED", 'if is_count(value) and MASK not in self.mask.start(str(value), 500) else MALFORMED', M, "a_number", "'?'"),
    ("4", "the spaces of a token count", TEXT, "known = token.lstrip()", "known = token", M, "eight_characters", "assert"),
    ("4", "nine characters", TEXT, "_SHORTEST = 8", "_SHORTEST = 9", M, "eight_characters", "tok-4567"),
    ("5", "the whole value is masked first", TEXT, "            size = at = 0\n", "            size = at = 0\n            text = text.replace(known, MASK)\n", M, "looks_at_no_more", "assert"),
    ("5", "the search starts anew at each character", TEXT, "piece = text[at : end if hit < 0 else hit]", "piece = text[at : min(at + 1, end if hit < 0 else hit)]", M, "looks_at_no_more and almost", "<= ", (TEXT, "                if hit >= 0:\n", "                if hit == at:\n")),
    ("5", "the pane asks for the whole value", TEXT, "len(text) if limit is None else limit + 1", "len(text)", M, "looks_at_no_more", "assert"),
    ("6", "the whole value is masked first", TEXT, "            size = at = 0\n", "            size = at = 0\n            text = text.replace(known, MASK)\n", M, "costly_answer", "< 1.0"),
    ("7", "only the plain form in the message of a library", CLIENT, SAID, SAID.replace("everywhere(str(exc))", "start(str(exc), 10**6)"), M, "message_of_a_library", "assert not"),
    ("7", "the type in front is masked too", CLIENT, 'escape(f"{type(exc).__name__}: {said}", _MESSAGE_LIMIT)', 'escape(self._credential.mask.everywhere(f"{type(exc).__name__}: {said}"), _MESSAGE_LIMIT)', M, "words_of_the_client", "startswith"),
    ("7", "`HTTP 401` is masked too", CLIENT, 'error=f"HTTP {status}{_detail(body, self._credential.mask)}"', 'error=self._credential.mask.everywhere(f"HTTP {status}{_detail(body, self._credential.mask)}")', M, "words_of_the_client", "HTTP 401"),
    ("7", "the message of a library is cut first", CLIENT, SAID, SAID.replace("str(exc)", "str(exc)[:460]"), M, "message_of_a_library", "assert not"),
    ("8", "the shortest form first", TEXT, "key=len, reverse=True", "key=len", M, "every_written_form", "assert"),
    ("8", "no form as in a URL", TEXT, '{coded, coded.replace(".", "%2E"), quote(known)}', "set()", M, "every_written_form", "assert"),
    ("9", "the app asks for the masked id", APP, "self._client.workflow(run_id)", "self._client.workflow(self._mask().everywhere(run_id))", M, "asks_for_the_run", "assert"),
    ("9", "masked names are compared for `active`", WIDGETS, "isinstance(name, str) and name in active", "isinstance(name, str) and bounded.text(name) in {bounded.text(one) for one in active}", M, "tool_is_active", "active"),
    ("9", "the edges are joined by masked ids", WIDGETS, 'outgoing.setdefault(_key(e["source"])', 'outgoing.setdefault(_key(bounded.text(e["source"]))', M, "tool_is_active", "the token", (WIDGETS, '_key(as_object(node).get("id"))', '_key(bounded.text(as_object(node).get("id")))')),
    ("9", "`ended` is read from masked text", APP, "ended = _ended(self._sessions.current_session())", 'ended = _ended({"status": self._mask().everywhere(str((self._sessions.current_session() or {}).get("status")))})', M, "word_of_the_dashboard", "assert"),
    ("9", "`too large` is read from masked text", APP, "costly = result.error in _NOT_ASKED_AGAIN", "costly = self._mask().everywhere(str(result.error)) in _NOT_ASKED_AGAIN", M, "word_of_the_dashboard", "assert"),
    ("9", "Health counts masked words", WIDGETS, 'counts = session_counts(data.get("sessions", []))', 'counts = session_counts([{"status": bounded.text(s.get("status"))} for s in objects_in(data.get("sessions", []))])', M, "word_of_the_dashboard", "completed 1"),
    ("10", "the body is masked", CLIENT, "FetchResult(ok=True, data=json.loads(body), status=status)", "FetchResult(ok=True, data=json.loads(self._credential.mask.everywhere(body.decode())), status=status)", M, "data_of_a_result", "assert"),
    ("11", "the mask is for all panes of the process", APP, "        mask = self._mask()\n", "        mask = self._mask()\n        QueuePane._mask = mask\n", M, "app_does_not_know", "assert"),
    ("11", "any `_credential` is taken for ours", APP, "kept.mask if isinstance(kept, _Credential) else NO_MASK", "kept.mask if kept is not None else NO_MASK", M, "without_a_known_token", "has no attribute 'mask'"),
    ("11", "the attribute is asked for", APP, 'getattr(self._client, "__dict__", {}).get("_credential")', 'getattr(self._client, "_credential", None)', M, "without_a_known_token", "RuntimeError"),
    ("12", "the report has no mask", APP, "_crash.report(self.console, self._mask())", "_crash.report(self.console)", C, "has_the_mask", "assert"),
    ("12", "a message is left out", CRASH, "stack.exc_value = self.text(stack.exc_value)", "stack.exc_value = _Plain(str(stack.exc_value))", C, "has_the_mask", "assert"),
    ("12", "notes are left out", CRASH, "notes.append(self.text(note, left))", "notes.append(_Plain(note))", C, "has_the_mask", "assert"),
    ("12", "the message of a `SyntaxError` is left out", CRASH, "self.text(wrong.msg)", "_Plain(str(wrong.msg))", C, "has_the_mask", "assert"),
    ("12", "its line is left out", CRASH, "_clean(wrong.line.rstrip(), self.mask, VALUE_LIMIT)", "_clean(wrong.line.rstrip(), NO_MASK, VALUE_LIMIT)", C, "has_the_mask", "assert"),
    ("12", "causes are left out", CRASH, "        for stack in trace.stacks:\n", "        for stack in trace.stacks[:1]:\n", C, "has_the_mask", "assert"),
    ("12", "members are left out", CRASH, "                self.clean(member)\n", "                pass\n", C, "has_the_mask", "assert"),
    ("12", "the arrow keeps its column", CRASH, "wrong.offset = len(os.path.commonprefix([line, before])) + 1", "wrong.offset = max(1, wrong.offset)", C, "arrow", "assert"),
    ("12", "a message is not escaped", CRASH, "part, cut = _escape(line, left)", "part, cut = line[:left], len(line) > left", C, "escaped_as_on", "assert"),
    ("13", "the finished report is masked", CRASH, "Segments(list(console.render(shown, console.options)))", "Segments([one._replace(text=mask.everywhere(one.text)) for one in console.render(shown, console.options)])", C, "words_of_a_report", "assert"),
    ("14", "Rich gets a plain string", CRASH, "        return _Plain(shown)\n", "        return shown  # type: ignore[return-value]\n", C, "look_for_colours", "assert"),
    ("14", "the same, for the line of a `SyntaxError`", CRASH, "wrong.line, wrong.msg = _Plain(line)", "wrong.line, wrong.msg = line", C, "look_for_colours", "assert"),
    ("14", "a message is cut first", CRASH, "mask.everywhere(str(message))[: limit + 1]", "mask.everywhere(str(message)[: limit + 1])", C, "across_a_cut", "assert"),
    ("14", "a message has no limit", CRASH, "MESSAGE_LIMIT = 10_000", "MESSAGE_LIMIT = 10**9", C, "10000_characters", "assert"),
    ("14", "a report takes two seconds more", CRASH, "        _Cleaner(mask).clean(trace)\n", "        _Cleaner(mask).clean(trace)\n        import time\n        begun = time.process_time()\n        while time.process_time() - begun < 2.1:\n            pass\n", C, "slow and digits", "the report is slow"),
    ("14", "a report has no limit", CRASH, "REPORT_LIMIT = 50_000", "REPORT_LIMIT = 10**9", C, "50000_characters", "assert"),
    ("14", "each note has a limit of its own", CRASH, "self.text(note, left)", "self.text(note)", C, "notes_of_an_exception", "assert"),
    ("14", "a note has 80 at least", CRASH, "self.text(note, left)", "self.text(note, max(left, LINE_LIMIT))", C, "notes_of_an_exception", "assert"),
    ("14", "an empty note costs nothing", CRASH, "left -= len(notes[-1]) + 1", "left -= len(notes[-1])", C, "empty_notes", "assert"),
    ("14", "the notes are drawn again under each cause", CRASH, "if stack.notes is theirs:", "if False:", C, "first_exception_are", "assert"),
    ("8", "a URL that keeps the slash", TEXT, '"%2E"), quote(known)}', '"%2E")}', M, "every_written_form", "assert"),
    ("14", "the line of a `SyntaxError` has the limit of a message", CRASH, "_clean(wrong.line.rstrip(), self.mask, VALUE_LIMIT)", "_clean(wrong.line.rstrip(), self.mask, MESSAGE_LIMIT)", C, "line_of_a_syntax_error_has", "assert"),
    ("14", "nothing says that a message was cut", CRASH, '        if cut:\n            return "\\n".join(shown) + CUT\n', '        if cut:\n            return "\\n".join(shown)\n', C, "10000_characters", "assert"),
    ("14", "a message is called cut too early", CRASH, "if left == 0:", "if left <= 1:", C, "10000_characters", "assert"),
    ("15", "nobody cuts the link", CRASH, "        change(at, link, None)\n", "", C, f"{BACK} three and cause", "the report has no end"),
    ("15", "the same, in the running app", CRASH, "        change(at, link, None)\n", "", C, "circle_in_the_running and compose", "the app has no end"),
    ("15", "the link is not put back", CRASH, "        change(at, link, following)\n", "", C, f"{BACK} two", "assert"),
    ("15", "it is not put back after a failure", CRASH, "    finally:\n        change(", "    except ZeroDivisionError:\n        raise\n    else:\n        change(", C, f"{BACK} fails", "assert"),
    ("15", "`__suppress_context__` is not put back", CRASH, '        change(at, "__suppress_context__", suppressed)\n', "", C, f"{BACK} suppressed", "assert"),
    ("15", "the exception can refuse", CRASH, "change = BaseException.__setattr__", "change = setattr", C, f"{BACK} refuses", "assert"),
    ("15", "only the first exception is looked for", CRASH, "        seen.add(id(following))\n", "        assert len(chain) < 100\n", C, f"{BACK} behind", "assert"),
    ("16", "only the last word of a panic is allowed", APP, "[-len(renderables) :]", "[-1:]", C, "every_word", "assert"),
    ("16", "the console reads markup", CRASH, "super().__init__(markup=False", "super().__init__(markup=True", C, "brackets", "assert"),
    ("16", "no bell", APP, "        self.bell()\n", "", C, "rings", "assert"),
    ("17", "the mask has the token in an attribute", TEXT, SLOTS, SLOTS.replace('"start"', '"start", "forms"'), KEPT, "mask_does_not_show", "assert not", (TEXT, "        def start(text", "        self.forms = forms\n\n        def start(text")),
    ("18", "a mistake is cut first", CRASH, "_clean(wrong, mask, VALUE_LIMIT)", "_clean(wrong[:VALUE_LIMIT], mask, VALUE_LIMIT)", C, "across_a_cut and style", "assert"),
    ("18", "not masked again without the tags", CRASH, "_clean(said, mask, VALUE_LIMIT)]", "_clean(said, NO_MASK, VALUE_LIMIT)]", C, "tag_of_markup", "assert", (CRASH, "stack.exc_value = self.text(stack.exc_value)", "stack.exc_value = _Plain(str(stack.exc_value))")),
    ("18", "the tags stay", CRASH, '_TAGS.sub("", mask.everywhere(message))', "mask.everywhere(message)", C, "three_lines", "assert"),
    ("18", "only the first exception is looked at", CRASH, "zip(trace.stacks, chain", "zip(trace.stacks[:1], chain", C, "led_to_another", "assert"),
    ("18", "a mistake may be cut", CRASH, "if len(shown) + len(mistake) > MESSAGE_LIMIT - LINE_LIMIT:", "if False:", C, "ten_whole", "assert"),
    ("18", "the wrong number is left out", CRASH, "and {len(found) - whole} more", "and {len(found) - _MISTAKES} more", C, "ten_whole", "assert"),
    ("18", "eleven are listed", CRASH, "_MISTAKES = 10", "_MISTAKES = 11", C, "ten_whole", "assert"),
    ("18", "no line of CSS behind the last one", CRASH, ' or next(filter(None, reversed(source)), "")', "", C, "missing_at_the_end", "color: red;"),
    ("18", "a blank line there", CRASH, 'next(filter(None, reversed(source)), "")', "source[-1]", C, "missing_at_the_end", "color: red;"),
    ("18", "the place of the variable", CRASH, "at = token.referenced_by or token", "at = token", C, "in_a_variable", "assert"),
    ("19", "the message goes to Rich as it is", CRASH, "self.text(wrong.msg)", "wrong.msg", C, "without_words", "assert"),
    ("19", "a line of `bytes` does", CRASH, "= _Plain(line), ", "= _Plain(wrong.line), ", C, "without_words and bytes", "assert"),
    ("20", "the page does not say what stays visible in Python", EN, "`FetchResult.data` is what the server sent. ", "", PAGE, "what_is_masked and not zh", "Not hidden in Python"),
    ("20", "the page has no advice for 0.7.2", ZH, "0.7.2 以前（含）的版本會照一般文字顯示，", "", PAGE, "what_is_masked and zh", "assert"),
    ("#153, 1", "the decoded host is judged", CLIENT, 'host = url.raw_host.decode("ascii")', "host = url.host", HTTP, "judged_as_it", "assert"),
    ("#153, 2", "`CantusTUI` allows it by itself", APP, "client: _IntrospectionClient | None = None,\n        allow_token_over_http: bool = False", "client: _IntrospectionClient | None = None,\n        allow_token_over_http: bool = True", HTTP, "without_the_argument and CantusTUI", "DID NOT RAISE"),
    ("#153, 2", "`run_tui` allows it by itself", INIT, "    poll_interval: float = 2.0,\n    allow_token_over_http: bool = False,\n) -> None", "    poll_interval: float = 2.0,\n    allow_token_over_http: bool = True,\n) -> None", HTTP, "without_the_argument and run_tui", "DID NOT RAISE"),
    ("#153, 3", "a variable allows it", CLIENT, "_PLAIN in objections and not allow_token_over_http", '_PLAIN in objections and not (allow_token_over_http or os.environ.get("CANTUS_LET_IT_GO"))', HTTP, "without_the_argument", "CANTUS_LET_IT_GO"),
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
    lines = [line for line in output.splitlines() if line.startswith((">", "E ", "not over", "the report ", "the app has"))]
    seen = next((line for line in lines if message in line), None)
    verdict = "SURVIVED" if "failed" not in summary else "caught" if seen else "OTHER REASON"
    return verdict, row, what, summary, seen or "\n".join(lines[:12])


if __name__ == "__main__":
    words = sys.argv[1:] or [""]
    chosen = [one for one in MUTATIONS if any(word in one[1] or word == one[0] for word in words)]
    pairs = list(dict.fromkeys((one[5], one[6]) for one in chosen))
    with ThreadPoolExecutor(6) as pool:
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
