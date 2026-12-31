"""T-0089, rows 1 to 10: what a page or a record says is taken out, one by one, and its test has to fail.

Everything runs in this process on changed copies of the texts in memory; no file changes. Each word that a test looks
for is (a) taken out and (b) left in a comment only. Then come changes of other kinds, and all tests without a change.

usage, from the repository root: .venv/bin/python <this file> > mutations-records.txt
"""

import pathlib
import re
import subprocess
import sys

sys.path.insert(0, ".")
import tests.docs.test_migration_guide_0_7_3 as guide
import tests.docs.test_release_records as records
import tests.docs.test_tui_page as pages
import tests.docs.test_version_sentences as versions
import tests.test_guardrail_config as adr

ROOT, LOG, G = records.ROOT, "CHANGELOG.md", "docs/migrations/" + records.GUIDE_0_7_3.name
SHOWN, read_text = {}, pathlib.Path.read_text


def patched(self, *args, **kwargs):
    text = read_text(self, *args, **kwargs)
    try:
        name = self.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return text
    return SHOWN.get(name, lambda old: old)(text)


pathlib.Path.read_text = patched


def fails(test, *args):
    try:
        test(*args)
    except (AssertionError, SystemExit) as error:  # the parser ends with the second
        return " ".join((str(error) or f"{type(error).__name__}, without a message").split())[:150]
    return ""


def without(word, comment=False):
    pattern = re.compile(r"\s+(?:> ?)?".join(re.escape(part) for part in word.split()))

    def change(text):
        new = pattern.sub(lambda _: f"<!-- {word} -->" if comment else "", text)
        assert new != text, f"not found: {word}"
        return new

    return change


def elsewhere(word):
    """Out of its place, and at the end of the section of the CHANGELOG or of the guide."""

    def change(text):
        new = without(word)(text)
        end = new.index("\n## 🐛 [0.7.2]") if "\n## 🐛 [0.7.2]" in new else len(new)
        return f"{new[:end]}\n\n## Elsewhere\n\n{word}\n{new[end:]}"

    return change


def swap(old, new):
    def change(text):
        assert text.count(old) >= 1, old
        return text.replace(old, new, 1)

    return change


found, tests = [], []


def mutate(row, what, file, change, test, *args):
    SHOWN.clear()
    SHOWN[file] = change
    found.append((row, what, fails(test, *args)))
    SHOWN.clear()
    if (test, args) not in tests:
        tests.append((test, args))


def words_out(row, file, words, test, *args):
    for word in words:
        mutate(row, f"{file}: {args[-1]}: {word[:60]!r} is gone", file, without(word), test, *args)
        mutate(row, f"{file}: {args[-1]}: {word[:60]!r} in a comment only", file, without(word, True), test, *args)
        if test is not records.test_the_introduction_says_what_a_teacher_needs:
            mutate(row, f"{file}: {args[-1]}: {word[:60]!r} stands elsewhere only", file, elsewhere(word), test, *args)


for item, (entry, zh, en) in records.ITEMS_0_7_3.items():
    words_out("3, 4", LOG, zh, records.test_the_changelog_names_every_item_of_tr_72, item)
    words_out("3, 4", G, en, records.test_the_guide_names_every_item_of_tr_72, item)
    mutate("3, 4", f"{LOG}: {item}: no link to {entry}", LOG, lambda text, entry=entry: text.replace(f"[{entry}](docs/migrations/{records.GUIDE_0_7_3.name}", "[X9]("), records.test_the_changelog_names_every_item_of_tr_72, item)
    mutate("3", f"{G}: {entry} has no heading", G, lambda text, entry=entry: re.sub(rf"^### (.*) \({entry}\)$", r"**\1**", text, flags=re.M), records.test_no_two_items_share_an_entry)
for record, risks in records.RISKS_0_7_3.items():
    for risk, words in risks.items():
        words_out("4", LOG if record == LOG else G, words, records.test_the_record_names_every_risk_that_stays, record, risk)
for record, words in records.INTRODUCTION_0_7_3.items():
    words_out("4", LOG if record == LOG else G, words, records.test_the_introduction_says_what_a_teacher_needs, record)
# T-0090, T-0094, T-0097.
for word in records.SECURITY_0_7_3:
    for comment in (False, True):
        mutate("4", f"{LOG}: under a bullet: {word[:60]!r} {'in a comment only' if comment else 'is gone'}", LOG, without(word, comment), records.test_the_security_section_keeps_what_stands_under_its_bullets)
for page, words in records.MEMORY_FILE_PAGES.items():
    for word in words:
        for comment in (False, True):
            mutate("8", f"{page}: {word[:60]!r} {'in a comment only' if comment else 'is gone'}", page, without(word, comment), records.test_the_memory_page_says_how_to_change_a_file, page)
for page, (start, *words) in pages._OTHER_WAYS_OUT.items():
    for word in words:
        mutate("8", f"{page}: {word[:60]!r} is gone", page, without(word), pages.test_the_other_ways_out_of_a_token_are_told_where_they_begin, page)

for page, words in pages._SAID_SINCE_T_0089.items():
    for word in words:
        mutate("8", f"{page}: {word[:60]!r} is gone", page, without(word), pages.test_what_a_reader_of_an_older_version_needs_is_told, page)
