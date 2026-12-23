"""Mutations for the G rows of T-0048, and the old statement put back for row 3. Run from the repository root:

    .venv/bin/python .proj.specs/0000-maintenance/reports/T-0048/mutations.py

Each mutation is made in its own temporary copy of the pages and tests; the checkout is only read.
A mutation counts as caught when the named test is among the failures; the assertion printed is that test's own.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path.cwd()
CHECK = "tests/docs/test_install_pin.py"
REJECT = "test_the_quote_check_rejects_a_command_outside_double_quotes"
ACCEPT = "test_the_quote_check_accepts_quoted_commands_and_other_brackets"
PAGE = "test_page_writes_extras_in_double_quotes"
VERSION = "test_the_quote_check_rejects_a_bare_requirement_with_a_version"
FENCE = "test_the_quote_check_rejects_any_bare_extra_in_a_shell_fence"
ARGS = '(?:"[^"`]*"|[^"`|;&\\[])*'
OLD_ZH = "沒有 `nvidia`、`ollama`、`omlx` 這三個 extra"

# (row, what is changed, file, old text, new text, test that must fail)
MUTATIONS = [
    ("5", "drop pip install", CHECK, "(?:pip3?[ ]+install|uv[ ]+add", "(?:pip3[ ]+install|uv[ ]+add", REJECT),
    ("5", "drop pip3 install", CHECK, "pip3?[ ]+install|uv[ ]+add", "pip[ ]+install|uv[ ]+add", REJECT),
    ("5", "drop uv add", CHECK, "|uv[ ]+add|", "|", REJECT),
    ("5", "drop uv tool install", CHECK, "|uv[ ]+tool[ ]+install|", "|", REJECT),
    ("5", "drop pipx install", CHECK, "|pipx[ ]+install)", ")", REJECT),
    ("5", "drop the version rule", CHECK, "        or _UNQUOTED_VERSIONED.search(line)\n", "", VERSION),
    ("5", "no space before the version", CHECK, "\\][ ]*[<>=!~]", "\\][<>=!~]", VERSION),
    ("5", "drop the fence rule", CHECK, "(number in in_shell_fence and _UNQUOTED_IN_FENCE", "(False and _UNQUOTED_IN_FENCE", FENCE),
    ("5", "read shell fences only", CHECK, "        if _UNQUOTED_COMMAND.search(line)\n", "        if (number in in_shell_fence and _UNQUOTED_COMMAND.search(line))\n", REJECT),
    ("6", "do not stop at a backtick", CHECK, ARGS, '(?:"[^"`]*"|[^"|;&\\[])*', ACCEPT),
    ("6", "do not stop at a vertical bar", CHECK, ARGS, '(?:"[^"`]*"|[^"`;&\\[])*', ACCEPT),
    ("6", "do not stop at a semicolon", CHECK, ARGS, '(?:"[^"`]*"|[^"`|&\\[])*', ACCEPT),
    ("6", "do not stop at an ampersand", CHECK, ARGS, '(?:"[^"`]*"|[^"`|;\\[])*', ACCEPT),
    ("6", "ignore double quotes", CHECK, ARGS, "(?:[^`|;&\\[])*", ACCEPT),
    ("7", "list only the English pages", CHECK, 'for path in SITE.rglob("*.md"))', 'for path in SITE.rglob("*.md") if "zh-tw" not in path.parts)', "test_the_quote_check_covers_every_page_it_was_written_for"),
    ("8", "bare command: shell fence", "docs/site/quickstart-desktop.md", 'uv pip install "cantus-agent[mlx]"', "uv pip install cantus-agent[mlx]", f"{PAGE}[docs/site/quickstart-desktop.md]"),
    ("8", "bare command: table cell", "docs/site/protocols/adapters.md", '`pip install "cantus-agent[openhands]"`', "`pip install cantus-agent[openhands]`", f"{PAGE}[docs/site/protocols/adapters.md]"),
    ("8", "bare requirement: channel page", "docs/site/channels/line.md", '"cantus-agent[serve]>=0.7.0"', "cantus-agent[serve]>=0.7.0", f"{PAGE}[docs/site/channels/line.md]"),
    ("8", "bare command: zh-tw page", "docs/site/zh-tw/quickstart-desktop.md", 'uv pip install "cantus-agent[tui]"', "uv pip install cantus-agent[tui]", f"{PAGE}[docs/site/zh-tw/quickstart-desktop.md]"),
    ("8", "single quotes: README", "README.md", '"cantus-agent[serve]==0.7.0"', "'cantus-agent[serve]==0.7.0'", f"{PAGE}[README.md]"),
    ("4", "rename an extra, en", "docs/site/model-providers.md", "daemon (OpenAI-compatible) | `openai`", "daemon (OpenAI-compatible) | `openia`", "test_every_extra_in_the_provider_table_is_declared[en]"),
    ("4", "rename an extra, zh-tw", "docs/site/zh-tw/model-providers.md", "daemon（OpenAI 相容） | `openai`", "daemon（OpenAI 相容） | `openia`", "test_every_extra_in_the_provider_table_is_declared[zh-tw]"),
    ("3", "old statement back, en", "docs/site/model-providers.md", "There is no `nvidia` extra", "There is no `nvidia`, `ollama` or `omlx` extra", "test_an_extra_the_page_calls_missing_is_not_declared[en]"),
    ("3", "old statement back, zh-tw", "docs/site/zh-tw/model-providers.md", "沒有 `nvidia` 這個 extra", OLD_ZH, "test_an_extra_the_page_calls_missing_is_not_declared[zh-tw]"),
]


def run(mutation: tuple[str, ...] | None) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)
        shutil.copytree(ROOT / "docs", copy / "docs", ignore=shutil.ignore_patterns("node_modules", "dist", "cache"))
        shutil.copytree(ROOT / "tests" / "docs", copy / "tests" / "docs")
        for name in ("README.md", "README.zhTW.md", "pyproject.toml", "tests/__init__.py"):
            shutil.copy(ROOT / name, copy / name)
        if mutation is not None:
            _, _, file, old, new, _ = mutation
            text = (copy / file).read_text(encoding="utf-8")
            assert text.count(old) == 1, f"{file}: {old!r} found {text.count(old)} times"
            (copy / file).write_text(text.replace(old, new), encoding="utf-8")
        # The docs conftest records `git status`, so the copy has to be a repository.
        subprocess.run(["git", "init", "-q"], cwd=copy, check=True)
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--no-cov", "-p", "no:cacheprovider", "--tb=short", CHECK],
            cwd=copy, capture_output=True, text=True,
        )
    out = done.stdout
    failed = re.findall(r"^FAILED \S+?::(.+?)(?: - .*)?$", out, flags=re.MULTILINE)
    tail = out.strip().splitlines()[-1].strip("= ")
    if mutation is None:
        return done.returncode == 0, tail
    expected = mutation[5]
    others = sorted({name.split("[")[0] for name in failed if not name.startswith(expected)})
    # Exit 1 means tests ran and some failed; an error in a fixture or import proves nothing.
    caught = done.returncode == 1 and " error" not in tail and any(name.startswith(expected) for name in failed)
    # The first assertion pytest prints under the heading of the named test.
    section = re.search(rf"^_+ {re.escape(expected)}.*? _+$(.*?)(?=^_{{3,}}|^=)", out, flags=re.DOTALL | re.MULTILINE)
    shown = re.findall(r"^E +(\S.*)$", section.group(1), flags=re.MULTILINE) if section else []
    detail = f"{tail}; expected {expected}" + (f"; also {', '.join(others)}" if others else "")
    return caught, detail + "".join(f"\n    E {line[:190]}" for line in shown[:3])


with ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(run, [None, *MUTATIONS]))
print("control (no change):", "PASS" if results[0][0] else "FAIL", "-", results[0][1])
for mutation, (caught, detail) in zip(MUTATIONS, results[1:], strict=True):
    print(f"row {mutation[0]} | {mutation[1]} | {'CAUGHT' if caught else 'NOT CAUGHT'} | {detail}")
sys.exit(0 if all(ok for ok, _ in results) else 1)
