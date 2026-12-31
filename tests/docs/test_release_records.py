"""The lists of migration guides, and the CHANGELOG sections of 0.7.1 to 0.7.3.

0.7.1: T-0042, TR-69, D46, D50. 0.7.2: T-0057, TR-61 of epic 0005. 0.7.3: T-0089, TR-72 of epic 0006, and T-0090, T-0094 and T-0097.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.docs.guide import anchors, without_fences
from tests.docs.pages import ROOT, parse_page

MIGRATIONS = ROOT / "docs/migrations"
GUIDE = MIGRATIONS / "MIGRATION_v0.7.0_to_v0.7.1.md"
GUIDE_0_7_2 = MIGRATIONS / "MIGRATION_v0.7.1_to_v0.7.2.md"
GUIDE_0_7_3 = MIGRATIONS / "MIGRATION_v0.7.2_to_v0.7.3.md"
_GUIDE_NAME = re.compile(r"MIGRATION_v[\d.]+_to_v(?P<target>\d+(?:\.\d+)+)\.md")


def _guides() -> dict[str, tuple[int, ...]]:
    """Every guide's file name and target version, compared as numbers."""
    names = [path.name for path in MIGRATIONS.glob("*.md")]
    targets = {name: _GUIDE_NAME.fullmatch(name) for name in names}
    assert all(targets.values()), f"unexpected file in docs/migrations: {names}"
    return {name: tuple(map(int, m["target"].split("."))) for name, m in targets.items() if m}


@pytest.mark.parametrize("readme", ["README.md", "README.zhTW.md"])
def test_every_migration_guide_is_linked_from_the_readme(readme: str) -> None:
    text = (ROOT / readme).read_text(encoding="utf-8")
    linked = set(re.findall(r"\]\((?:\./)?docs/migrations/([^)#]+)\)", text))

    assert set(_guides()) - linked == set()


@pytest.mark.parametrize("page", ["README.md", "README.zhTW.md", "docs/README.md"])
def test_a_link_to_a_guide_shows_the_versions_of_that_guide(page: str) -> None:
    text = (ROOT / page).read_text(encoding="utf-8")
    links = re.findall(r"\[([^\]]*)\]\([^)]*MIGRATION_v([\d.]+)_to_v([\d.]+)\.md[^)]*\)", text)

    assert links
    assert [link for link in links if link[0] != f"v{link[1]} → v{link[2]}"] == []


def test_the_docs_index_names_the_newest_guide_as_most_recent() -> None:
    text = (ROOT / "docs/README.md").read_text(encoding="utf-8")
    [most_recent] = re.findall(r"Most recent:\s+\[[^\]]+\]\(migrations/([^)]+)\)", text)
    guides = _guides()

    assert most_recent == max(guides, key=lambda name: guides[name])


# --- the CHANGELOG section that links the guide -----------------------------------------


def _section(guide: Path = GUIDE) -> str:
    """The one CHANGELOG section that links this guide: `[Unreleased]`, later that of its version."""
    target = _GUIDE_NAME.fullmatch(guide.name)
    assert target is not None
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"^(?=## )", text, flags=re.MULTILINE)
    found = [s for s in sections if s.startswith("## ") and f"docs/migrations/{guide.name}" in s]
    assert len(found) == 1, f"{len(found)} CHANGELOG sections link {guide.name}"
    title = found[0].splitlines()[0]
    assert re.match(rf"## .*\[(Unreleased|{re.escape(target['target'])})\]", title), title
    return found[0]


@pytest.mark.parametrize("guide", [GUIDE, GUIDE_0_7_2, GUIDE_0_7_3], ids=["0.7.1", "0.7.2", "0.7.3"])
def test_the_changelog_links_into_guides_that_exist_at_headings_that_exist(guide: Path) -> None:
    links = re.findall(r"\[([^\]]+)\]\((docs/migrations/[^)#]+)(?:#([^)]+))?\)", _section(guide))

    assert links
    for text, target, anchor in links:
        path = ROOT / target
        assert path.is_file(), f"{target} does not exist"
        assert anchor or not re.fullmatch(r"[A-Z]+\d+", text), f"[{text}] goes to no heading"
        if anchor:
            known = anchors(path.read_text(encoding="utf-8"))
            assert anchor in known, f"{target} has no heading #{anchor}"
            assert anchor.endswith(f"-{text.lower()}"), f"[{text}] goes to #{anchor}"