DISCORD = "docs/site/zh-tw/channels/discord.md"
mutate("8", "a page says `after 0.7.2` again", DISCORD, swap("從 0.7.3 起，這一行", "0.7.2 之後的版本，這一行"), versions.test_no_page_speaks_of_the_release_after_0_7_1)
SERVE, FIRST = "docs/site/protocols/serve.md", "If your computer uses a proxy, first do what the last paragraph under [enabling api-key](#enabling-api-key) says"
mutate("8", "the word on proxies is not in front of the first curl", SERVE, without(FIRST), pages.test_the_word_on_proxies_comes_before_the_first_curl_with_a_token, SERVE)
mutate("4", "a version in I1 is not that of pyproject.toml", G, swap("`groq>=0.13`", "`groq>=0.12`"), records.test_the_versions_in_the_guide_are_those_of_the_project)
NAME = records.GUIDE_0_7_3.name
mutate("1", "the README does not name the guide", "README.md", without(NAME), records.test_every_migration_guide_is_linked_from_the_readme, "README.md")
mutate("1", "the Chinese README does not name the guide", "README.zhTW.md", without(NAME), records.test_every_migration_guide_is_linked_from_the_readme, "README.zhTW.md")
mutate("1", "the index names the guide before", "docs/README.md", lambda text: text.replace("v0.7.2_to_v0.7.3", "v0.7.1_to_v0.7.2"), records.test_the_docs_index_names_the_newest_guide_as_most_recent)
link = records.test_the_changelog_links_into_guides_that_exist_at_headings_that_exist
mutate("2", "an anchor that does not exist", LOG, swap("only-with-a-flag-c1)", "only-with-a-flag-c9)"), link, records.GUIDE_0_7_3)
mutate("2", "a second section links the guide", LOG, swap("## 🐛 [0.7.2] - 2026-12-27\n", f"## 🐛 [0.7.2] - 2026-12-27\n\nx docs/migrations/{NAME}\n"), link, records.GUIDE_0_7_3)
mutate("2", "a pull request without an address", LOG, swap("[#153]: https", "[#999]: https"), records.test_every_pull_request_the_changelog_names_has_its_address)
mutate("5", "an entry has another kind", G, swap("<!-- guide:prose: the address stays the same, there is no code to change -->", "<!-- guide:exempt: needs a server on another computer, and draws there -->\n```bash\nx\n```"), guide.test_every_entry_is_of_the_kind_it_was_planned_as)
mutate("5", "a heading differs from the index", G, swap("### An unknown `auth_mode`", "### An odd `auth_mode`"), guide.test_the_guide_follows_the_format)
mutate("5", "a link to a page that does not exist", G, swap("../site/protocols/serve.md", "../site/protocols/served.md"), guide.test_links_to_other_pages_go_to_headings_that_exist)
mutate("6", "a before block prints something else", G, swap('ValueError: auth_mode has to be "none"', 'ValueError: auth_mode can be "none"'), guide.test_the_blocks_of_an_entry_end_and_print_as_the_guide_says, "N3")
mutate("6", "an after block prints something else", G, lambda text: text[: (at := text.index("(N3)\n", text.index("### An unknown")))] + text[at:].replace("built\n```\n\n### `Fetch", "made\n```\n\n### `Fetch"), guide.test_the_blocks_of_an_entry_end_and_print_as_the_guide_says, "N3")
mutate("6", "an after block ends with status 1", G, swap('auth_mode="bearer", allow_token_over_http=True)\nprint', 'auth_mode="bearer")\nprint'), guide.test_the_blocks_of_an_entry_end_and_print_as_the_guide_says, "N1")


class Patch:
    def setattr(self, where, name, value):
        setattr(where, name, value)


mutate("7", "the command in C1 has a wrong option", G, lambda text: text.replace("--allow-token-over-http\n```\n\n- **When", "--allow-tokens\n```\n\n- **When"), guide.test_every_command_for_a_dashboard_is_one_that_works, Patch())
ADR = "docs/adr/0020-no-token-over-http-by-default.md"
check = adr.test_every_adr_declares_a_status_and_every_accepted_adr_has_a_citing_control
mutate("10", "the ADR names a file that does not exist", ADR, lambda text: text.replace("test_no_token_over_http.py", "test_no_tokens.py").replace("test_which_server.py", "x.py").replace("test_this_machine.py", "y.py"), check, ROOT / ADR)
mutate("10", "the test does not cite the ADR", "tests/tui/test_no_token_over_http.py", without("ADR-0020"), check, ROOT / ADR)

controls = [(test.__name__, args, fails(test, *args)) for test, args in tests]
commit = subprocess.run(["git", "describe", "--always", "--dirty", "--abbrev=9"], capture_output=True, text=True).stdout.strip()
print(f"commit {commit}, Python {sys.version.split()[0]}\n")
for row, what, said in found:
    print(f"{'caught' if said else 'SURVIVED':9} row {row:5} {what}\n{'':10}{said}")
bad = [one for one in controls if one[2]]
print(f"\n{sum(bool(one[2]) for one in found)} of {len(found)} caught; {len(controls) - len(bad)} of {len(controls)} controls pass", *bad, sep="\n")
