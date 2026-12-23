"""Install commands on documentation pages work when pasted (ADR-0003).

Two rules: the first is about the name, the second (T-0048) about the quotes. The last
section compares the table and the sentence about missing extras in
``model-providers.md`` with ``pyproject.toml``; the rest of that page is not checked.

The package is imported as ``cantus`` and installed as ``cantus-agent``. The
two spellings are one character apart and only one of them works, so a page
that says ``pip install cantus[mlx]`` sends a reader to a different project on
PyPI. A third-party audit found the mix-up in 2026-09; this test is what stops
it coming back.

The name rule is deliberately blunt: inside a shell fence, the distribution is named
``cantus-agent`` — both after ``pip install`` and in front of an extras bracket,
which together cover the quoted, flagged and non-pip spellings of the same
command. It applies to both locales and to comment lines, because a reader
copies a commented command as readily as a bare one.

Two things are out of its scope by construction. Prose is not scanned, so a sentence
naming the importable package (``cantus``) still reads naturally. And the rule
cannot tell a command from its output, so a page quoting a traceback inside a
``console`` fence is checked like a command. The package's own gate messages
name ``cantus-agent`` (T-0036, ``tests/test_install_hints.py``), so quoting one
passes; a message that did not would be fixed, not this test loosened.

The quote rule reads every line of more pages, prose included: extras belong in
double quotes, because zsh takes a bare ``[serve]`` for a file pattern and Windows
``cmd.exe`` does not know single quotes. The name of an extra on its own is fine
outside a shell fence. The rule does not see:

- ``CHANGELOG.md``, which the two ``changelog.md`` pages only include;
- a command continued on a second line, or one whose installer it does not know
  (``uvx --from``), unless ``cantus-agent[`` is bare in a shell fence or has a version.

It also reports some lines that are right. No page has one today; examples are a
comment or program output in a shell fence that names an extra, a ``requirements.txt``
line, an escaped ``\\[``, and a sentence with a bare ``pip install`` and a Markdown link.
"""

from __future__ import annotations

import re

import pytest

from tests.docs.pages import IN_SCOPE_PAGES, ROOT, SHELL_INFOS, SITE, parse_page

# Two spellings of the same mistake; a line fails if either matches. The
# lookahead is what lets the correct name through — in ``cantus-agent[mlx]`` the
# only place ``cantus`` starts is followed by ``-agent``.
#
# The first covers ``pip install cantus`` with no extras at all, and tolerates
# the flags and quoting a real command carries (``pip install --upgrade
# "cantus[mlx]"``). The second catches an extras bracket after any installer at
# all, which is how ``uv add cantus[mlx]`` is caught.
_WRONG_INSTALL_NAME = re.compile(
    r"""pip[ ]install[ ]+(?:-[\w-]+[ ]+)*["']?cantus(?!-agent)"""
    r"""|(?<![\w.-])cantus(?!-agent)\["""
)

_LOCALES: tuple[str, ...] = ("", "zh-tw")


def install_name_problems(text: str, *, name: str) -> list[str]:
    """Every shell-fence line that installs the wrong distribution name.

    Args:
        text: Full markdown source of one page.
        name: How the page should be identified in a failure message.

    Returns:
        One ``path:line: text`` message per offending line, in document order.
        Comment lines are included: a reader copies those too.
    """
    problems: list[str] = []
    for fence in parse_page(text).fences:
        if not fence.is_shell:
            continue
        for offset, line in enumerate(fence.lines):
            if _WRONG_INSTALL_NAME.search(line):
                problems.append(
                    f"{name}:{fence.open_line + 1 + offset}: {line.strip()} "
                    f"— the distribution is `cantus-agent`, not `cantus`"
                )
    return problems


@pytest.mark.parametrize("locale", _LOCALES, ids=["en", "zh-tw"])
@pytest.mark.parametrize("page", IN_SCOPE_PAGES)
def test_in_scope_page_installs_the_distribution_by_its_real_name(
    page: str, locale: str
) -> None:
    """Both locales of every in-scope page, comment lines included."""
    relative = f"{locale}/{page}" if locale else page
    path = SITE / relative
    display = f"docs/site/{relative}"

    assert path.is_file(), f"page missing: {display}"
    assert install_name_problems(path.read_text(encoding="utf-8"), name=display) == []


# --- The check fails on the shapes it targets --------------------------------


def _page(info: str, body: str) -> str:
    return f"Prose.\n\n```{info}\n{body}\n```\n"


@pytest.mark.parametrize("info", sorted(SHELL_INFOS))
def test_the_check_rejects_the_wrong_name_in_every_shell_fence_kind(info: str) -> None:
    """``bash``, ``sh`` and ``console`` are all fences a reader copies from."""
    problems = install_name_problems(_page(info, "pip install cantus[mlx]"), name="p.md")

    assert len(problems) == 1
    assert problems[0].startswith("p.md:4: pip install cantus[mlx]")


def test_the_check_rejects_the_wrong_name_on_a_comment_line() -> None:
    """A commented command is still a command a reader will paste."""
    body = "# pip install cantus[openai]\npip install cantus-agent[openai]"

    problems = install_name_problems(_page("bash", body), name="p.md")

    assert len(problems) == 1
    assert "# pip install cantus[openai]" in problems[0]


