"""The serve reference page and the quickstarts name what the code has (T-0042, TR-67, D44)."""

from __future__ import annotations

import json
import re

import pytest

pytest.importorskip("pydantic_settings")

from cantus.cli import _build_parser  # noqa: E402
from cantus.config import AuthMode, Settings  # noqa: E402
from tests.docs.pages import ROOT, SITE  # noqa: E402

_ROW = re.compile(r"^\| `(?P<field>\w+)` \| (?:[^|]|\\\|)+ \| `(?P<default>[^`]*)` \| \S")


def _as_written(default: object) -> str:
    """A field's default the way the table writes it."""
    if isinstance(default, AuthMode):
        return f"AuthMode.{default.name}"
    return json.dumps(default) if isinstance(default, str) else repr(default)


@pytest.mark.parametrize("locale", ["", "zh-tw/"])
def test_the_configuration_table_has_every_settings_field_with_its_default(locale: str) -> None:
    text = (SITE / f"{locale}protocols/serve.md").read_text(encoding="utf-8")
    section = text.split("\n## Configuration\n", 1)[1].split("\n## ", 1)[0]
    rows = [match for line in section.splitlines() if (match := _ROW.match(line))]

    table = [(row["field"], row["default"]) for row in rows]

    assert sorted(table) == sorted(
        (name, _as_written(field.get_default(call_default_factory=True)))
        for name, field in Settings.model_fields.items()
        if not name.startswith("channel_")
    )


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
