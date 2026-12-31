"""scripts/check_ticket_records.py stops stage 6 when a record is missing or stale (T-0102, W-4)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_ticket_records.py"
REPORTS = ".proj.specs/0000-maintenance/reports/T-0001"
TICKET = ".proj.tickets/0000-maintenance/T-0001-a-ticket.md"
ROWS = "| # | Kind | Test |\n|---|---|---|\n| 1 | R | new |\n| 2 | **G** | held |\n"


class Repository:
    """A repository with a base, a ticket branch that changes code, and every record for it."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.git("init", "-q", "-b", "main")
        self.commit({"cantus/a.py": "1\n", "tests/test_a.py": "1\n", "docs/a.md": "1\n", TICKET: "ticket\n"})
        self.git("switch", "-q", "-c", "tickets/T-0001/a-ticket")

    def git(self, *arguments: str) -> str:
        who = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
        command = ["git", *who, *arguments]
        return subprocess.run(command, cwd=self.root, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, files: dict[str, str]) -> None:
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def commit(self, files: dict[str, str], *options: str) -> str:
        self.write(files)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x", *options)
        return self.git("rev-parse", "HEAD")

    def records(self, sha: str, **changed: str) -> dict[str, str]:
        texts = {
            "plan": ROWS,
            "coverage": f"\n## Coverage, commit {sha}\n\n| Seam | Tests |\n|---|---|\n| a | 2 |\n",
            "mutations": f"commit {sha}, macOS\ncaught | row 2\n",
            "contract": f"- **Contract list**, commit {sha}: none\n",
            **changed,
        }
        return {
            f"{REPORTS}/test-plan.md": texts["plan"] + texts["coverage"],
            f"{REPORTS}/mutations.txt": texts["mutations"],
            TICKET: "ticket\n\n## Comments\n\n" + texts["contract"],
        }

    def check(self, *arguments: str) -> tuple[int, str]:
        command = [sys.executable, str(SCRIPT), *(arguments or ("T-0001", "--base", "main"))]
        ended = subprocess.run(command, cwd=self.root, capture_output=True, text=True)
        assert "Traceback" not in ended.stderr, ended.stderr
        return ended.returncode, ended.stdout + ended.stderr


@pytest.fixture
def repository(tmp_path: Path) -> Repository:
    return Repository(tmp_path)


@pytest.fixture
def code(repository: Repository) -> str:
    return repository.commit({"cantus/a.py": "2\n", "tests/test_a.py": "2\n"})


# Row 1


def test_current_records_pass_and_a_later_record_keeps_them_current(repository: Repository, code: str) -> None:
    repository.commit(repository.records(code[:9]))
    repository.commit({f"{REPORTS}/stage6.md": "later\n"})
    status, output = repository.check()
    assert status == 0, output


# Row 2


@pytest.mark.parametrize(
    ("changed", "named"),
    [
        ({"plan": "no table\n"}, "R, G or P"),
        ({"plan": "| # | Kind |\n|---|---|\n| 1 | X |\n"}, "R, G or P"),
        ({"coverage": ""}, "coverage"),
        ({"coverage": "\n## Coverage, commit {sha}\n\nto do\n"}, "coverage"),
        ({"coverage": "\n## Coverage, commit {sha}\n\n| Seam | Tests |\n|---|---|\n|  |  |\n"}, "coverage"),
        ({"coverage": "\n## Coverage, commit {sha}\n\n| Seam | Tests |\n|---|---|\n| 1 |  |\n"}, "coverage"),
        ({"mutations": "commit {sha}\n\n"}, "mutation"),
        ({"mutations": "commit {sha}\nto do\ncontrol | 3 passed\n"}, "mutation"),
        ({"mutations": "commit `{sha}`-dirty\ncaught | row 2\n"}, "mutation"),
        ({"coverage": "\n## Coverage, commit {sha}\n" + "\n| Seam | Tests |\n|---|---|\n" * 2}, "coverage"),
        ({"contract": "- **Contract list** (for T-0009), commit {sha}:\n"}, "contract list"),
        ({"mutations": "commit `{sha}`-dirty, after commit {sha}\ncaught | row 2\n"}, "mutation"),
        ({"contract": "- **Contract list**: commit {sha}\n"}, "contract list"),
        ({"contract": "- **Contract list** (T-0009: section 4), commit {sha}:\n"}, "contract list"),
        ({"contract": "- **Contract list**, commit {sha}, 2026-12-31 14:05:\n"}, "contract list"),
        ({"contract": "- **Contract list**, commit {sha}:\n\n**Stage 8** ran\n"}, "contract list"),
        ({"contract": "- **Contract list**, commit {sha}:\n  1.\n"}, "contract list"),
        ({"contract": "- **Contract list**, commit {sha}:\n  - holds at {sha}: docs\n    only\n"}, "contract list"),
        ({"contract": ""}, "contract list"),
        ({"contract": "- **Contract list**, commit {sha}:\n- another comment\n"}, "contract list"),
    ],
)
def test_a_missing_or_empty_record_is_named(
    repository: Repository, code: str, changed: dict[str, str], named: str
) -> None:
    texts = {name: text.replace("{sha}", code) for name, text in changed.items()}
    repository.commit(repository.records(code, **texts))
    status, output = repository.check()
    assert status == 1 and len(output.splitlines()) == 1 and named in output, output


