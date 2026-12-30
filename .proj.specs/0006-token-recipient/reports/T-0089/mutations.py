"""T-0089: each change to the product, a record or a page must make the named test fail, with the named message, and the
same test passes without the change. The machinery is that of T-0088: copies in a temporary folder.

usage, from the repository root: .venv/bin/python <this file> [row or word ...] > mutations.txt
"""

import importlib.util
import pathlib
import runpy
import sys

HERE = pathlib.Path(__file__).resolve().parent
TEXT, CRASH, CLIENT = "cantus/tui/_text.py", "cantus/tui/_crash.py", "cantus/tui/client.py"
M, C, HTTP = "tests/tui/test_masked.py", "tests/tui/test_crash_report.py", "tests/tui/test_no_token_over_http.py"
PLACE = '_clean(place, mask, VALUE_LIMIT)}:{line}'
MUTATIONS = [  # row, what, file, old, new, test file, test, what the failure has to say
    ("18a", "no form with the backslash doubled only", TEXT, 'written = {known, doubled, doubled', "written = {known, doubled", M, "between_double_quotes", "assert"),
    ("18b", "a message is masked only after its tags are out", CRASH, '_TAGS.sub("", mask.everywhere(message))', '_TAGS.sub("", message)', C, "tag_in_it", "assert"),
    ("18c", "the place has no mask", CRASH, PLACE, PLACE.replace("mask", "NO_MASK"), C, "masked_and_then_cut", "assert"),
    ("18c", "the place has no limit", CRASH, PLACE, PLACE.replace("VALUE_LIMIT", "10**9"), C, "masked_and_then_cut", "assert"),
    ("18f", "the host is `url.host`", CLIENT, 'host = url.raw_host.decode("ascii")', "host = url.host", HTTP, "decides_where", "assert"),
]


if __name__ == "__main__":
    records = HERE / "mutations_of_the_records.py"
    more = runpy.run_path(str(records))["MUTATIONS"] if records.exists() else []
    spec = importlib.util.spec_from_file_location("t0088", HERE.parent / "T-0088" / "mutations.py")
    source = pathlib.Path(spec.origin).read_text(encoding="utf-8").replace('if __name__ == "__main__":', "if True:\n    MUTATIONS = THEIRS")
    exec(compile(source, spec.origin, "exec"), {"__name__": "t0088", "THEIRS": MUTATIONS + more})
    sys.exit()
