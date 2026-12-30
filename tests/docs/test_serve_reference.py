"""The serve reference page and the quickstarts name what the code has (T-0042, TR-67, D44)."""

from __future__ import annotations

import json
import re

import pytest

pytest.importorskip("pydantic_settings")

from cantus.cli import _build_parser  # noqa: E402
from cantus.config import AuthMode, Settings  # noqa: E402
from tests.docs.pages import ROOT, SITE  # noqa: E402
from tests.docs.runner import verify_page  # noqa: E402

_ROW = re.compile(r"^\| `(?P<field>\w+)` \| `(?P<type>[^`]+)` \| `(?P<default>[^`]*)` \| \S")


def _as_written(default: object) -> str:
    """A field's default the way the table writes it."""
    if isinstance(default, AuthMode):
        return f"AuthMode.{default.name}"
    return json.dumps(default) if isinstance(default, str) else repr(default)


def _type_as_written(annotation: object) -> str:
    """A field's type the way the table writes it: no module names, `|` escaped for the table."""
    text = annotation.__name__ if isinstance(annotation, type) else str(annotation)
    if str(annotation).startswith("list["):
        text = str(annotation)
    return re.sub(r"\b(?:\w+\.)+", "", text).replace("|", r"\|")


@pytest.mark.parametrize("locale", ["", "zh-tw/"])
def test_the_configuration_table_has_every_settings_field_as_it_is(locale: str) -> None:
    text = (SITE / f"{locale}protocols/serve.md").read_text(encoding="utf-8")
    section = text.split("\n## Configuration\n", 1)[1].split("\n## ", 1)[0]
    # Every table row but the header and its rule; one that is not a field row must not hide.
    lines = [line for line in section.splitlines() if line.startswith("|")][2:]
    rows = [match for line in lines if (match := _ROW.match(line))]
    assert len(rows) == len(lines)

    table = [(row["field"], row["type"], row["default"]) for row in rows]

    assert sorted(table) == sorted(
        (
            name,
            _type_as_written(field.annotation),
            _as_written(field.get_default(call_default_factory=True)),
        )
        for name, field in Settings.model_fields.items()
        if not name.startswith("channel_")
    )


@pytest.mark.parametrize("locale", ["", "zh-tw/"])
def test_the_page_quotes_the_reserved_name_error_its_block_prints(locale: str) -> None:
    outcome = verify_page((SITE / "protocols/serve.md").read_text(encoding="utf-8"))
    assert outcome.run is not None, outcome.problems

    lines = outcome.run.stdout.splitlines()
    [error] = [line for line in lines if line.startswith("ValueError: Tool")]
    assert f"`{error}`" in (SITE / f"{locale}protocols/serve.md").read_text(encoding="utf-8")


def _serve_options() -> set[str]:
    """The long options of `cantus serve --help`, without `--help`."""
    parser = _build_parser()
    [commands] = [a for a in parser._actions if hasattr(a, "choices") and a.choices]
    serve = commands.choices["serve"]
    return {o for a in serve._actions for o in a.option_strings if o.startswith("--")} - {"--help"}


@pytest.mark.parametrize(
    "page",
    [
        SITE / "quickstart-desktop.md",
        SITE / "zh-tw/quickstart-desktop.md",
        ROOT / "docs/quickstart-desktop.md",
    ],
    ids=lambda path: path.relative_to(ROOT).as_posix(),
)
def test_the_quickstart_names_every_option_of_cantus_serve(page) -> None:
    text = page.read_text(encoding="utf-8")
    named = set(re.findall(r"--[a-z][a-z-]*[a-z]", text))

    options = _serve_options()

    assert len(options) >= 8
    assert options - named == set()


# --- the final sweep: TR-66's statements, in the wordings the pages used ------------------

_FORWARDS = re.compile(r"\b(ssh (?:[^`\n|]*\s)?-\w*L ?[^\s`|]*:[\d<][^`\n|]*)")
_SAFE_FORWARD = re.compile(r"ssh -o ExitOnForwardFailure=yes -L 127\.0\.0\.1:\d+:127\.0\.0\.1:\d+ \S+")


