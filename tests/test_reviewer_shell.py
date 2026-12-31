"""scripts/reviewer_shell.py runs a reviewer's commands in a copy of the checkout, in a sandbox (T-0102, W-2)."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "reviewer_shell.py"
on_macos = pytest.mark.skipif(sys.platform != "darwin", reason="the sandbox is that of macOS; run there by hand")


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    """The copy in a checkout that holds nothing but the script."""
    root = tmp_path.resolve() / "check out é"
    (root / "scripts").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "scripts")
    folder = root / ".scratch" / "review-copy"
    folder.mkdir(parents=True)
    return folder


def talk(copy: Path, *messages: object) -> list[dict]:
    lines = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    script = copy.parents[1] / "scripts" / "reviewer_shell.py"
    environment = {**os.environ, "A_SECRET": "from-the-parent"}
    ended = subprocess.run(
        [sys.executable, "-I", str(script)], input=lines, env=environment, capture_output=True, encoding="utf-8"
    )
    assert ended.returncode == 0 and not ended.stderr, ended.stderr
    return [json.loads(line) for line in ended.stdout.splitlines()]


def request(number: int, method: str, **parameters: object) -> dict:
    return {"jsonrpc": "2.0", "id": number, "method": method, "params": parameters}


def run(copy: Path, command: str) -> str:
    [answer] = talk(copy, request(1, "tools/call", name="run", arguments={"command": command}))
    [content] = answer["result"]["content"]
    return content["text"]


# Row 7


def test_it_speaks_the_protocol_and_goes_on_after_what_it_does_not_know(copy: Path) -> None:
    answers = talk(
        copy,
        request(1, "server/discover"),
        "no json",
        request(2, "initialize", protocolVersion="2025-11-25"),
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        request(3, "tools/call", name="another", arguments={"command": "true"}),
        request(4, "tools/call", name="run", arguments={}),
        request(5, "tools/list"),
    )
    assert [answer["id"] for answer in answers] == [1, None, 2, 3, 4, 5]
    assert ["error" in answer for answer in answers] == [True, True, False, True, True, False]
    assert answers[2]["result"]["protocolVersion"] == "2025-11-25"
    [tool] = answers[5]["result"]["tools"]
    assert tool["name"] == "run" and tool["inputSchema"]["required"] == ["command"]


@on_macos
def test_output_and_status_come_back(copy: Path) -> None:
    text = run(copy, "echo out; echo err >&2; exit 3")
    assert text.splitlines() == ["out", "err", "[status 3]"]


@pytest.fixture
def module(copy: Path):
    spec = importlib.util.spec_from_file_location("reviewer_shell", copy.parents[1] / "scripts" / "reviewer_shell.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@on_macos
def test_a_command_over_the_limit_ends_with_its_children(module, copy: Path, monkeypatch) -> None:
    monkeypatch.setattr(module, "LIMIT", 1, raising=False)
    begin = time.monotonic()
    text = module.run("(sleep 4; touch late) & echo begun; sleep 5")
    assert "begun" in text and "[stopped after 1 s]" in text and time.monotonic() - begin < 3
    time.sleep(4)
    assert not (copy / "late").exists()


# Row 8


def test_without_a_copy_nothing_runs(copy: Path) -> None:
    copy.rmdir()
    assert "nothing was run" in run(copy, "echo ran")


def test_a_copy_that_is_a_link_is_refused(copy: Path, tmp_path: Path) -> None:
    copy.rmdir()
    copy.symlink_to(tmp_path)
    assert "nothing was run" in run(copy, "touch here")
    assert not (tmp_path / "here").exists()


def test_without_the_sandbox_nothing_runs(module, copy: Path, monkeypatch) -> None:
    monkeypatch.setattr(module, "SANDBOX", copy / "gone", raising=False)
    assert "nothing was run" in module.run("touch here")
    assert not (copy / "here").exists()


# Row 9: each beside a control without the sandbox, so that a refusal says something

SEND = """python3 -I -c 'import socket
socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"x", ("192.0.2.1", 9))'"""
LOOPBACK = """python3 -I -c 'import socket
server = socket.create_server(("127.0.0.1", 0)); socket.create_connection(server.getsockname(), 3)'"""


@on_macos
@pytest.mark.parametrize(
    "command",
    [
        "touch ../beside",
        "ln -s .. link && touch link/beside",
        "ln ../kept hard",
        "git init -q . && git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x && git push -q ../bare HEAD:x",
        SEND,
    ],
    ids=["write beside", "write through a link", "hard link", "push", "UDP out"],
)
def test_what_leaves_the_copy_is_refused(copy: Path, command: str) -> None:
    control = copy.parent / "control"
    control.mkdir()
    (copy.parent / "kept").write_text("kept")
    subprocess.run(["git", "init", "-q", "--bare", str(copy.parent / "bare")], check=True)
    before = sorted(copy.parent.rglob("*"))
    text = run(copy, command)
    assert re.search(r"\[status [1-9]\d*\]$", text), text
    assert [p for p in copy.parent.rglob("*") if copy not in p.parents and p not in before] == []
    if command == SEND and subprocess.run(["bash", "-c", command], cwd=control, capture_output=True).returncode:
        pytest.skip("this computer has no network, so the refusal says nothing")
    subprocess.run(["bash", "-c", command], cwd=control, check=True, capture_output=True)


@on_macos
def test_work_in_the_copy_and_on_loopback_is_possible(copy: Path) -> None:
    text = run(copy, f"mktemp && touch inside && {LOOPBACK}")
    assert "[status 0]" in text and (copy / "inside").exists(), text


@on_macos
def test_the_commands_get_nothing_from_the_parents_environment(copy: Path) -> None:
    text = run(copy, "env")
    leaked = "from-the-parent" in text or str(Path.home()) in text
    assert "PATH=" in text and not leaked, "the environment is not shown here"
