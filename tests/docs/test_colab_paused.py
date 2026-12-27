"""Colab comes last and is marked paused, and the interactive manual is off the site (T-0073).

The version below is the one Colab users stay on. A release does not move it: change it here only
together with the decision to support Colab again.
"""

from __future__ import annotations

import json
import re

import pytest

from tests.docs.pages import ROOT, SITE

COLAB_VERSION = "0.7.1"
PIN = f"cantus-agent=={COLAB_VERSION}"
# "Versions after 0.7.1 are not supported on Colab", in either language.
_AFTER = re.compile(rf"after {re.escape(COLAB_VERSION)} are not supported|{re.escape(COLAB_VERSION)} 之後的.*不支援")
CONFIG = SITE / ".vitepress/config.ts"
LOCALES = pytest.mark.parametrize("prefix", ["", "zh-tw/"], ids=["en", "zh-tw"])

# Each page where a reader starts, and the words that say Colab is paused.
_START_PAGES = {
    "docs/site/quickstart.md": "Colab support is paused",
    "docs/site/zh-tw/quickstart.md": "Colab 暫停支援",
    "README.md": "Colab support is paused",
    "README.zhTW.md": "Colab 目前暫停支援",
    "notebooks/README.md": "Colab support is paused",
    "llms.txt": "Colab support is paused",
}


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_colab_is_the_last_entry_of_getting_started() -> None:
    group = re.search(r"text: 'Getting Started',\s+items: \[(.*?)\n      \]", CONFIG.read_text(encoding="utf-8"), re.S)
    assert group is not None
    links = re.findall(r"link: `\$\{base\}/([\w-]+)`", group.group(1))

    assert len(links) >= 6
    assert group.group(1).count("text:") == len(links)
    assert links[-1] == "quickstart"


def test_the_navigation_quickstart_opens_the_model_api_page() -> None:
    config = CONFIG.read_text(encoding="utf-8")

    assert re.findall(r"text: 'Quickstart', link: `\$\{base\}/([\w-]+)`", config) == ["quickstart-providers"]


@LOCALES
def test_the_first_home_button_is_the_model_api_page_and_none_is_colab(prefix: str) -> None:
    links = re.findall(r"^      link: (\S+)$", _read(f"docs/site/{prefix}index.md"), re.M)

    assert links[0] == f"/{prefix}quickstart-providers"
    assert f"/{prefix}quickstart" not in links


@pytest.mark.parametrize("path", ["docs/site/.vitepress/config.ts", "docs/site/index.md", "docs/site/zh-tw/index.md"])
def test_the_site_does_not_call_itself_colab_first(path: str) -> None:
    assert not re.search(r"Colab[- ]first|Colab 優先", _read(path))


@pytest.mark.parametrize("path", _START_PAGES)
def test_a_start_page_says_before_any_code_that_colab_is_paused_and_which_version_to_use(path: str) -> None:
    top = _read(path).split("```", 1)[0]
    lines = [line for line in top.splitlines() if _START_PAGES[path] in line]

    assert len(lines) == 1
    assert PIN in lines[0]
    assert _AFTER.search(lines[0])


@pytest.mark.parametrize(("path", "words"), [("README.md", "Colab support is paused"), ("README.zhTW.md", "Colab 暫停支援")])
def test_the_colab_section_of_the_readme_opens_with_the_same_note(path: str, words: str) -> None:
    section = _read(path).split("\n## Google Colab", 1)[1]
    note = next(line for line in section.splitlines()[1:] if line)

    assert note.startswith("> ")
    assert words in note
    assert PIN in note
    assert _AFTER.search(note)


@pytest.mark.parametrize("path", ["docs/site/quickstart.md", "docs/site/zh-tw/quickstart.md"])
def test_the_known_limitation_stands_next_to_the_colab_note(path: str) -> None:
    quotes = [line for line in _read(path).split("```", 1)[0].splitlines() if line.startswith("> ")]

    assert len(quotes) == 2
    assert PIN in quotes[0]
    assert "OQ-015" in quotes[1]


@pytest.mark.parametrize(
    ("path", "desktop", "providers"),
    [("README.md", "## Desktop", "## Multi-provider"), ("README.zhTW.md", "## 桌面", "## 多 provider")],
    ids=["en", "zh-tw"],
)
def test_the_readme_puts_colab_behind_every_other_way_to_start(path: str, desktop: str, providers: str) -> None:
    text = _read(path)
    headings = ("## Install", desktop, "## Serve Quickstart", providers, "## Google Colab")
    places = [text.index(f"\n{heading}") for heading in headings]

    assert places == sorted(places)
    assert "colab.research.google.com" not in text[: places[-1]]


@pytest.mark.parametrize("path", ["README.md", "README.zhTW.md", "notebooks/README.md", "llms.txt"])
def test_every_colab_link_opens_the_version_the_note_names(path: str) -> None:
    refs = re.findall(r"colab\.research\.google\.com/github/schola-cantorum/cantus/blob/([^/]+)/", _read(path))

    assert refs
    assert set(refs) == {f"v{COLAB_VERSION}"}


def test_the_student_notebook_installs_the_version_the_note_names() -> None:
    cells = json.loads(_read("notebooks/task_template.ipynb"))["cells"]
    source = "\n".join("".join(cell["source"]) for cell in cells)

    assert re.findall(r'^cantus_version = "([^"]+)"', source, re.M) == [f"v{COLAB_VERSION}"]


def test_nothing_puts_the_interactive_manual_on_the_site() -> None:
    # changelog.md only includes CHANGELOG.md, whose 0.6.0 section names the old address.
    sources = [CONFIG, ROOT / "package.json", *(p for p in SITE.rglob("*.md") if ".vitepress" not in p.parts)]
    assert len(sources) > 50

    manual = re.compile(r"\binteractive/|/interactive\b|cantus-manual")
    assert [str(p.relative_to(ROOT)) for p in sources if manual.search(p.read_text(encoding="utf-8"))] == []
    assert "sync_interactive" not in _read("package.json")
    assert not (SITE / "public/interactive").exists()
