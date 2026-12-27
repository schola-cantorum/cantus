"""Change the records, one thing at a time, and see that the tests of T-0057 notice (rows 6 and 7).

    .venv/bin/python mutations.py <an empty folder>

Works on a copy of the checkout, so nobody who reads the checkout sees a mutation. The first and the last run
are controls without a change.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CL, GUIDE = "CHANGELOG.md", "docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md"
RECORDS, BLOCKS = "tests/docs/test_release_records.py", "tests/docs/test_migration_guide_0_7_2.py"
PAGES = "tests/docs/test_version_sentences.py"

# file, text, its replacement, the test file, and a piece of the name of the test that has to fail
MUTATIONS = [
    ("README.md", "- [v0.7.1 → v0.7.2](./docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)\n", "", RECORDS, "is_linked_from_the_readme"),
    ("README.zhTW.md", "[v0.7.1 → v0.7.2]", "[v0.7.1 → v0.8.0]", RECORDS, "shows_the_versions"),
    ("docs/README.md", "[v0.7.1 → v0.7.2](migrations/MIGRATION_v0.7.1_to_v0.7.2.md)", "[v0.7.0 → v0.7.1](migrations/MIGRATION_v0.7.0_to_v0.7.1.md)", RECORDS, "most_recent"),
    (CL, "#the-client-needs-asyncio-n6", "#the-client-needs-asyncio-n9", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "[N6](docs", "[N5](docs", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "## 🔒 [0.7.1]", "## 🔒 [0.7.1]\n\n[x](docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "`TOO_LARGE`、", "<!-- `TOO_LARGE` -->", RECORDS, "CHANGELOG.md-S1"),
    (GUIDE, "the dashboard failed with status 1", "the dashboard failed with status 2", BLOCKS, "guide_says[C1]"),
    (GUIDE, "```text refused\nruns: 0", "```text refused\nruns: 1", BLOCKS, "guide_says[A1]"),
    (GUIDE, "    print(\"the dashboard failed with status\", stop.code)", "    print(\"the dashboard failed with status\", stop.code)\n    raise", BLOCKS, "guide_says[C1]"),
    (GUIDE, "from cantus.tui import run_tui\n\nrun_tui(", "from cantus.tui import run_tui\n\nprint(\"hello\")\nrun_tui(", BLOCKS, "guide_says[C1]"),
    (GUIDE, "try:\n    run_tui(\"http://localhost:abc\")", "try:\n    raise SystemExit(1)", BLOCKS, "guide_says[C1]"),
    (GUIDE, "](#the-client-needs-asyncio-n6)", "](#the-client-needs-asyncio-n9)", BLOCKS, "follows_the_format"),
    (GUIDE, "### The client needs asyncio (N6)", "### The client needs asyncio (N7)", BLOCKS, "planned_as"),
    (GUIDE, "tui.md#when-a-server-sends-a-lot", "tui.md#when-a-server-sends-much", BLOCKS, "links_to_other_pages"),
    ("README.md", "[v0.7.1 → v0.7.2]", "[v0.7.1]", RECORDS, "shows_the_versions"),
    (CL, "(docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md#the-client-needs-asyncio-n6)", "(docs/migrations/MIGRATION_v0.7.1_to_v0.7.2.md)", RECORDS, "headings_that_exist[0.7.2]"),
    (CL, "[#121]: https://github.com/schola-cantorum/cantus/pull/121\n", "", RECORDS, "has_its_address"),
    (CL, "cantus/pull/121", "cantus/pull/112", RECORDS, "has_its_address"),
    (CL, "號：`pip install \"cantus-agent[tui]==0.7.1\"`", "號：`pip install \"cantus-agent[tui]==0.7.2\"`", RECORDS, "CHANGELOG.md-how to stay"),
    (GUIDE, "`pip install \"cantus-agent[tui]==0.7.1\"`", "`pip install \"cantus-agent[tui]==0.7.2\"`", RECORDS, "v0.7.2.md-how to stay"),
    (GUIDE, "in a shell | status 0 | status 1 |", "in a shell | status 1 | status 0 |", RECORDS, "v0.7.2.md-S11"),
    (CL, "逾時的 `status` 仍是 `None`；", "", RECORDS, "CHANGELOG.md-S1 no"),
    (CL, "；取步驟時，太大或被壓縮的 `404` 是錯誤，不是沒有步驟", "", RECORDS, "CHANGELOG.md-S1 a 404"),
    (CL, "；`move_cursor()` 仍會選取 run，也會送出這個事件", "", RECORDS, "CHANGELOG.md-S5 move"),
    (CL, "。每次刷新最多只向 server 要一次步驟", "", RECORDS, "CHANGELOG.md-S5 one"),
    (GUIDE, "a `404` that is late,\n  too large or compressed", "some answers", RECORDS, "v0.7.2.md-S1 a 404"),
    (GUIDE, "- A refresh asks for the steps of the selected run once at most", "- A refresh asks for the steps", RECORDS, "v0.7.2.md-S5 one"),
    (GUIDE, "    except WorkerFailed as failed:\n", "    except WorkerFailed as failed:\n        import sys; sys.stderr.write(\"more\\n\")\n", BLOCKS, "guide_says[A2]"),
    (GUIDE, "Here it ends with\n`LookupError: no canned answer`.", "", BLOCKS, "guide_says[A2]"),
    ("docs/site/tui.md", "(loading…)`, a header that is new before the steps come, and a highlight that stays on its row when ids repeat or are missing come with version 0.7.2", "(loading…)`, a header that is new before the steps come, and a highlight that stays on its row when ids repeat or are missing come with version 0.7.20", PAGES, "tui.md-`(loading"),
    ("docs/site/tui.md", "This check comes with version 0.7.2", "This check comes with the release after 0.7.1", PAGES, "release_after"),
    ("docs/site/zh-tw/channels/discord.md", "都是從 0.7.2 起才有的", "都是新的", PAGES, "discord.md-"),
]

# Each item of the CHANGELOG, and the lines that state it: without such a line its test has to fail.
LINES = {
    "S1": ["多了 `timed out`"], "S2": ["`IntrospectionClient(timeout=…)` 現在"], "S5": ["不再送出 `RowHighlighted`"],
    "S7": ["app 自己的 worker"], "S12": ["`tui` extra 多了"], "asyncio": ["必須在 asyncio"],
    "S3": ["不保留 cookie", "命令列：每個請求有 5 秒", "不能送出的 token 一律"], "S4": ["不等第一次刷新"],
    "S6": ["`(loading…)`", "只要那一列的 id"], "S8": ["LOADING_TEXT", "reachable=False"],
    "S9": ["每個 pane 最多顯示 1000", "最多回傳 1000 行"], "S10": ["圓角外框", "`· 12 hidden`"],
    "S11": ["**命令列：token 含有", "`run_tui()` 在 token 含有"], "poll interval": ["只接受至少 0.01"], "Python": ["**預告："],
    "clients in": ["共用同一個環境變數"], "known issue: a proxy": ["**proxy 可能收到 token**"],
    "known issue: another": ["**別的程式可能收到 token**"], "known issue: what": ["**server 送回來的內容會直接顯示**"],
    "known issue: SOCKS": ["**使用 SOCKS proxy 時"], "how to stay": ["但 0.7.1 當掉時可能印出 token"],
}
# The same for the guide: the entries that state it.
ENTRIES = {
    "S1 new": ["N2"], "S1 no": ["N2"], "S2": ["N1"], "S3": ["C3", "N3", "N4", "N5"], "S4": ["A1"], "S5 no": ["A4"],
    "S5 move": ["A4"], "S6": ["C5"], "S7": ["A1"], "S8": ["P4"], "S9": ["C4", "P1"], "S10": ["P2", "P3"],
    "clients in": ["N5"],
    "S11": ["C1"], "S12": ["I1"], "asyncio": ["N6"], "poll interval": ["C2"],
}


def without_an_item() -> list[tuple[str, str, str, str, str]]:
    changelog, guide = (ROOT / CL).read_text(encoding="utf-8"), (ROOT / GUIDE).read_text(encoding="utf-8")
    found = []
    for item, starts in LINES.items():
        for start in starts:
            [line] = [li for li in changelog.split("## 🔒 [0.7.1]")[0].splitlines() if start in li]
            found.append((CL, line + "\n", "", RECORDS, f"CHANGELOG.md-{item}"))
    for item, ids in ENTRIES.items():
        for entry in ids:
            [body] = [e for e in re.split(r"^(?=##)", guide, flags=re.MULTILINE) if re.match(rf"### .*\({entry}\)\n", e)]
            found.append((GUIDE, body, "", RECORDS, f"v0.7.2.md-{item}"))
    notice = re.search(r"^> \*\*Coming up:.*?\n\n", guide, re.MULTILINE | re.DOTALL)
    assert notice is not None
    found.append((GUIDE, notice[0], "", RECORDS, "v0.7.2.md-Python"))
    risks = {"With an `http://` URL, a proxy": "a proxy", "Another program can": "another", "What a server sends": "what", "With a SOCKS proxy, the": "SOCKS"}
    for start, issue in risks.items():
        [body] = [p for p in re.split(r"^(?=- |\n)", guide.split("## How to read")[0], flags=re.MULTILINE) if p.startswith(f"- {start}")]
        found.append((GUIDE, body, "", RECORDS, f"v0.7.2.md-known issue: {issue}"))
    return found


def failures(copy: Path, *tests: str) -> list[str]:
    env = {**os.environ, "PATH": f"{ROOT}/.venv/bin:{os.environ['PATH']}"}
    done = subprocess.run(
        [str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", *tests],
        cwd=copy, env=env, capture_output=True, text=True,
    )
    # A test that could not run says nothing: an error, or no test at all, ends this script.
    if done.returncode not in (0, 1) or re.search(r"^ERROR|\d+ error", done.stdout, re.MULTILINE):
        raise SystemExit((done.stdout + done.stderr)[-2000:])
    return [line.split(" - ")[0].split("::")[1] for line in done.stdout.splitlines() if line.startswith("FAILED")]


def copied(copy: Path) -> Path:
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True)
    for name in files.stdout.splitlines():
        wanted = name.startswith(("cantus/", "tests/docs/", "docs/", "README", "CHANGELOG", "pyproject"))
        if (wanted or re.fullmatch(r"tests/[^/]+", name)) and (ROOT / name).is_file():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, copy / name)
    subprocess.run(["git", "init", "-q"], cwd=copy, check=True)  # tests/docs asks git for the state of the tree
    return copy


def mutate(copy: Path, before: list[str], mutation: tuple[str, str, str, str, str]) -> tuple[bool, str]:
    name, old, new, test, expected = mutation
    path = copy / name
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"not in {name}: {old!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    where = [test, "-k", expected.split("[")[1].rstrip("]")] if "guide_says" in expected else [test]
    found = [f for f in failures(copy, *where) if f not in before and expected in f]
    path.write_text(text, encoding="utf-8")
    shown = old.lstrip("- *")[:46]
    return bool(found), f"{'caught' if found else 'MISSED'} {name}: {shown!r} -> {new[:46]!r}: {found}"


def main(folder: str) -> int:
    mutations = [*MUTATIONS, *without_an_item()]
    copies = [copied(Path(folder) / f"copy-{n}") for n in range(4)]
    before = failures(copies[0], RECORDS, BLOCKS, PAGES)
    print("control:", before or "all pass")

    def some(n: int) -> list[tuple[bool, str]]:
        return [mutate(copies[n], before, mutation) for mutation in mutations[n::4]]

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = [result for part in pool.map(some, range(4)) for result in part]
    for _, said in results:
        print(said)
    after = failures(copies[0], RECORDS, BLOCKS, PAGES)
    print("control:", after or "all pass")
    caught = sum(good for good, _ in results)
    print(f"{caught} of {len(mutations)} caught")
    return 1 if caught < len(mutations) or before or after else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
