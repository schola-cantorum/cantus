"""MarkdownMemory — file-backed memory with frontmatter chunks and path safety."""

from __future__ import annotations

import os
import random
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from cantus.protocols.memory import Turn
from cantus.protocols.memory_markdown import MarkdownMemory


# --- Task 2.1: path safety ---------------------------------------------


def test_path_traversal_rejected(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="path traversal"):
        MarkdownMemory("../../etc/passwd")


@pytest.mark.parametrize(
    "bad_path",
    [
        "/etc/shadow",
        "/sys/kernel/something",
        "/proc/self/mem",
        "/dev/null",
        "/root/.ssh/id_rsa",
    ],
)
def test_system_path_rejected(bad_path):
    with pytest.raises(ValueError, match="system path"):
        MarkdownMemory(bad_path)


def test_safe_path_accepted(tmp_path):
    m = MarkdownMemory(tmp_path / "memo.md")
    assert isinstance(m, MarkdownMemory)


def test_symlink_to_system_path_rejected(tmp_path):
    symlink = tmp_path / "malicious-memo.md"
    try:
        symlink.symlink_to("/etc/passwd")
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks not supported on this platform")
    with pytest.raises(ValueError, match="system path"):
        MarkdownMemory(symlink)


def test_fifo_socket_block_device_rejected(tmp_path):
    """At least one of FIFO / unix socket on this platform must be rejected.

    Block-device paths cannot be created at test time; they are covered
    by the system-path branch because the only block devices on POSIX
    live under `/dev` and are caught by the system-root check earlier.
    """
    tested_one = False

    # FIFO branch
    fifo_path = tmp_path / "fifo.md"
    try:
        os.mkfifo(str(fifo_path))
    except (AttributeError, OSError):
        pass
    else:
        with pytest.raises(ValueError, match="unsafe file type"):
            MarkdownMemory(fifo_path)
        tested_one = True

    # Unix domain socket branch — use a short path under /tmp because
    # POSIX socket addresses cap at ~104 chars on macOS and pytest's
    # tmp_path often blows the budget.
    sock_path = Path("/tmp") / "cs.sock"
    try:
        if sock_path.exists():
            sock_path.unlink()
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(str(sock_path))
    except (AttributeError, OSError):
        s = None
    if s is not None:
        try:
            with pytest.raises(ValueError, match="unsafe file type"):
                MarkdownMemory(sock_path)
            tested_one = True
        finally:
            s.close()
            try:
                sock_path.unlink()
            except OSError:
                pass

    if not tested_one:
        pytest.skip("Neither FIFO nor Unix socket creation supported here")


def test_windows_unc_rejected():
    with pytest.raises(ValueError, match="path traversal"):
        MarkdownMemory("\\\\server\\share\\foo.md")
    with pytest.raises(ValueError, match="path traversal"):
        MarkdownMemory("//server/share/foo.md")


# --- Task 2.2: round-trip + recall behaviour ---------------------------


def test_round_trip_one_turn(tmp_path):
    p = tmp_path / "memo.md"
    m = MarkdownMemory(p)
    m.remember(Turn(user="q", assistant="a"))

    turns = m.recall("q")
    assert len(turns) == 1
    assert turns[0].user == "q"
    assert turns[0].assistant == "a"

    # File exists and begins with a YAML frontmatter block
    text = p.read_text(encoding="utf-8")
    assert text.startswith("---\n")


def test_recall_missing_file_returns_empty(tmp_path):
    p = tmp_path / "nonexistent.md"
    m = MarkdownMemory(p)
    assert m.recall("anything") == []
    # Cold recall must NOT create the file.
    assert not p.exists()


def test_frontmatter_keys(tmp_path):
    p = tmp_path / "memo.md"
    m = MarkdownMemory(p)
    m.remember(Turn(user="hello", assistant="world"))

    text = p.read_text(encoding="utf-8")
    for key in ("timestamp", "type", "user", "assistant"):
        assert f"{key}:" in text, f"missing frontmatter key: {key}"


def test_recall_top_k_default_10(tmp_path):
    p = tmp_path / "memo.md"
    m = MarkdownMemory(p)
    for i in range(15):
        m.remember(Turn(user=f"q{i:02d}", assistant="a"))
    out = m.recall("q")
    assert len(out) == 10
    assert [t.user for t in out] == [f"q{i:02d}" for i in range(10)]


def test_recall_top_k_custom(tmp_path):
    p = tmp_path / "memo.md"
    m = MarkdownMemory(p, top_k=3)
    for q in ("q1", "q2", "q3", "q4", "q5"):
        m.remember(Turn(user=q, assistant="a"))
    out = m.recall("q")
    assert len(out) == 3
    assert [t.user for t in out] == ["q1", "q2", "q3"]