def test_the_check_rejects_the_wrong_name_without_extras() -> None:
    """``pip install cantus`` alone is the same wrong distribution."""
    assert len(install_name_problems(_page("bash", "pip install cantus"), name="p.md")) == 1


@pytest.mark.parametrize(
    "command",
    [
        'pip install "cantus[mlx]"',
        "pip install --upgrade cantus[mlx]",
        "python -m pip install -U 'cantus[mlx]'",
        "uv add cantus[mlx]",
        "uv pip install cantus[mlx]",
    ],
    ids=["quoted", "flag", "flag-and-quote", "uv-add", "uv-pip"],
)
def test_the_check_rejects_the_wrong_name_however_the_command_is_spelled(
    command: str,
) -> None:
    """The same wrong distribution reaches PyPI whichever installer asks."""
    assert len(install_name_problems(_page("bash", command), name="p.md")) == 1


def test_the_check_accepts_the_real_distribution_name() -> None:
    body = (
        "uv pip install cantus-agent\n"
        'pip install "cantus-agent[serve]"\n'
        'pip install --upgrade "cantus-agent[mlx]"\n'
        'uv add "cantus-agent[openai]"  # Apple Silicon only\n'
        "import cantus  # the importable package keeps its own name\n"
    )

    assert install_name_problems(_page("bash", body), name="p.md") == []


def test_the_check_ignores_prose_outside_a_fence() -> None:
    """The importable package is spelled ``cantus``; prose may say so."""
    text = "Install with `pip install cantus[serve]` — but this is prose.\n"

    assert install_name_problems(text, name="p.md") == []


def test_the_check_ignores_a_python_fence() -> None:
    """Only shell fences are commands; a Python block that mentions the string
    is not something a reader runs in a terminal."""
    text = _page("python", 'HINT = "pip install cantus[serve]"')

    assert install_name_problems(text, name="p.md") == []


def test_the_check_reports_every_offending_line_not_just_the_first() -> None:
    body = "pip install cantus[mlx]\necho ok\npip install cantus[openai]"

    problems = install_name_problems(_page("bash", body), name="p.md")

    assert len(problems) == 2
    assert problems[0].startswith("p.md:4:")
    assert problems[1].startswith("p.md:6:")


# --- Extras are written in double quotes (T-0048) ----------------------------

# An installer, then its arguments up to a ``[`` that no double quote encloses. A
# backtick ends inline code; ``|``, ``;`` and ``&`` end a table cell or a command.
_UNQUOTED_COMMAND = re.compile(
    r"""\b(?:pip3?[ ]+install|uv[ ]+add|uv[ ]+tool[ ]+install|pipx[ ]+install)\b"""
    r"""(?:"[^"`]*"|[^"`|;&\[])*\["""
)

# The requirement alone, with a version. Pasted after an installer it stops zsh like
# any bare extra; with ``>=``, bash redirects the output to a file named after the
# version and installs without it, and says nothing.
_UNQUOTED_VERSIONED = re.compile(r"""(?<!")cantus-agent\[[^\]`]*\][ ]*[<>=!~]""")

# In a shell fence the name of an extra is taken for part of a command, whichever
# program installs it (``uvx --from cantus-agent[tui]``).
_UNQUOTED_IN_FENCE = re.compile(r"""(?<!")cantus-agent\[""")

_QUOTE_CHECKED_PAGES: tuple[str, ...] = (
    *sorted(path.relative_to(ROOT).as_posix() for path in SITE.rglob("*.md")),
    "docs/quickstart-desktop.md",
    "README.md",
    "README.zhTW.md",
)


def install_quote_problems(text: str, *, name: str) -> list[str]:
    """Every line of a page that breaks the quote rule of the module docstring.

    zsh reads the bare ``[serve]`` as a file pattern and stops with "no matches
    found"; Windows ``cmd.exe`` does not know single quotes.

    Args:
        text: Full markdown source of one page.
        name: How the page should be identified in a failure message.

    Returns:
        One ``path:line: text`` message per offending line, in document order.
    """
    in_shell_fence = {
        number
        for fence in parse_page(text).fences
        if fence.is_shell
        for number in range(fence.open_line + 1, fence.close_line)
    }
    return [
        f"{name}:{number}: {line.strip()} — put the requirement in double quotes"
        for number, line in enumerate(text.split("\n"), start=1)
        if _UNQUOTED_COMMAND.search(line)
        or _UNQUOTED_VERSIONED.search(line)
        or (number in in_shell_fence and _UNQUOTED_IN_FENCE.search(line))
    ]


@pytest.mark.parametrize("page", _QUOTE_CHECKED_PAGES)
def test_page_writes_extras_in_double_quotes(page: str) -> None:
    """The shell passes the page's extras on to the installer as they are written."""
    text = (ROOT / page).read_text(encoding="utf-8")

    assert install_quote_problems(text, name=page) == []