def test_every_command_that_forwards_a_port_is_the_safe_form() -> None:
    """T-0100. Without the option, or without the first address, ``ssh`` goes on when another program has the port."""
    records = [ROOT / "CHANGELOG.md", ROOT / "docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md"]
    pages = [path for path in SITE.rglob("*.md") if ".vitepress" not in path.parts]
    found = {path.relative_to(ROOT).as_posix(): _FORWARDS.findall(path.read_text(encoding="utf-8")) for path in [*pages, *records]}

    named = ["CHANGELOG.md", "docs/migrations/MIGRATION_v0.7.2_to_v0.7.3.md", *(f"docs/site/{page}" for page in ("tui.md", "zh-tw/tui.md", "protocols/serve.md", "zh-tw/protocols/serve.md"))]
    assert [name for name in named if not found[name]] == []
    assert [command for commands in found.values() for command in commands if not _SAFE_FORWARD.fullmatch(command)] == []


@pytest.mark.parametrize("page", ["protocols/serve.md", "zh-tw/protocols/serve.md"])
def test_the_row_on_a_forwarded_port_names_the_address_of_its_command(page: str) -> None:
    [row] = [line for line in (SITE / page).read_text(encoding="utf-8").splitlines() if line.startswith("| ") and _FORWARDS.search(line)]
    [port] = re.findall(r"-L 127\.0\.0\.1:(\d+):", row)
    assert row.count(f"`http://127.0.0.1:{port}`") == 1 and f'`allowed_origins=["http://127.0.0.1:{port}"]`' in row


@pytest.mark.parametrize(
    ("line", "found"),
    [("`ssh -L 9000:localhost:8765`", True), ("ssh -NL 9000:localhost:8765 a@b", True), ("ssh -L9000:localhost:8765 a@b", True), ("ssh -L 9000:my-host:8765 a@b", True), ("ssh -L <port>:localhost:8765 a@b", True), ("use `ssh -L` instead", False), ("`ssh -R`, `socat`", False)],
)
def test_the_search_for_forwards_finds_the_usual_spellings(line: str, found: bool) -> None:
    assert bool(_FORWARDS.search(line)) is found


_SWEPT = [
    "protocols/serve.md",
    "tui.md",
    "quickstart-desktop.md",
    "channels/line.md",
    "channels/telegram.md",
    "channels/discord.md",
]
_ENGLISH = [SITE / page for page in _SWEPT] + [ROOT / "docs/quickstart-desktop.md"]
_ZH_TW = [SITE / "zh-tw" / page for page in _SWEPT]
# The install and `cantus tui` statements are commands, so both locales share the pattern.
_OLD_INSTALL = re.compile(r"pip install (?:-\S+ )*['\"]?cantus\[")
_TUI_ON_A_TUNNEL = re.compile(
    r"cantus tui\b(?=[^\n`]*--url[ =]['\"]?https://)"
    r"(?![^\n`]*--auth-mode[ =](?:bearer|api-key))"
)
_STATEMENTS = {
    "documentation routes are public": (
        re.compile(r"\bstays? public\b"),
        re.compile("仍然公開"),
    ),
    "Host is not checked": (
        re.compile(r"does not check (?:this for you|[^.\n]*\bHost\b)"),
        re.compile("不會替你檢查"),
    ),
    "the old install command": (_OLD_INSTALL, _OLD_INSTALL),
    "cantus tui on a tunnel without auth": (_TUI_ON_A_TUNNEL, _TUI_ON_A_TUNNEL),
}


@pytest.mark.parametrize("statement", list(_STATEMENTS))
@pytest.mark.parametrize(
    ("pages", "locale"), [(_ENGLISH, 0), (_ZH_TW, 1)], ids=["en", "zh-tw"]
)
def test_no_swept_page_makes_the_old_statement(pages, locale: int, statement: str) -> None:
    pattern = _STATEMENTS[statement][locale]

    # A shell command continued with `\` is read as one line.
    texts = {page: re.sub(r"\\\n\s*", "", page.read_text(encoding="utf-8")) for page in pages}
    found = {page.relative_to(ROOT).as_posix(): m[0] for page, text in texts.items()
             if (m := pattern.search(text))}

    assert found == {}


def test_the_sweep_sees_the_spellings_of_the_two_commands() -> None:
    for old in ("pip install cantus[tui]", "pip install -U 'cantus[tui]'"):
        assert _OLD_INSTALL.search(old), old
    assert not _OLD_INSTALL.search('pip install -U "cantus-agent[tui]"')
    for url in ("--url https://x.example", "--url=https://x.example", '--url "https://x.example"'):
        assert _TUI_ON_A_TUNNEL.search(f"cantus tui {url}"), url
        assert _TUI_ON_A_TUNNEL.search(f"cantus tui {url} --auth-mode none"), url
        assert not _TUI_ON_A_TUNNEL.search(f"cantus tui {url} --auth-mode bearer"), url