def test_recall_returns_in_file_order(tmp_path):
    p = tmp_path / "memo.md"
    m = MarkdownMemory(p)
    expected = ["first", "second", "third"]
    for user in expected:
        m.remember(Turn(user=user, assistant="ans"))
    out = m.recall("")
    assert [t.user for t in out] == expected


# --- What is stored is what is read ------------------------------------


def _block(user, assistant, text):
    """One turn as cantus 0.7.2 wrote it: the JSON lines, then ``text`` as it stood in the file."""
    return (
        "---\n"
        "timestamp: null\n"
        'type: "assistant"\n'
        f"user: {user}\n"
        f"assistant: {assistant}\n"
        "---\n"
        f"{text}\n"
        "\n"
    )


def _memory(tmp_path, content, *, line_end="\n", top_k=10**9):
    path = tmp_path / "memo.md"
    path.write_bytes(content.replace("\n", line_end).encode("utf-8"))
    return MarkdownMemory(path, top_k=top_k)


def _pairs(turns):
    return [(turn.user, turn.assistant) for turn in turns]


FIRST = _block('"first"', '"a"', "    a")
LAST = _block('"last"', '"z"', "    z") + _block('"very last"', '"zz"', "    zz")
LAST_PAIRS = [("last", "z"), ("very last", "zz")]