_FIXED_PAGES: tuple[str, ...] = (
    "README.md",
    "README.zhTW.md",
    "docs/quickstart-desktop.md",
    *(
        f"docs/site/{locale}{page}"
        for locale in ("", "zh-tw/")
        for page in (
            "quickstart-desktop.md",
            "model-providers.md",
            "protocols/adapters.md",
            "channels/discord.md",
            "channels/google-chat.md",
            "channels/line.md",
            "channels/telegram.md",
        )
    ),
)


def test_the_quote_check_covers_every_page_it_was_written_for() -> None:
    """The site pages are found by listing a folder, which could come back short."""
    assert set(_FIXED_PAGES) - set(_QUOTE_CHECKED_PAGES) == set()


@pytest.mark.parametrize(
    "line",
    [
        "pip install cantus-agent[serve]",
        "pip3 install cantus-agent[serve]",
        "uv pip install cantus-agent[serve]",
        "uv add cantus-agent[serve]",
        "uv tool install cantus-agent[tui]",
        "pipx install cantus-agent[tui]",
        "pip install --upgrade cantus-agent[serve]",
        "pip install -e .[dev]",
        "pip install cantus-agent[serve,tui]",
        "pip install cantus-agent[serve]>=0.7.0",
        "pip install 'cantus-agent[serve]'",
        'pip install "httpx" cantus-agent[serve]',
        "# pip install cantus-agent[serve]",
    ],
)
@pytest.mark.parametrize("shape", ["{}", "| x | `{}` |", "Run `{}` first."])
def test_the_quote_check_rejects_a_command_outside_double_quotes(line: str, shape: str) -> None:
    """In a fence, a table cell or inline code, whatever the installer."""
    shown = shape.format(line)
    text = _page("bash", shown) if shape == "{}" else f"Prose.\n\n\n{shown}\n"

    problems = install_quote_problems(text, name="p.md")

    assert problems == [f"p.md:4: {shown} — put the requirement in double quotes"]


@pytest.mark.parametrize("version", [">=0.7.0", " >=0.7.0", "==0.7.0", "~=0.7", "!=0.6.0", "<1"])
def test_the_quote_check_rejects_a_bare_requirement_with_a_version(version: str) -> None:
    line = f"- `cantus-agent[serve]{version}` installed."

    problems = install_quote_problems(f"Prose.\n{line}\n", name="p.md")

    assert problems == [f"p.md:2: {line} — put the requirement in double quotes"]


def test_the_quote_check_rejects_any_bare_extra_in_a_shell_fence() -> None:
    line = "uvx --from cantus-agent[tui] cantus tui"

    problems = install_quote_problems(_page("bash", line), name="p.md")

    assert problems == [f"p.md:4: {line} — put the requirement in double quotes"]


@pytest.mark.parametrize(
    "line",
    [
        'pip install "cantus-agent[serve]"',
        'uv pip install --upgrade "cantus-agent[serve]>=0.7.0"',
        '| `pip install "cantus-agent[mcp]"` | `list[str]` |',
        "| pip install cantus-agent | list[str] |",
        "pip install cantus-agent; echo list[str]",
        "pip install cantus-agent && echo list[str]",
        "`pip install cantus-agent` gives you `list[str]`.",
        "- `cantus-agent[serve]` wraps your agent.",
    ],
)
def test_the_quote_check_accepts_quoted_commands_and_other_brackets(line: str) -> None:
    assert install_quote_problems(f"{line}\n", name="p.md") == []


def test_the_quote_check_accepts_quoted_commands_in_a_shell_fence() -> None:
    body = 'uv pip install "cantus-agent[serve]>=0.7.0"\nuvx --from "cantus-agent[tui]" cantus tui'

    assert install_quote_problems(_page("bash", body), name="p.md") == []


# --- What model-providers.md says about extras (T-0048) ----------------------

_MODEL_PROVIDERS: dict[str, str] = {
    "docs/site/model-providers.md": r"There is no (.+?) extra",
    "docs/site/zh-tw/model-providers.md": r"沒有(.+?)這.*?extra",
}


def _declared_extras() -> set[str]:
    tomllib = pytest.importorskip("tomllib", reason="tomllib requires Python 3.11+")
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return set(config["project"]["optional-dependencies"])


@pytest.mark.parametrize("page", _MODEL_PROVIDERS, ids=["en", "zh-tw"])
def test_an_extra_the_page_calls_missing_is_not_declared(page: str) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")

    sentence = re.search(_MODEL_PROVIDERS[page], text)
    assert sentence is not None, f"{page}: the sentence about missing extras is gone"
    missing = set(re.findall(r"`([\w-]+)`", sentence.group(1)))

    assert "nvidia" in missing
    assert missing & _declared_extras() == set()


@pytest.mark.parametrize("page", _MODEL_PROVIDERS, ids=["en", "zh-tw"])
def test_every_extra_in_the_provider_table_is_declared(page: str) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")

    rows = re.findall(r"^\| `[\w-]+` \| [^|]+ \| `([\w-]+)` \|", text, flags=re.MULTILINE)

    assert len(rows) == 8
    assert set(rows) - _declared_extras() == set()