def test_all_missing_records_are_named_in_one_run(repository: Repository, code: str) -> None:
    repository.commit({f"{REPORTS}/test-plan.md": ROWS})
    status, output = repository.check()
    assert status == 1 and [w in output for w in ("coverage", "mutation", "contract list")] == [True] * 3, output


def test_code_without_a_plan_is_stopped(repository: Repository, code: str) -> None:
    status, output = repository.check()
    assert status == 1 and "test-plan.md" in output, output


# Row 3


@pytest.mark.parametrize("record", ["coverage", "mutation", "contract list"])
def test_code_changed_after_a_record_makes_it_stale(repository: Repository, code: str, record: str) -> None:
    later = repository.commit({"docs/a.md": "2\n"})
    old = repository.records(code)
    texts = repository.records(later)
    file = {"coverage": f"{REPORTS}/test-plan.md", "mutation": f"{REPORTS}/mutations.txt", "contract list": TICKET}
    texts[file[record]] = old[file[record]]
    repository.commit(texts)
    status, output = repository.check()
    assert status == 1 and len(output.splitlines()) == 1 and record in output, output


@pytest.mark.parametrize("sha", ["", "0123456789", "{code}-dirty", "v0.7.2-3-g{code}"])
def test_a_record_that_names_no_commit_of_the_branch_is_stale(repository: Repository, code: str, sha: str) -> None:
    text = f"commit {sha.replace('{code}', code[:9])}\ncaught | row 2\n"
    repository.commit(repository.records(code, mutations=text))
    status, output = repository.check()
    assert status == 1 and "mutation" in output, output


def test_a_commit_that_an_amend_replaced_is_stale(repository: Repository, code: str) -> None:
    repository.commit({"cantus/a.py": "3\n"}, "--amend")
    repository.commit(repository.records(code))
    status, output = repository.check()
    assert status == 1 and "coverage" in output, output


@pytest.mark.parametrize(("line", "status"), [("holds at {sha}: docs only", 0), ("- holds at {sha}: docs only", 0), ("holds at {sha}:", 1)])
def test_a_stale_record_holds_only_with_a_reason(
    repository: Repository, code: str, line: str, status: int
) -> None:
    later = repository.commit({"docs/a.md": "2\n"})
    held = line.replace("{sha}", later)
    records = repository.records(later, mutations=f"commit {code}\ncaught | row 2\n{held}\n")
    repository.commit(records)
    got, output = repository.check()
    assert got == status, output


def test_a_record_does_not_hold_past_the_commit_it_names(repository: Repository, code: str) -> None:
    held = repository.commit({"docs/a.md": "2\n"})
    latest = repository.commit({"docs/a.md": "3\n"})
    text = f"commit {code}\ncaught | row 2\nholds at {held}: docs only\n"
    repository.commit(repository.records(latest, mutations=text))
    status, output = repository.check()
    assert status == 1 and "mutation" in output, output