@pytest.mark.parametrize("line_end", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize(
    ("answer", "block"),
    [
        (
            "x\r---\ry",
            _block('"second"', r'"x\r---\ry"', "    x\r---\ry"),
        ),
        (
            'x\r---\ruser: "F"\rassistant: "I"\r---\r---\ruser: "G"\rassistant: "J"\r---\ry',
            _block(
                '"second"',
                r'"x\r---\ruser: \"F\"\rassistant: \"I\"\r---\r---\ruser: \"G\"\rassistant: \"J\"\r---\ry"',
                '    x\r---\ruser: "F"\rassistant: "I"\r---\r---\ruser: "G"\rassistant: "J"\r---\ry',
            ),
        ),
        (
            "x\r---\ruser: 5\r---\ry",
            _block('"second"', r'"x\r---\ruser: 5\r---\ry"', "    x\r---\ruser: 5\r---\ry"),
        ),
    ],
    ids=["later-turns", "made-up-turns", "wrong-kind"],
)
def test_an_old_file_with_a_carriage_return_in_an_answer(tmp_path, answer, block, line_end):
    memory = _memory(tmp_path, FIRST + block + LAST, line_end=line_end)

    assert _pairs(memory.recall("")) == [("first", "a"), ("second", answer), *LAST_PAIRS]


def test_every_line_of_an_answer_is_indented_in_the_file(tmp_path):
    memory = MarkdownMemory(tmp_path / "memo.md")

    memory.remember(Turn(user="q", assistant="one\rtwo\r\nthree\nfour\r"))

    expected = (
        "---\n"
        "timestamp: null\n"
        'type: "assistant"\n'
        'user: "q"\n'
        r'assistant: "one\rtwo\r\nthree\nfour\r"' + "\n"
        "---\n"
        "    one\n"
        "    two\n"
        "    three\n"
        "    four\n"
        "    \n"
        "\n"
    )
    assert memory.path.read_bytes() == expected.replace("\n", os.linesep).encode("utf-8")


# An answer that looks like fields. Its lines stand indented in the file, and no "\r" is needed.
FIELDS = 'user: "F"\nassistant: "I"'
FIELDS_JSON = r'"user: \"F\"\nassistant: \"I\""'
FIELDS_TEXT = '    user: "F"\n    assistant: "I"'


def test_a_byte_order_mark_costs_no_turn(tmp_path):
    """Some editors on Windows put one at the start of a file."""
    turns = [_block(f'"{n}"', FIELDS_JSON, FIELDS_TEXT) for n in (1, 2, 3)]
    memory = _memory(tmp_path, "\ufeff" + "".join(turns))

    assert _pairs(memory.recall("")) == [("1", FIELDS), ("2", FIELDS), ("3", FIELDS)]


@pytest.mark.parametrize("indent", ["    ", "\t"], ids=["as-written", "tabs-by-an-editor"])
def test_a_typed_rule_makes_no_text_into_a_turn(tmp_path, indent):
    text = ("    b\n---\n" + FIELDS_TEXT).replace("    ", indent)
    memory = _memory(tmp_path, FIRST + _block('"second"', '"b"', text) + LAST)

    found = _pairs(memory.recall(""))

    assert "F" not in [user for user, _ in found]
    assert found[:2] == [("first", "a"), ("second", "b")]


def test_a_typed_rule_hides_no_later_turn(tmp_path):
    memory = _memory(
        tmp_path, FIRST + _block('"second"', '"b"', "    b\n---\n" + FIELDS_TEXT) + LAST
    )

    assert _pairs(memory.recall("")) == [("first", "a"), ("second", "b"), *LAST_PAIRS]


def test_hidden_turns_come_back_from_a_file_that_an_editor_has_saved(tmp_path):
    """The editor has turned the lone "\\r" of an old answer into line ends."""
    second = _block('"second"', r'"x\r---\ry"', "    x\n---\ny")
    memory = _memory(tmp_path, FIRST + second + LAST)

    assert _pairs(memory.recall("")) == [("first", "a"), ("second", "x\r---\ry"), *LAST_PAIRS]


@pytest.mark.parametrize(
    ("user", "assistant"),
    [("5", '"b"'), ('"q"', "5"), ("[1]", '"b"'), ('"q"', '{"a": 1}')],
    ids=["user-number", "assistant-number", "user-list", "assistant-object"],
)
def test_a_block_with_a_field_of_the_wrong_kind_is_skipped(tmp_path, user, assistant):
    memory = _memory(tmp_path, FIRST + _block(user, assistant, "    b") + LAST)

    # "z" is in no user, so the comparison has to look at each answer.
    assert _pairs(memory.recall("z")) == LAST_PAIRS
    assert _pairs(memory.recall("")) == [("first", "a"), *LAST_PAIRS]


@pytest.mark.parametrize("value", ["9" * 5000, "[" * 200_000], ids=["digits", "brackets"])
def test_a_block_with_a_field_that_json_gives_up_on_is_skipped(tmp_path, value):
    memory = _memory(tmp_path, FIRST + _block(value, '"b"', "    b") + LAST)

    assert _pairs(memory.recall("")) == [("first", "a"), *LAST_PAIRS]


@pytest.mark.parametrize("depth", [10_000, 50_000, 100_000])
def test_a_block_with_a_type_nested_too_deep_is_skipped(tmp_path, depth):
    """Python 3.14 reads some of these as JSON and gives up when it writes them in a message."""
    value = "[" * depth + "]" * depth
    block = _block('"q"', '"b"', "    b").replace('"assistant"\n', value + "\n")
    memory = _memory(tmp_path, FIRST + block + LAST)

    assert _pairs(memory.recall("")) == [("first", "a"), *LAST_PAIRS]


@pytest.mark.parametrize(
    "turn",
    [
        Turn(user='x\n---\nuser: "F"\n---\r---\r', assistant="a"),
        Turn(user="q", assistant="a", type="user"),
        Turn(
            user="q",
            assistant="a",
            timestamp=datetime(2026, 12, 29, 8, 30, tzinfo=timezone(timedelta(hours=8))),
        ),
    ],
    ids=["user", "type", "timestamp"],
)
def test_every_field_is_read_as_it_was_stored(tmp_path, turn):
    memory = MarkdownMemory(tmp_path / "memo.md")

    memory.remember(turn)

    assert memory.recall("") == [turn]


PLAIN = _block('"q"', '"a\\nb"', "    a\n    b")
PLAIN_FIELDS = 'timestamp: null\ntype: "assistant"\nuser: "q"\nassistant: "a\\nb"\n'


@pytest.mark.parametrize(
    ("content", "user"),
    [
        (PLAIN.replace("\n", "\r\n"), "q"),
        (PLAIN.replace("\n", "\r\r\n"), "q"),
        (PLAIN.replace("---\n", "---\n\n").replace("type:", "\ntype:"), "q"),
        (PLAIN.replace("timestamp:", "note: mine\ntimestamp:"), "q"),
        (
            PLAIN.replace(
                PLAIN_FIELDS,
                'assistant: "a\\nb"\nuser: "q"\ntype: "assistant"\ntimestamp: null\n',
            ),
            "q",
        ),
        (PLAIN.replace("\nuser:", "\n  user:").replace("\nassistant:", "\n  assistant:"), "q"),
        (PLAIN.replace("\nuser:", "\n   user:").replace("\nassistant:", "\n   assistant:"), "q"),
        (PLAIN.replace('user: "q"', "user: null"), ""),
        (PLAIN.replace('user: "q"', "user: plain words"), "plain words"),
        (PLAIN.replace("timestamp: null", "timestamp: 5"), "q"),
        (PLAIN.replace("\nassistant:", "\n--- \nassistant:"), "q"),
    ],
    ids=[
        "crlf",
        "cr-crlf",
        "blank-lines",
        "a-note-first",
        "another-order",
        "indented-by-two",
        "indented-by-three",
        "user-null",
        "user-without-quotes",
        "timestamp-number",
        "dashes-and-a-space",
    ],
)
def test_a_file_that_a_person_has_edited(tmp_path, content, user):
    memory = _memory(tmp_path, content + LAST)

    assert _pairs(memory.recall("")) == [(user, "a\nb"), *LAST_PAIRS]


def test_a_block_with_a_user_alone(tmp_path):
    memory = _memory(tmp_path, '---\nuser: "q"\n---\n\n' + LAST)

    assert _pairs(memory.recall("")) == [("q", ""), *LAST_PAIRS]


def test_a_header_of_ones_own_costs_no_turn(tmp_path):
    """As long as no line after it begins with ``user:`` or ``assistant:``."""
    memory = _memory(tmp_path, "---\ntitle: my notes\n---\n\nSome words.\n\n" + LAST)

    assert _pairs(memory.recall("")) == LAST_PAIRS


# Pieces that a careless reader or writer trips over.
PIECES = (
    ["\r", "\n", "\r\n", "---", "\n---\n", "\r---\r", " ", "    ", "a", "電", '"', "\\", "\x85"]
    + ["\u2028", "\x0b", "\x1c", "\x00", "\ufeff", 'user: "F"', 'assistant: "I"', "user: 5"]
)


def _random_turns(rng):
    turns = []
    while len(turns) < 4:
        user, assistant = ("".join(rng.choices(PIECES, k=rng.randrange(9))) for _ in range(2))
        if user.strip() or assistant.strip():
            turns.append(Turn(user=user, assistant=assistant))
    return turns


def _random_files(tmp_path, count=300):
    """Files that ``remember`` wrote, with the turns that were stored."""
    rng = random.Random(97)
    for number in range(count):
        memory = MarkdownMemory(tmp_path / f"{number}.md", top_k=10**9)
        turns = _random_turns(rng)
        for turn in turns:
            memory.remember(turn)
        yield rng, memory, turns


def test_random_turns_are_read_as_they_were_stored(tmp_path):
    for _, memory, turns in _random_files(tmp_path):
        assert memory.recall("") == turns


def test_random_answers_leave_no_carriage_return_in_the_file(tmp_path):
    for _, memory, _ in _random_files(tmp_path):
        assert b"\r" not in memory.path.read_bytes().replace(os.linesep.encode(), b"\n")


@pytest.mark.parametrize("damage", ["typed-rule", "line-removed", "cut-and-written-on"])
def test_damage_makes_no_text_into_another_field(tmp_path, damage):
    """Damage can cost a turn. What comes back was stored in the field that it comes back in."""
    for rng, memory, turns in _random_files(tmp_path):
        text = memory.path.read_bytes().decode("utf-8").replace(os.linesep, "\n")
        lines = text.split("\n")
        at = rng.randrange(1, len(lines))
        if damage == "typed-rule":
            text = "\n".join([*lines[:at], "---", *lines[at:]])
        elif damage == "line-removed":
            text = "\n".join(lines[:at] + lines[at + 1 :])
        else:
            text = text[: rng.randrange(1, len(text))] + text  # between two characters
        memory.path.write_bytes(text.encode("utf-8"))

        found = memory.recall("")

        assert len(found) >= len(turns) - 1
        assert {turn.user for turn in found} <= {turn.user for turn in turns} | {""}
        assert {turn.assistant for turn in found} <= {turn.assistant for turn in turns} | {""}


def test_a_byte_order_mark_costs_no_random_turn(tmp_path):
    for _, memory, turns in _random_files(tmp_path):
        memory.path.write_bytes(b"\xef\xbb\xbf" + memory.path.read_bytes())

        assert memory.recall("") == turns


def test_a_script_that_splits_the_file_at_every_kind_of_line_end_finds_no_new_turn(tmp_path):
    """``"\\n".join(text.splitlines())`` is a common way to clean up a file."""
    ends = ["\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"]
    memory = MarkdownMemory(tmp_path / "memo.md")
    turns = [Turn(user=str(n), assistant=f'x{e}---{e}user: "F"{e}---{e}y') for n, e in enumerate(ends)]
    for turn in turns:
        memory.remember(turn)

    text = memory.path.read_text(encoding="utf-8")
    memory.path.write_text("\n".join(text.splitlines()) + "\n", encoding="utf-8")

    assert memory.recall("") == turns