def test_every_pull_request_the_changelog_names_has_its_address() -> None:
    """In the sections since 0.7.0. Those of 0.5.0 and 0.6.0 were released without the addresses."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    recent = text.split("[0.6.0] - ")[0]
    defined = re.findall(r"^\[#(\d+)\]: https://github\.com/schola-cantorum/cantus/pull/(\d+)$", text, re.MULTILINE)

    assert [pair for pair in defined if pair[0] != pair[1]] == []
    assert set(re.findall(r"\[#(\d+)\](?!:)", recent)) - {number for number, _ in defined} == set()


# TR-69 and the ticket's AC-13. A token shows that an item is named, not that it is described
# correctly: that is judged in review.
TOKENS = [
    "allow_unauthenticated_remote",
    "allowed_hosts",
    "allowed_origins",
    "--allow-unauthenticated-remote",
    "is not a loopback address and auth_mode is none",
    "Forwarded",
    "X-Forwarded-For",
    "X-Real-IP",
    "CF-Connecting-IP",
    "Via",
    "X-Forwarded-Host",
    "X-Forwarded-Proto",
    "Remote access requires authentication",
    "Host not allowed",
    "Origin not allowed",
    "Content-Type must be application/json",
    "/docs",
    "/openapi.json",
    "/redoc",
    'uv pip install "cantus-agent[',
    "testserver",
    "Content-Type: application/json",
    "1008",
    "refused remote:",
    "WebhookChannel",
    "FetchResult.error",
    ".body",
]


def _code(text: str) -> list[str]:
    """Every code span of a Markdown text, and every line of its fences."""
    spans = re.findall(r"`([^`]+)`", without_fences(text))
    in_fences = [line for fence in parse_page(text).fences for line in fence.lines]
    return [re.sub(r"\s+", " ", span) for span in spans] + in_fences


def _names(token: str, code: list[str]) -> bool:
    """Whether a piece of code holds the token, not as part of a longer name."""
    whole = re.compile(rf"(?<![\w-]){re.escape(token)}(?![\w-])" if token[-1].isalnum()
                       else re.escape(token))
    return any(whole.search(piece) for piece in code)


@pytest.mark.parametrize("record", ["CHANGELOG.md", GUIDE.name])
def test_the_record_names_every_item_of_tr_69(record: str) -> None:
    text = _section() if record == "CHANGELOG.md" else GUIDE.read_text(encoding="utf-8")
    code = _code(text)

    assert [token for token in TOKENS if not _names(token, code)] == []


# TR-61: the twelve items of epic 0005's spec, "Contract surface", and what came to them later. With one of an
# item's own sentences (CHANGELOG) or entries (guide) gone, at least one of its tokens is gone too:
# reports/T-0057/mutations.py takes out each of them. Naming only, as above.
_BOTH = {
    "S1 new values of error": ["`timed out`", "`TIMED_OUT`", "`TOO_LARGE`", "`COMPRESSED`"],
    "S2 timeout": ["IntrospectionClient(timeout=", "httpx.Timeout"],
    "S5 no event for a rebuild": ["RowHighlighted"],
    "S7 workers of the app": ["on_worker_state_changed", "cancel_all()"],
    "S12 the extra": ["rich>=14.2", "anyio>=4.16,<5", "httpcore>=1.0.9,<2"],
    "asyncio": ["asyncio", "Trio"],
}
ITEMS_0_7_2 = {
    "CHANGELOG.md": {
        **_BOTH,
        "S3 what the client asks for and refuses": [
            "Accept-Encoding: identity", "每個回應最多 1 MiB", "不收壓縮過的回應", "不保留 cookie", "token 一律丟出 `ValueError`",
        ],
        "S1 no status": ["`status` 仍是 `None`"],
        "S1 a 404 that is an error": ["`404`"],
        "S4 the refresh runs in the background": ["action_refresh()", "wait_for_complete()"],
        "S5 move_cursor": ["`move_cursor()` 仍會"],
        "S5 one request": ["最多只向 server 要一次步驟"],
        "S6 the selected run": ["`(loading…)`", "移到第一列", "留在原本那一列"],
        "S8 texts": ["LOADING_TEXT", "reachable=False", "show_run()"],
        "S9 limits": ["最多顯示 1000 列或行、50,000 個字元", "最多回傳 1000 行、50,000 個字元", "format_replay()", "format_dataflow()", "有些地方是 80 個"],
        "S10 border and title": ["BORDER_TITLE", "圓角外框", "· 12 hidden"],
        "S11 exit status": ["結束代碼是 1", "SystemExit(1)"],
        "poll interval": ["--poll-interval", "0.01 秒", "1e9", "結束代碼是 2"],
        "Python in v0.8.0": ["v0.8.0 預計需要 Python 3.12 以上", "升級到 Python 3.12 以上"],
        "how to stay on 0.7.1": ['`pip install "cantus-agent[tui]==0.7.1"`', '`uv pip install "cantus-agent[tui]==0.7.1"`', "0.7.1 當掉時可能印出 token"],
        "clients in one process": ["共用同一個環境變數"],
        "known issue: a proxy": ["**proxy 可能收到 token**", "`NO_PROXY`"],
        "known issue: another program": ["**別的程式可能收到 token**", "`[::1]`"],
        "known issue: what a server sends": ["**server 送回來的內容會直接顯示**"],
        "known issue: SOCKS": ["**使用 SOCKS proxy 時"],
    },
    GUIDE_0_7_2.name: {
        **_BOTH,
        "S1 no status": ["`status` is `None`"],
        "S1 a 404 that is an error": ["an error for a `404` that is late"],
        "S5 no event for a rebuild": ["without posting `RowHighlighted`"],  # the index has the bare name
        "S3 what the client asks for and refuses": [
            "Accept-Encoding: identity", "1 MiB (1,048,576 bytes)", "no cookie", "| token | `ValueError`", "`__cause__` and attributes",
        ],
        "S4 the refresh runs in the background": ["app.action_refresh()", "wait_for_complete()"],
        "S5 move_cursor": ["`move_cursor()` still posts the event"],
        "S5 one request": ["asks for the steps of the selected run once at most"],
        "S6 the selected run": ["`(loading…)` until", "no longer shown, the highlight goes to the first row"],
        "S8 texts": ["LOADING_TEXT", "reachable=False"],
        "S9 limits": ["1000 rows, and 50,000 characters", "at most 1000 lines and 50,000 characters", "cuts each value after 500 characters", "edge line after 80"],
        "S10 border and title": ["BORDER_TITLE", "bring a round border", "· 12 hidden"],
        "S11 exit status": ["exit status is 1", "| `cantus tui` in a shell | status 0 | status 1 |", "| returns `None` | raises `SystemExit(1)` |"],
        "poll interval": ["`--poll-interval` takes", "at least 0.01", "1e9", "exits with status 2"],
        "Python in v0.8.0": ["v0.8.0 is expected to need Python 3.12 or later", "the move to Python 3.12 or later"],
        "how to stay on 0.7.1": ['`pip install "cantus-agent[tui]==0.7.1"`', '`uv pip install "cantus-agent[tui]==0.7.1"`', "0.7.1 can print your token"],
        "clients in one process": ["share the environment"],
        "known issue: a proxy": ["system settings name can receive your token", "set `NO_PROXY`"],
        "known issue: another program": ["Another program can receive the token"],
        "known issue: what a server sends": ["What a server sends back is shown"],
        "known issue: SOCKS": ["With a SOCKS proxy, the dashboard can still crash"],
    },
}


@pytest.mark.parametrize(
    ("record", "item"), [(record, item) for record, items in ITEMS_0_7_2.items() for item in items]
)
def test_the_record_names_every_item_of_tr_61(record: str, item: str) -> None:
    whole = _section(GUIDE_0_7_2) if record == "CHANGELOG.md" else GUIDE_0_7_2.read_text(encoding="utf-8")
    shown = re.sub(r"\s+", " ", re.sub(r"<!--.*?-->|^> ", "", whole, flags=re.DOTALL | re.MULTILINE))

    assert [token for token in ITEMS_0_7_2[record][item] if token not in shown] == []


# TR-72 of epic 0006: the eleven items of the matrix, section 4 (M1 to M11), each with an entry of its own; then the
# other entries. The words are looked for in the bullets of the CHANGELOG that link the entry, and in the entry itself.
CLASS_SERVER = "cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http"
ITEMS_0_7_3: dict[str, tuple[str, list[str], list[str]]] = {
    "matrix 1: a token over http": ("C1", [CLASS_SERVER, "`https://`", "區網位址、電腦名稱與 `0.0.0.0` 都算別台電腦", "結束代碼是 1", "加進 `NO_PROXY`", "如果網路和 server 都是你自己管理的，可以加上旗標"], [CLASS_SERVER, "`https://`", "own address in the network, its own name, `0.0.0.0`", "status 1", "begins with `xn--`", "to `NO_PROXY`, or the proxy gets the token", "**When you run the network and the server yourself,**", "Do not put the flag into an alias", "Leave the dashboard before the server stops or leaves the network", "can be another computer", "the whole internet"]),
    "matrix 2: the same in Python": ("N1", ["`allow_token_over_http=True`", "只接受 `True` 或 `False`", "`SystemExit(1)`", "`ValueError`"], ["`allow_token_over_http=True`", "Only `True` and `False`", "`SystemExit(1)`", "`ValueError` with the text", "a report with the text"]),
    "matrix 3: a client keeps its token": ("N2", ["只在建立時讀一次 token", "請先設定變數", "建立新的 client", "不再丟出 `ValueError`"], ["reads the environment variable once", "Set the variable first", "make a new client", "no longer raises `ValueError`"]),
    "matrix 4: a login": ("C3", ["帳號密碼不能和 bearer token 一起用", "`api-key`"], ["bearer token use the same header", "`--auth-mode api-key`", "both travel without encryption"]),
    "matrix 5: an unknown mode": ("N3", ["不認得的 `auth_mode`", '`"Bearer"`'], ['`"Bearer"`', "sent no token and said nothing"]),
    "matrix 6: this computer directly": ("C5", ["不經過 proxy", "別的程式已經佔用 `127.0.0.1` 的同一個 port 時", "`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`"], ["no longer uses a proxy", "`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`", "the first `127.0.0.1` make `ssh` stop when another program already has `127.0.0.1` with that port", "`ssh -D`", "with a computer that nobody else uses", "at once when Health shows `down`", "set a new one"]),
    "matrix 7: localhost": ("C6", ["被拒絕時才改連 `[::1]`", "`http://[::1]:8765`", "約 8 秒"], ["only while `127.0.0.1` refuses", 'cantus tui --url "http://[::1]:8765"', "about 8 seconds", "`timeout` below 2 seconds", "gives no answer at `127.0.0.1` at all", "`respx`"]),
    "matrix 8: the mask": ("C7", ["`***`", "8 個字元以上", "數字裡含有 token", "`FetchResult.data`、你自己寫的 widget 與 client 也不會"], ["`***`", "at least 8 characters", "`9***9`", "Not masked are a shorter token", "What widgets or a client of your own show is not masked", "as Python quotes it"]),
    "matrix 9: a crash report": ("C8", ["不再印出變數", "用你自己的 client 時也一樣", "套件先把文字截短，報告裡仍可能留下一部分 token", "the report was left out because it could show the token"], ["**No variables.**", "never write a real token into a program", "A library that shortens a text first, through code of your own, can still leave a part of the token there", "with a client of your own shows no variables either", "left out because it could show the token", "Textual's log when a tab fails", "hundreds of errors", "Textual itself still does not end", "500 for the line", "`NOTE: 1 of 2 errors shown.`", "`and N more`", "are printed once", "`SyntaxError()`"]),
    "matrix 10: a scheme": ("C2", ["`http://` 或 `https://` 開頭", "`ws://`"], ["`ws://…`", "`http:/127.0.0.1:8765`"]),
    "matrix 11: --a": ("C4", ["`--a` 不再是 `--auth-mode` 的縮寫", "結束代碼是 2"], ["`--a`", "status 2"]),
    "error": ("N4", ["`FetchResult.error`"], ["`ConnectError: the URL has no host`", "did not refuse another request", "`FetchResult.data` is what the server sent"]),
    "an app runs once": ("A1", ["當掉之後，不能再執行一次"], ["After a crash the same object does not start again", "After `q` it did not start again in 0.7.2 either", "use the token of the moment they run", "with its token set before you make it, as in [N2]"]),
    "a subclass": ("A2", ["`self.panic()`", "`self.exit(message=…)`", "寫到 Textual log 的那一行只有錯誤的類型"], ["`self.panic(…)`", "`App.panic(self, …)`", "`__rich__`", "`app.error_console`"]),
    "serve": ("S1", ["結束代碼是 1", "結束代碼是 3"], ["status 1", "exited with 3", "`SystemExit(3)`"]),
    "uvicorn": ("S2", ["`RuntimeError`"], ["`RuntimeError`"]),
    "send": ("S3", ["`send()` 丟出 `ValueError`"], ["`ValueError`", "`httpx.HTTPError`"]),
    "Google Chat": ("S4", ["多半會一直連線失敗", "`127%2E0.0.1`", "補零"], ["`127%2E0.0.1`", "zeros in front", "`TransportError`"]),
    "HEAD": ("S5", ["`HEAD` 請求不再能跳過來源檢查", "`GET /{path:path}`", "回 `400` 或 `403`", "可能在 `405` 與 `400`、`403` 之間改變", "不要讓 `GET` 路由修改資料，或執行 tool、agent", "前面有一條不收 `GET` 的路由", "自己寫的路由類別有一種例外"], ["`GET /{path:path}`", "ran your route", "refused with 400 or 403", "A `HEAD` for a channel's own `GET` route", "before 0.170", "between 405 and 400 or 403", "a class or a middleware of your own can still", "never let a `GET` route change anything, or run a tool or an agent", "a route that does not take `GET` stands before it", "a new installation on Python 3.10 still gets", "a foreign `HEAD` that was refused now runs your route", "a `handle()` of its own that ignores the method", "Let that `handle()` check the method"]),
    "models": ("M1", ["`UserWarning`", "`tool_use`"], ["`UserWarning`", "`tool_use`", "16,000", "`automatic_function_calling`"]),
    "memory files": ("F1", ["`MarkdownMemory` 讀記憶檔時，不再把回覆裡的文字當成另一筆對話", "0.3.1 到 0.7.2", "就可能讓 agent 相信假的記憶"], ["Files that cantus wrote need no conversion", "a lone `\\r`", "four spaces or more, or by a tab", "A header block of your own", "without quotation marks", "Do not save a file that 0.7.2 or older has written to with an editor", "read it and write it back with a program", "`\\r---`", "turns that nobody said", "`UnicodeDecodeError`", "the upgrade does not remove them", "Do not edit a file of 0.7.3 either", "print every turn before you use it"]),
    "packages": ("I1", ["`starlette>=0.40.0`", "`fastapi>=0.115.2`", "`websockets>=14.1`", "`openai>=1.55.3`", "2.0.3", "`google-genai>=0.7`", "`groq>=0.13`", "`uvicorn>=0.30.3`", "`h11>=0.16`", "`pytest-cov>=7.0`"], ["`starlette>=0.40.0`", "`fastapi>=0.115.2`", '`pip install -U "fastapi>=0.133" "starlette>=1.3.1"`', "`StaticFiles` or `FileResponse`", "`UploadFile`", '`uv pip install -U "cantus-agent[serve]"`', "a request that is not JSON can run a tool", "`websockets>=14.1`", "`openai>=1.55.3`", "`pydantic>=2.0.3`", "`google-genai>=0.7`", "`h11>=0.16`", "`groq>=0.13`", "`uvicorn>=0.30.3`", "`pytest-cov>=7.0`", "`pyyaml>=6.0.2`"]),
    "Python": ("I2", ["0.7.3 是支援 3.10 與 3.11 的最後一版"], ["v0.8.0 needs Python 3.12 or later"]),
}


def _plain(text: str) -> str:
    """Without comments, marks of a quotation and line breaks."""
    return re.sub(r"\s+", " ", re.sub(r"<!--.*?-->|^> ?", "", text, flags=re.DOTALL | re.MULTILINE))


def test_the_versions_in_the_guide_are_those_of_the_project() -> None:
    """Every ``package>=version`` of entry I1 stands in pyproject.toml."""
    [text] = [part for part in GUIDE_0_7_3.read_text(encoding="utf-8").split("\n### ") if " (I1)\n" in part]
    bounds = re.findall(r"`([\w-]+>=[\d.]+)`", text)
    declared = re.findall(r'"([\w-]+>=[\d.]+)', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert len(bounds) == 11 and set(bounds) - set(declared) == set()


def test_no_two_items_share_an_entry() -> None:
    known = {i for i in re.findall(r"^### .* \(([A-Z]\d)\)$", GUIDE_0_7_3.read_text(encoding="utf-8"), re.MULTILINE)}
    named = [entry for entry, _, _ in ITEMS_0_7_3.values()]

    assert len(named) == len(set(named)) and set(named) == known


@pytest.mark.parametrize("item", ITEMS_0_7_3)
def test_the_changelog_names_every_item_of_tr_72(item: str) -> None:
    entry, words, _ = ITEMS_0_7_3[item]
    bullets = _plain("\n".join(line for line in _section(GUIDE_0_7_3).splitlines() if line.startswith("- ") and f"[{entry}](" in line))

    assert [word for word in words if word not in bullets] == []


# What the paragraphs under a bullet say, which the test above does not read (T-0094, T-0097).
SECURITY_0_7_3 = [
    "只用 `\\r` 換行的檔案", "縮排四個以上空白或 Tab 的內容，會讀不到", "會多出一筆，並少掉接下來的那一筆", "（例如 `assistant: 42`）時，會跳過那一筆", "`UnicodeDecodeError`",
    "不要用編輯器儲存，也不要用自己的程式讀出來再寫回去，升級後也一樣", "搜尋 `\\r---` 這五個字元", "升級不會去掉它", "agent 可能已經把假對話再存成一般的對話，也請一起檢查", "也請不要直接編輯，或用 Markdown 排版工具整理",
    "（`StaticFiles` 或 `FileResponse`）", "`UploadFile`", '`pip install -U "fastapi>=0.133" "starlette>=1.3.1"`', '`uv pip install -U "fastapi>=0.133" "starlette>=1.3.1"`', "不要等下一版",
]


def test_the_security_section_keeps_what_stands_under_its_bullets() -> None:
    part = _plain(_section(GUIDE_0_7_3).split("### 🔒 安全性")[1].split("\n### ")[0])

    assert [word for word in SECURITY_0_7_3 if word not in part] == []


# How to change a memory file without making it worse (T-0097).
_MEMORY_FILE_EN = [
    "## Changing or deleting turns in a `MarkdownMemory` file",
    "Do not change the file with an editor",
    "changing or deleting it there changes nothing for the agent",
    "running a Markdown formatter over it",
    "Stop whatever is using the memory file first",
    '`python -c "import cantus; print(cantus.__version__)"` has to print 0.7.3 or later',
    "With 0.7.2 the code would store a turn that nobody said",
    "Run it once",
    "Print every turn",
    "do not add it to the code above",
    "print(turn)",
    "probably nobody said that turn",
    "codes that begin with `\\u`",
    "may not be read, or have lost their answer",
    "Make sure that all you want to keep is in the new file",
    "If the new file is missing or empty, do not delete `memo.md`",
    "`UnicodeDecodeError`, `memo.md` is damaged: keep it",
    "The new file does not keep the permissions of the old one",
    "Point your program at `memo-new.md` and delete `memo.md`",
]
_MEMORY_FILE_ZH = [
    "## 修改或刪除 `MarkdownMemory` 檔案裡的對話",
    "不要用編輯器修改這個檔案",
    "在那裡修改或刪除，對 agent 沒有作用",
    "用 Markdown 排版工具整理",
    "先停掉正在用這個記憶檔的程式",
    '`python -c "import cantus; print(cantus.__version__)"` 要印出 0.7.3 以上的版本',
    "用 0.7.2 執行的話，沒有人說過的對話會被當成真的存進新檔",
    "這段程式只執行一次",
    "把每一筆印出來看",
    "不要加進上面的程式再跑一次",
    "print(turn)",
    "那一筆很可能沒有人說過",
    "`\\u` 開頭的編碼",
    "有些對話可能讀不到，或少了回覆",
    "請確認要留的都在新檔裡",
    "如果沒有產生新檔，或新檔是空的，不要刪掉 `memo.md`",
    "`UnicodeDecodeError`，表示 `memo.md` 已經損壞：請留著它",
    "新檔不會保留舊檔的權限",
    "再刪掉 `memo.md`",
]
MEMORY_FILE_PAGES = {
    "docs/site/protocols/memory.md": _MEMORY_FILE_EN,
    "docs/api/protocols/memory.md": _MEMORY_FILE_EN,
    "docs/site/zh-tw/protocols/memory.md": _MEMORY_FILE_ZH,
}


@pytest.mark.parametrize("page", MEMORY_FILE_PAGES)
def test_the_memory_page_says_how_to_change_a_file(page: str) -> None:
    text = _plain((ROOT / page).read_text(encoding="utf-8"))

    assert [word for word in MEMORY_FILE_PAGES[page] if word not in text] == []


@pytest.mark.parametrize("item", ITEMS_0_7_3)
def test_the_guide_names_every_item_of_tr_72(item: str) -> None:
    entry, _, words = ITEMS_0_7_3[item]
    [text] = [part for part in re.split(r"^##+ ", GUIDE_0_7_3.read_text(encoding="utf-8"), flags=re.MULTILINE) if f" ({entry})\n" in part]

    assert [word for word in words if word not in _plain(text)] == []


# The risks of TR-70 and what was not verified: in each record by itself, in its part on risks. The TUI page does not
# stand in for them (the committee on T-0089's plan).
RISKS_0_7_3 = {
    "CHANGELOG.md": {
        "K4": ["**server 停止之後，佔用同一個 port 的程式會收到 token。**"],
        "N1: the address changes hands": ["它的 IP 位址之後可能換成另一台電腦在用", "server 停止或離開網路之前，就要結束 `cantus tui`"],
        "N2: ssh -L": ["**用 `ssh -L` 連遠端電腦時，佔用 port 的程式會收到 token**", "遠端電腦有別人在用", "自己斷線", "馬上結束 `cantus tui`"],
        "N3: a restart": ["先結束 `cantus tui`，再停止或重新啟動 server 或 bot"],
        "N4: a busy server on Windows": ["server 太忙時也會拒絕連線，而這也可能是有人故意造成的"],
        "localhost, for each client anew": ["**用 `localhost` 時，`[::1]` 上的程式仍可能收到 token**", "每個新的 client 都重新算起"],
        "the server listens elsewhere": ["**server 只開在別的位址時，`127.0.0.1` 上的程式會收到 token**", "macOS"],
        "the flag": ["**加了 `--allow-token-over-http` 之後，同一個網路上的人和 proxy 都看得到 token**", "執行每一個 tool", "畫面不會提醒你"],
        "a proxy that opens https": ["**會解開 `https://` 的 proxy 看得到 token**"],
        "a mistyped login": ["**帳號密碼打錯時，token 可能送到別的電腦**"],
        "a login without a token": ["**網址裡有帳號密碼但沒有 token 時，仍會經由 `http://` 送出，不需要旗標**"],
        "a token that is shown, two dashboards": ["**token 仍可能顯示出來，或送給另一台 server**", "先建立兩個 `CantusTUI(url=…)`"],
        "not verified": ["沒有驗證過：在 Windows 上執行", "x86_64 的 Linux", "真的 proxy 產品", "兩台真的電腦", "真正的 proxy 設定", "只有自動測試"],
    },
    GUIDE_0_7_3.name: {
        "K4": ["**A server that has stopped.** A program that takes its port gets the token."],
        "N1: the address changes hands": ["can belong to a different computer later", "leave the dashboard before the server stops or leaves the network", "before your own computer goes to another network"],
        "N2: ssh -L": ["**`ssh -L`.** On a computer that other people use as well", "When `ssh` ends by itself"],
        "N3: a restart": ["Leave the dashboard before you stop or restart the server or a bot"],
        "N4: a busy server on Windows": ["somebody can make it busy on purpose"],
        "localhost, for each client anew": ["a program that listens on `[::1]` gets the token as long as", "Each new client begins anew"],
        "the server listens elsewhere": ["**Another program on `127.0.0.1`.** When your server listens elsewhere only", "macOS"],
        "the flag": ["**The flag.** With `--allow-token-over-http` everyone on the way can read the token", "run every tool", "Nothing on the screen says that the flag is on"],
        "a proxy that opens https": ["**A proxy that opens `https://`.**", "can read the token over `https://` too"],
        "a mistyped login": ["**A mistyped login.**", "the token goes to a computer with that name"],
        "a login without a token": ["**A login without a token.**", "No flag is needed for that", "the password is a number that can be a port, as in `http://user:12345`, a proxy still gets the name and the password"],
        "not verified": ["was not run on Windows", "Linux on x86_64", "a real proxy product", "two real computers", "the real proxy settings", "automatic tests only"],
        # The other risks that the user accepted by name on 2026-12-30.
        "a cancelled request": ["A request is cancelled in the moment in which it connects"],
        "localhost in a proxy's address": ["With `localhost` in the address of a **proxy**"],
        "logs": ["`INFO` logging, `httpx` writes the whole address", "`DEBUG` logging of `httpcore`", "(`TEXTUAL_LOG`)"],
        "a common word": ["A common word as a token is easy to guess"],
        "a later Textual": ["A later Textual 8.x may make its crash report in another way", "Textual 8.2.8 does not."],
        "debugging tools": ["Some debugging tools, which print variables"],
        "a token that is shown": ["**A token that is shown.** The mask has exceptions", "two dashboards in one program"],
        "a busy server on Windows": ["On Windows a server that is too busy refuses as well"],
    },
}


@pytest.mark.parametrize(("record", "risk"), [(record, risk) for record, risks in RISKS_0_7_3.items() for risk in risks])
def test_the_record_names_every_risk_that_stays(record: str, risk: str) -> None:
    if record == "CHANGELOG.md":
        part = _section(GUIDE_0_7_3).split("### 📌 已知行為")[1]
    else:
        part = GUIDE_0_7_3.read_text(encoding="utf-8").split("## What stays a risk")[1].split("\n## ")[0]

    assert [word for word in RISKS_0_7_3[record][risk] if word not in _plain(part)] == []


INTRODUCTION_0_7_3 = {
    "CHANGELOG.md": ["**給老師：**", "`--allow-token-over-http`", "0.7.3 是支援 Python 3.10 和 3.11 的最後一版", "只在你自己管理的網路這樣做", '`pip install "cantus-agent[tui]==0.7.2"`', '`uv pip install "cantus-agent[tui]==0.7.2"`', "但在 0.7.2，proxy 或電腦上別的程式可能收到 token", "請換一個新的", "**如果你或學生用 `MarkdownMemory`：**", "升級後也不要用編輯器儲存", "升級不會去掉那些對話", "（`StaticFiles`、`FileResponse`）"],
    GUIDE_0_7_3.name: [CLASS_SERVER, "Do that only in a network that you run yourself.", "**0.7.3 is the last version for Python 3.10 and 3.11.**", '`pip install "cantus-agent[tui]==0.7.2"`', '`uv pip install "cantus-agent[tui]==0.7.2"`', "In 0.7.2 a proxy, or another program on your computer, can receive your token", "Set a new one", "**If you or your students use `MarkdownMemory`,**", "do not save its old files with an editor, also after the upgrade", "the upgrade does not repair it", "a `HEAD` can run a `GET` route of yours that stands behind a channel without any check", "F: your agent keeps its memory in a `MarkdownMemory` file."],
}


@pytest.mark.parametrize("record", INTRODUCTION_0_7_3)
def test_the_introduction_says_what_a_teacher_needs(record: str) -> None:
    text = _section(GUIDE_0_7_3).split("### ")[0] if record == "CHANGELOG.md" else GUIDE_0_7_3.read_text(encoding="utf-8").split("\n## ")[0]

    assert [word for word in INTRODUCTION_0_7_3[record] if word not in _plain(text)] == []