@pytest.mark.parametrize(
    "contract",
    [
        "- 2026-12-31, **Contract list**, commit {sha}: `a()` takes no text\n",
        "- **Contract list** (for T-0009), commit {sha}:\n  - `a()` takes no text\n- another comment\n",
        "- **Contract list**, commit {old}: none\n  - holds at {sha}: docs only\n",
        "- **Contract list**, commit `{old}`:\n  - holds at `{sha}`: docs\n    only\n  1. `a()` takes no text\n",
        "- **Contract list**, commit {sha}:\n  - holds at most five sessions\n",
    ],
)
def test_the_shapes_of_a_contract_list(repository: Repository, code: str, contract: str) -> None:
    sha = repository.commit({"docs/a.md": "2\n"})
    text = contract.replace("{sha}", sha).replace("{old}", code)
    repository.commit(repository.records(sha, contract=text))
    status, output = repository.check()
    assert status == 0, output


# Row 4


def test_texts_only_need_no_record(repository: Repository) -> None:
    repository.commit({"docs/a.md": "2\n"})
    status, output = repository.check()
    assert status == 0 and "no record" in output, output


@pytest.mark.parametrize("name", ["cantus/a.py", "tests/test_a.py", "scripts/a.sh", "tests/測試.py"])
def test_code_tests_and_scripts_need_records(repository: Repository, name: str) -> None:
    repository.commit({name: "2\n"})
    assert repository.check()[0] == 1


def test_a_plan_alone_brings_the_check(repository: Repository) -> None:
    sha = repository.commit({"docs/a.md": "2\n"})
    repository.commit(repository.records(sha, mutations="", contract=""))
    status, output = repository.check()
    assert status == 1 and output.splitlines() == ["mutation record: missing"], output


def test_no_mutation_record_without_a_g_row(repository: Repository, code: str) -> None:
    repository.commit(repository.records(code, plan=ROWS.replace("**G**", "P"), mutations=""))
    status, output = repository.check()
    assert status == 0, output


def test_no_contract_list_when_the_package_did_not_change(repository: Repository) -> None:
    sha = repository.commit({"tests/test_a.py": "2\n"})
    repository.commit(repository.records(sha, contract=""))
    status, output = repository.check()
    assert status == 0, output


# Row 5


@pytest.mark.parametrize("name", ["cantus/a.py", "cantus/new.py"])
def test_code_that_is_not_committed_is_named(repository: Repository, code: str, name: str) -> None:
    repository.commit(repository.records(code))
    repository.write({name: "not committed\n"})
    status, output = repository.check()
    assert status == 1 and name in output, output


def test_a_record_that_is_not_committed_is_allowed(repository: Repository, code: str) -> None:
    repository.commit(repository.records(code))
    repository.write({f"{REPORTS}/stage6.md": "being written\n"})
    assert repository.check()[0] == 0


# Row 6


@pytest.mark.parametrize(
    "arguments", [("T-0002", "--base", "main"), ("T-*", "--base", "main"), ("T-0001", "--base", "gone")]
)
def test_it_does_not_pass_what_it_cannot_judge(
    repository: Repository, code: str, arguments: tuple[str, ...]
) -> None:
    repository.commit(repository.records(code))
    status, output = repository.check(*arguments)
    assert status == 1 and output.startswith("cannot tell: "), output


def test_on_another_branch_it_does_not_pass(repository: Repository, code: str) -> None:
    repository.git("switch", "-q", "main")
    status, output = repository.check()
    assert status == 1 and "tickets/T-0001/" in output, output


@pytest.mark.parametrize("base", ["--output=../outside", "HEAD"])
def test_the_base_is_a_commit_before_the_branch(repository: Repository, code: str, base: str) -> None:
    status, output = repository.check("T-0001", f"--base={base}")
    assert status == 1 and output.startswith("cannot tell: "), output
    assert not list(repository.root.parent.glob("outside*"))


def test_a_record_that_is_not_utf_8_does_not_pass(repository: Repository, code: str) -> None:
    repository.commit(repository.records(code))
    (repository.root / REPORTS / "mutations.txt").write_bytes(b"\xff\xfe")
    assert repository.check()[0] == 1


def test_outside_a_repository_it_does_not_pass(tmp_path: Path) -> None:
    command = [sys.executable, str(SCRIPT), "T-0001"]
    ended = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert ended.returncode == 1 and "cannot tell: " in ended.stdout and not ended.stderr
