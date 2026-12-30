"""The tui page quotes the lines `cantus tui` shows when an answer fails (T-0041, C2-20)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("textual")

from cantus.tui import _crash, _text  # noqa: E402
from cantus.tui._crash import LEFT_OUT  # noqa: E402
from cantus.tui._text import escape  # noqa: E402
from cantus.tui.client import COMPRESSED, TIMED_OUT, TOO_LARGE, FetchResult  # noqa: E402
from cantus.tui.widgets import HealthPane, InspectorPane, ToolsPane, format_replay  # noqa: E402
from tests.tui.held import HeldClient, tui  # noqa: E402
from tests.tui.test_crash import REASONS  # noqa: E402
from tests.tui.test_failed_answers import OK, SwitchableClient  # noqa: E402
from tests.tui.test_server_values import _app  # noqa: E402

_ROOT = Path(__file__).resolve().parents[2]
_PAGES = ("docs/site/tui.md", "docs/site/zh-tw/tui.md")

_DOWN = FetchResult(ok=False, error="ConnectError: x")
_LATE = FetchResult(ok=False, error=TIMED_OUT)
_NOT_JSON = FetchResult(ok=False, error="invalid JSON", status=200)
_REFUSED = FetchResult(ok=False, error="HTTP 401: Authentication required", status=401)
_TOO_LARGE = FetchResult(ok=False, error=TOO_LARGE, status=200)
_COMPRESSED = FetchResult(ok=False, error=COMPRESSED, status=200)
_REDIRECT = FetchResult(ok=False, error="HTTP 302", status=302)

# A line the page quotes, and the answers of /health and /introspection that produce it.
_QUOTED = {
    "— down (server unreachable)": (_DOWN, _DOWN),
    "/introspection answered HTTP 401: Authentication required": (OK, _REFUSED),
    "/introspection sent an invalid response": (OK, _NOT_JSON),
    "— /health unreachable": (_DOWN, OK),
    "/introspection timed out": (OK, _LATE),
    "/introspection sent a response that is too large": (OK, _TOO_LARGE),
    "/introspection sent a compressed response": (OK, _COMPRESSED),
    "/introspection answered HTTP 302": (OK, _REDIRECT),
}


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("line", list(_QUOTED))
async def test_the_page_quotes_a_line_the_health_pane_draws(line: str) -> None:
    client = SwitchableClient()
    health, snapshot = _QUOTED[line]
    client.answers["health"] = health or client.answers["health"]
    client.answers["snapshot"] = snapshot or client.answers["snapshot"]
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        assert line in app.query_one(HealthPane).visual.plain.splitlines()

    for page in _PAGES:
        assert f"| `{line}` |" in (_ROOT / page).read_text(encoding="utf-8"), page


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize(
    ("answer", "shown"), [(_REFUSED, "HTTP 401: Authentication required"), (_LATE, "timed out"), (_TOO_LARGE, TOO_LARGE), (_COMPRESSED, COMPRESSED)]
)
async def test_the_page_quotes_what_the_inspector_shows_in_place_of_a_trace(
    answer: FetchResult, shown: str
) -> None:
    client = SwitchableClient()
    client.answers["workflow"] = answer
    app: Any = _app(client)  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        line = app.query_one(InspectorPane).visual.plain.splitlines()[-1]

    assert line == shown
    for page in _PAGES:
        assert f"`{line}`" in (_ROOT / page).read_text(encoding="utf-8"), page


@pytest.mark.anyio("asyncio")
async def test_the_page_quotes_what_the_inspector_shows_until_the_steps_come() -> None:
    client = HeldClient(hold="trace")
    app = tui(client)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        line = app.query_one(InspectorPane).visual.plain.splitlines()[-1]
        client.release()

    assert line == "(loading…)"
    for page in _PAGES:
        assert f"`{line}`" in (_ROOT / page).read_text(encoding="utf-8"), page


@pytest.mark.anyio("asyncio")
@pytest.mark.parametrize("page", _PAGES)
@pytest.mark.parametrize("failure", [_LATE, _TOO_LARGE], ids=["late", "too large"])
async def test_the_page_quotes_what_the_inspector_shows_when_it_does_not_ask_again(failure: FetchResult, page: str) -> None:
    client = HeldClient({"id": "r0", "status": "completed"}, hold="trace")
    app = tui(client)
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        client.last("trace").let(failure)
        await pilot.pause()
        line = app.query_one(InspectorPane).visual.plain.splitlines()[-1]

    assert "not asked" in line
    assert f"`{line}`" in (_ROOT / page).read_text(encoding="utf-8")


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_explains_the_question_mark_and_the_escapes(page: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")

    assert escape("\x1b") == r"\x1b"
    assert escape("\u202e") == r"\u202e"
    for shown in ("`?`", r"`\x1b`", r"`\u202e`"):
        assert shown in text, shown


@pytest.mark.parametrize(
    ("page", "old"),
    [
        (_PAGES[0], "Health (whether the server is reachable, plus `cantus_version`)"),
        (_PAGES[1], "Health（server 是否連得上，外加 `cantus_version`）"),
    ],
)
def test_the_page_no_longer_says_health_shows_reachability_only(page: str, old: str) -> None:
    assert old not in (_ROOT / page).read_text(encoding="utf-8")


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_states_the_most_that_an_answer_can_have(page: str) -> None:
    row = next(line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if "too large` |" in line)
    assert "1 MiB" in row and "1,048,576" in row
    assert "for each answer" in row or "每個回應" in row


@pytest.mark.anyio("asyncio")
async def test_the_page_quotes_the_notices_of_a_pane_that_leaves_something_out() -> None:
    app: Any = _app(SwitchableClient())  # type: ignore[arg-type]
    async with app.run_test(size=(160, 50)) as pilot:
        await pilot.pause()
        tools = app.query_one(ToolsPane)
        tools.update_tools([{}] * 1001, set())
        hidden = str(tools.border_title).removeprefix("Tools ")
        tools.update_tools([{"name": "x" * 2001}], set())
        cut = str(tools.border_title).removeprefix("Tools ")

    assert (hidden, cut) == ("· 1 hidden", "· long text cut")
    for page in _PAGES:
        text = (_ROOT / page).read_text(encoding="utf-8")
        assert f"| `{hidden}` |" in text and f"| `{cut}` |" in text, page
        assert f"`{format_replay([{}] * 1001).splitlines()[-1]}`" in text, page


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_states_the_limits_the_panes_have(page: str) -> None:
    from cantus.tui._text import HEALTH_LIMIT, LINE_LIMIT, PANE_LIMIT, ROW_LIMIT, VALUE_LIMIT

    text = (_ROOT / page).read_text(encoding="utf-8")
    if page == _PAGES[0]:
        said = [
            f"its first {ROW_LIMIT} rows or lines", f"more than {PANE_LIMIT:,} characters together",
            f"up to the first {ROW_LIMIT}", f"cut after {VALUE_LIMIT:,} characters",
            f"{LINE_LIMIT} characters in the arrows of Dataflow", f"{HEALTH_LIMIT} in Health",
        ]
    else:
        said = [
            f"前 {ROW_LIMIT} 列或前 {ROW_LIMIT} 行", f"加起來超過 {PANE_LIMIT:,} 個字元",
            f"最多前 {ROW_LIMIT} 個", f"一個值最多顯示 {VALUE_LIMIT:,} 個字元",
            f"是 {LINE_LIMIT} 個字元", f"Health 是 {HEALTH_LIMIT} 個",
        ]
    assert [phrase for phrase in said if phrase not in text] == []


@pytest.mark.parametrize("what", [what for what in REASONS if what != "bearer token"])
def test_the_page_quotes_why_the_tui_does_not_start(what: str) -> None:
    """The lines are those that `cantus tui` prints, tests/tui/test_crash.py."""
    line = REASONS[what][2].replace("CANTUS_SERVE_API_KEY", "CANTUS_SERVE_BEARER_TOKEN")
    for page, status in zip(_PAGES, ("status 1", "結束代碼 1"), strict=True):
        text = (_ROOT / page).read_text(encoding="utf-8")
        assert f"| `cantus tui: error: {line}` |" in text, page
        assert status in text.split(line)[0].rsplit("\n## ", 1)[1], "stated above the table"


def test_the_page_quotes_the_line_in_place_of_a_report() -> None:
    """T-0085, row 25. The advice for older versions stays beside what is new."""
    said = {
        _PAGES[0]: ["From version 0.7.3 on, a crash report has no variables", "In version 0.7.2 a report also shows variables"],
        _PAGES[1]: ["從 0.7.3 起，錯誤報告不含變數", "0.7.2 的報告還會列出變數"],
    }
    for page, sentences in said.items():
        text = (_ROOT / page).read_text(encoding="utf-8")
        assert f"| `{LEFT_OUT}` |" in text, page
        section = text.split(LEFT_OUT)[1].split("\n## ")[0]
        assert [one for one in sentences if one not in section] == [], page


@pytest.mark.parametrize(
    ("page", "least", "status"),
    [(_PAGES[0], "at least `0.01`", "status 2"), (_PAGES[1], "最小是 `0.01`", "結束代碼 2")],
)
def test_the_page_says_which_intervals_work(page: str, least: str, status: str) -> None:
    row = next(line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if line.startswith("| `--poll-interval`"))
    assert least in row and status in row


@pytest.mark.parametrize(
    ("page", "sentence"),
    [
        (_PAGES[0], "With an `https://` URL or an `https://` proxy, the other side can still keep one processor core busy and leave the dashboard without data; press `q` to leave."),
        (_PAGES[1], "使用 `https://` 網址或 `https://` proxy 時，對方仍可能讓一個 CPU 核心很忙，也讓畫面沒有資料；按 `q` 就能離開。"),
    ],
)
def test_the_page_says_what_an_https_server_can_still_do(page: str, sentence: str) -> None:
    """T-0069, row 14."""
    assert sentence in (_ROOT / page).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("page", "sentences"),
    [
        (
            "docs/site/tui.md",
            "A Python program of your own that calls `run_tui()`, or uses `IntrospectionClient` over `https://` or through an `https://` proxy, "
            "can in rare cases crash when it ends, if TLS work is still going on then. From version 0.7.3 the `cantus tui` command avoids this: "
            "it then ends at once, without Python's own clean-up.",
        ),
        (
            "docs/site/zh-tw/tui.md",
            "自己寫的 Python 程式如果呼叫 `run_tui()`，或用 `IntrospectionClient` 連到 `https://` 網址或經過 `https://` proxy，"
            "結束時如果 TLS 計算還沒做完，極少數情況下可能會當掉。從 0.7.3 起，`cantus tui` 指令會避開這個問題：這時它會直接結束，不做 Python 的收尾。",
        ),
    ],
)
def test_the_page_says_what_can_still_happen_when_a_python_program_ends(page: str, sentences: str) -> None:
    """T-0080, row 12."""
    assert sentences in (_ROOT / page).read_text(encoding="utf-8").splitlines()


# Where a page may speak of NO_PROXY: how the paragraph begins, and whom it is about.
_NO_PROXY = {
    "docs/site/tui.md": {
        "A server started with `--auth-mode bearer`": "tui",
        "| `cantus tui: error: the proxy settings": "the line of the tui",
        "| `— down (server unreachable)` |": "tui",
        "| `/introspection timed out` |": "tui",
        "| `/introspection sent a compressed response` |": "tui",
        "The TUI cannot show what it left out": "curl",
        "> - **On the screen.**": "tui",
        "> - **To a proxy.**": "tui",
        ">   - If your server listens on `[::1]` only": "tui",
        "If you run a class server": "tui",
    },
    "docs/site/zh-tw/tui.md": {
        "如果 server 像[桌面版 quickstart]": "tui",
        "| `cantus tui: error: the proxy settings": "the line of the tui",
        "| `— down (server unreachable)` |": "tui",
        "| `/introspection timed out` |": "tui",
        "| `/introspection sent a compressed response` |": "tui",
        "TUI 沒辦法顯示被省略的部分": "curl",
        "> - **顯示在畫面上。**": "tui",
        "> - **送到 proxy。**": "tui",
        ">   - server 如果只在 `[::1]` 監聽": "tui",
        "如果 server 是你開給全班用的": "tui",
    },
    "docs/quickstart-desktop.md": {"If your computer uses a proxy": "tui"},
    "docs/site/quickstart-desktop.md": {"If your computer uses a proxy": "tui"},
    "docs/site/zh-tw/quickstart-desktop.md": {"如果你的電腦有用 proxy": "tui"},
    "docs/site/protocols/serve.md": {
        "The calls that carry a token use": "curl",
        "| `cantus serve: error: the proxy settings": "another program",
    },
    "docs/site/zh-tw/protocols/serve.md": {
        "帶 token 的呼叫用": "curl",
        "| `cantus serve: error: the proxy settings": "another program",
    },
    "llms.txt": {"The read-only terminal dashboard": "tui"},
}
# What a sentence on `cantus tui` has to say: for which versions, or that it is about another computer.
_FOR_WHOM = ("0.7.2 or older", "another computer", "0.7.2 以前（含）", "別台電腦")
# These two are about every `http://` URL; the sentence after each names the versions and the hosts.
_GO_ON = {
    "Set `NO_PROXY` instead, as **To a proxy**": "in version 0.7.2 or older it can.",
    "網址是 `http://` 開頭時，如果 proxy 不能用": "0.7.2 以前（含）的版本則可能會用。",
}


@pytest.mark.parametrize("page", list(_NO_PROXY))
def test_what_a_page_says_of_no_proxy_names_the_versions(page: str) -> None:
    """T-0086, row 22. From 0.7.3 on the TUI needs it for another computer only; `curl` always does."""
    kinds = _NO_PROXY[page]
    lines = [line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if "NO_PROXY" in line]
    found = [next((start for start in kinds if line.startswith(start)), line[:80]) for line in lines]
    assert found == list(kinds), "a paragraph that nobody has sorted, or one that is gone"
    for line, start in zip(lines, found, strict=True):
        if kinds[start] == "tui":
            assert "0.7.3" in line, start
            sentences = [one for one in re.split(r"(?<=[.:]) (?=[A-Z])|(?<=。)", line) if "NO_PROXY" in one]
            assert [one for one in sentences if not any(word in one for word in (*_FOR_WHOM, *_GO_ON))] == []
            assert [after for one, after in _GO_ON.items() if one in line and after not in line.split(one)[1]] == []
        elif kinds[start] == "the line of the tui":
            assert re.search(r"From version 0\.7\.3 on, this line .*in version 0\.7\.2 it does|從 0\.7\.3 起，.*不會出現這一行；0\.7\.2 則會", line), start
        elif kinds[start] == "curl":  # whole by itself: what the pages say of the TUI does not hold for it
            assert "`export NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1`" in line, start
            assert "To a proxy" not in line and "「送到 proxy」" not in line, start
            assert "`127.0.0.1`" in line and "`localhost`" in line, start


@pytest.mark.parametrize(
    ("page", "sentences"),
    [
        (
            _PAGES[0],
            [
                "From version 0.7.3 on, `localhost` means `127.0.0.1` first",
                "a program on `[::1]` still gets the token as long as every attempt of the TUI at `127.0.0.1` was refused",
                "one refresh takes about 8 seconds",
                "for `http://[::1]:8765` in version 0.7.2 or older add `::1`",
                "write `http://[::1]:8765`",
                "`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`",
            ],
        ),
        (
            _PAGES[1],
            [
                "從 0.7.3 起，`localhost` 代表先連 `127.0.0.1`",
                "只要 TUI 對 `127.0.0.1` 的嘗試都被拒絕，`[::1]` 上的程式仍會收到 token",
                "刷新一次約 8 秒",
                "在 0.7.2 以前（含）的版本用 `http://[::1]:8765` 時，要加 `::1`",
                "寫 `http://[::1]:8765`",
                "`ssh -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 you@machine`",
            ],
        ),
    ],
)
def test_the_page_says_what_localhost_means(page: str, sentences: list[str]) -> None:
    """T-0086, row 23: the points that the committee and the readings ask for."""
    text = (_ROOT / page).read_text(encoding="utf-8")
    assert [one for one in sentences if one not in text] == []


_CLASS_SERVER = "cantus tui --url http://192.168.1.20:8765 --auth-mode bearer --allow-token-over-http"


@pytest.mark.parametrize("page", _PAGES)
def test_the_command_for_a_class_server_is_one_that_works(page: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """T-0087, row 16: the page shows it as a command of its own, and a client can be made with what it says."""
    from cantus.cli import _build_parser
    from cantus.tui.client import IntrospectionClient

    assert f"```bash\n{_CLASS_SERVER}\n```" in (_ROOT / page).read_text(encoding="utf-8")
    said = _build_parser().parse_args(_CLASS_SERVER.split()[1:])
    monkeypatch.setattr("httpx._utils.getproxies", dict)  # what this machine has set is not the page's matter
    for variable in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setenv("CANTUS_SERVE_BEARER_TOKEN", "made by the test")
    IntrospectionClient(said.url, auth_mode=said.auth_mode, allow_token_over_http=said.allow_token_over_http)
    with pytest.raises(ValueError, match="a token is not sent over http://"):
        IntrospectionClient(said.url, auth_mode=said.auth_mode)


# What the page has to say, by the beginning of the line that has to say it (T-0087, row 16).
_OVER_HTTP = {
    _PAGES[0]: {
        "| `--allow-token-over-http` |": ["From version 0.7.3 on", "everyone on the way can read the token"],
        "| `cantus tui: error: a token is not sent": [
            "From version 0.7.3 on", "First check whether you meant `https://`", "a space after `127.0.0.1`", "make sure that the server listens on it", "`@` and the host",
        ],
        "| `cantus tui: error: --url has to begin": ["From version 0.7.3 on", "`localhost:8765`", "a space in front", "full-width colon"],
        "| `cantus tui: error: --url holds a user name": ["From version 0.7.3 on", "take the user name and password out"],
        "| `— down (server unreachable)` |": ["`http:/127.0.0.1:8765`", "write `http://127.0.0.1:8765`"],
        "| `/introspection answered HTTP 302` |": ["it has already been sent without encryption then: replace it"],
        "- **A server on your own computer.**": [
            "in version 0.7.2 or older", "for one address in the network only", "another program can be at `127.0.0.1` and would get the token",
            "`--host 0.0.0.0`", "not with `--host 127.0.0.1`", "keep authentication on",
        ],
        "- **What others can do with the token.**": ["run every tool of the server", "the token goes to the proxy as well"],
        "- **Who may use the flag.**": ["run the network and the server", "Do not add it only to make the line go away", "alias"],
        "- **When the class ends.**": ["Quit the TUI before the server stops", "before your own computer goes to another network", "same address to another computer", "gets the token", "keep the flag in an alias"],
        ">   - **With `ssh -L`:**": ["nobody else uses", "hold the port there and get the token", "can also end by itself", "at once when Health shows `down`", "set a new one"],
        ">   - From version 0.7.3 on, `localhost` means": ["on Windows also when the server has been too busy", "cause on purpose"],
        "> - **To another address of the same name.**": ["An IP address can belong to another computer later", "quit the TUI before the server stops or leaves the network"],
        "- **A login in the address.**": ["the key and the password both travel", "without a token still goes over `http://`"],
        "- **In Python.**": ["From version 0.7.3 on", "`allow_token_over_http=True`", "unknown `auth_mode`"],
    },
    _PAGES[1]: {
        "| `--allow-token-over-http` |": ["從 0.7.3 起", "傳送途中的每個人都能讀到 token"],
        "| `cantus tui: error: a token is not sent": [
            "從 0.7.3 起", "先確認是不是該寫 `https://`", "`127.0.0.1` 後面多了空白", "先確認 server 有在那裡監聽", "少了 `@` 和主機",
        ],
        "| `cantus tui: error: --url has to begin": ["從 0.7.3 起", "`localhost:8765`", "前面多了空白", "全形冒號"],
        "| `cantus tui: error: --url holds a user name": ["從 0.7.3 起", "把帳號密碼從網址裡拿掉"],
        "| `— down (server unreachable)` |": ["`http:/127.0.0.1:8765`", "寫成 `http://127.0.0.1:8765`"],
        "| `/introspection answered HTTP 302` |": ["它已經在沒有加密的情況下送出去了，請換一個新的"],
        "- **server 在自己電腦上。**": [
            "0.7.2 以前（含）", "只指定了網路上的一個位址", "`127.0.0.1` 上可能是別的程式，token 就會送給它",
            "`--host 0.0.0.0`", "不要用 `--host 127.0.0.1`", "認證要開著",
        ],
        "- **別人拿到 token 能做什麼。**": ["執行 server 上的每一個 tool", "token 也會送給 proxy"],
        "- **誰可以用這個旗標。**": ["自己管理網路和 server", "不要只是為了讓這行訊息消失就加上它", "alias"],
        "- **下課的時候。**": ["server 停止、那台電腦離開網路，或你自己的電腦換到別的網路之前，請先結束 TUI", "同一個位址之後可能分配給別台電腦", "把 token 送給它", "寫進 alias"],
        ">   - **用 `ssh -L` 時：**": ["沒有別人在用的電腦", "先佔用那裡的 port，收到 token", "可能自己斷線", "Health 顯示 `down` 時，也要馬上結束", "請換一個新的"],
        ">   - 從 0.7.3 起，`localhost` 代表": ["在 Windows 上，server 從一開始就忙到", "有人故意造成"],
        "> - **送到同一個名稱的別的位址。**": ["IP 位址之後也可能換成別台電腦", "server 停止或離開網路之前，請先結束 TUI"],
        "- **網址裡有帳號密碼。**": ["key 和密碼都會在沒有加密的情況下送出去", "沒有 token 時，帳號密碼仍然會經由 `http://` 送出去"],
        "- **在 Python 裡。**": ["從 0.7.3 起", "`allow_token_over_http=True`", "不認得的 `auth_mode`"],
    },
}  # fmt: skip


@pytest.mark.parametrize(("page", "start"), [(page, start) for page, places in _OVER_HTTP.items() for start in places])
def test_the_page_explains_a_token_over_http(page: str, start: str) -> None:
    [line] = [line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if line.startswith(start)]
    assert [one for one in _OVER_HTTP[page][start] if one not in line] == []


@pytest.mark.parametrize(
    ("page", "starts", "only_with"),
    [
        (_PAGES[0], ["> - **To a proxy.**", "> - **To another address of the same name.**", "> - **To a computer that has your user name", "> - **To the wrong server.**", "| `/introspection answered HTTP 302`"], "From version 0.7.3 on, a token goes over `http://` to another computer only with `--allow-token-over-http`"),
        (_PAGES[1], ["> - **送到 proxy。**", "> - **送到同一個名稱的別的位址。**", "> - **送到名稱和你的帳號相同的電腦。**", "> - **送到不該送的 server。**", "| `/introspection answered HTTP 302`"], "從 0.7.3 起，只有加了 `--allow-token-over-http`，token 才會經由 `http://` 送到別台電腦"),
    ],
)  # fmt: skip
def test_the_older_warnings_say_when_they_still_hold(page: str, starts: list[str], only_with: str) -> None:
    lines = (_ROOT / page).read_text(encoding="utf-8").splitlines()
    for start in starts:
        [line] = [line for line in lines if line.startswith(start)]
        assert only_with in line, start
    proxy = next(line for line in lines if line.startswith(starts[0]))
    assert "one whose certificate you were told to trust" in proxy or "會要你信任 proxy 的憑證" in proxy


# What a page has to say in one place, by how that line or list begins (T-0088, row 20).
_MASKED = {
    _PAGES[0]: {
        "> - **On the screen.**": ["From version 0.7.3 on, the TUI shows `***`", "In version 0.7.2 or older it shows the token like any other text", "(#when-a-server-sends-your-token-back)"],
        "From version 0.7.3 on, where a server sends back": ["at least 8 characters", "whole and unchanged", "`FetchResult.error`", "crash report", "In version 0.7.2 or older"],
        "- **Not hidden:": ["shorter than 8", "split", "shortened", "a library can shorten", "in a different case", "encoded"],
        "- **Not hidden in Python.**": ["`FetchResult.data`", "`panic()`", "`exit(message=...)`", "`FetchResult` of its own", "Python itself prints", "`TEXTUAL_LOG`"],
        "- **The mask tells": ["guess", "no word and no number", "`-` and `_`", "do not run it while others can see your screen"],
        "From version 0.7.3 on, a message in a crash report": ["no colours", "10,000", "50,000", "80", "500", "`…`", "three lines", "`ExceptionGroup`", "ten"],
        "- What the server has sent,": ["From version 0.7.3 on, your token is `***` there", "in version 0.7.2 or older"],
    },
    _PAGES[1]: {
        "> - **顯示在畫面上。**": ["從 0.7.3 起，TUI 會改成顯示 `***`", "0.7.2 以前（含）的版本會照一般文字顯示", "(#when-a-server-sends-your-token-back)"],
        "從 0.7.3 起，server 把": ["至少 8 個字元", "完整、照原樣", "`FetchResult.error`", "錯誤報告", "0.7.2 以前（含）"],
        "- **不會遮住：": ["少於 8 個字元", "拆開", "截短", "大小寫", "編碼", "函式庫可能先截短"],
        "- **在 Python 裡不會遮住。**": ["`FetchResult.data`", "`panic()`", "`exit(message=...)`", "自己建立 `FetchResult`", "Python 自己印出", "`TEXTUAL_LOG`"],
        "- **遮住也會洩漏": ["猜", "不要用現成的單字或一串純數字", "`-` 和 `_`", "不要在別人看得到你的螢幕時執行"],
        "從 0.7.3 起，錯誤報告裡的訊息": ["不上顏色", "10,000", "50,000", "80", "500", "`…`", "三行", "`ExceptionGroup`", "十個"],
        "- server 送來的內容": ["從 0.7.3 起，你的 token 在這裡會是 `***`", "0.7.2 以前（含）"],
    },
}  # fmt: skip


@pytest.mark.parametrize("page", _PAGES)
def test_the_page_says_what_is_masked_and_what_is_not(page: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")
    for start, said in _MASKED[page].items():
        [line] = [line for line in text.splitlines() if line.startswith(start)]
        assert [one for one in said if one not in line] == [], start
    assert 'python -c "import secrets; print(secrets.token_urlsafe(32))"' in text


def test_the_limits_on_the_page_are_those_of_the_code() -> None:
    assert (_crash.MESSAGE_LIMIT, _crash.REPORT_LIMIT, _text.LINE_LIMIT, _text.VALUE_LIMIT, _crash._MISTAKES, _text._SHORTEST) == (10_000, 50_000, 80, 500, 10, 8)


_OTHER_WAYS_OUT = {
    "docs/site/quickstart-desktop.md": ("Another server can send your token back.", "From version 0.7.3 on the TUI shows `***`", "in version 0.7.2 or older it shows the token"),
    "docs/quickstart-desktop.md": ("Another server can send your token back.", "From version 0.7.3 on the TUI shows `***`", "in version 0.7.2 or older it shows the token"),
    "docs/site/zh-tw/quickstart-desktop.md": ("別的 server 可能把你的 token 送回來。", "從 0.7.3 起，TUI 會在那裡顯示 `***`", "0.7.2 以前（含）的版本會直接顯示 token"),
    "docs/site/protocols/serve.md": ("The calls that carry a token use", "over `http://` everyone on the way can read the token", "`curl` does not warn you"),
    "docs/site/zh-tw/protocols/serve.md": ("帶 token 的呼叫用", "用 `http://` 時，傳送途中的每個人都能讀到 token", "`curl` 不會提醒你"),
    "docs/site/tui.md": ("If you switch on the log of Textual", "`httpx` writes the whole address at level `INFO`", "a SOCKS proxy at level `DEBUG`"),
    "docs/site/zh-tw/tui.md": ("如果你用 `TEXTUAL_LOG` 變數", "`httpx` 會在 `INFO` 等級寫出完整的網址", "`httpcore` 會在 `DEBUG` 等級寫出 SOCKS proxy"),
}


@pytest.mark.parametrize("page", _OTHER_WAYS_OUT)
def test_the_other_ways_out_of_a_token_are_told_where_they_begin(page: str) -> None:
    """T-0089, row 8: in the same paragraph."""
    start, *said = _OTHER_WAYS_OUT[page]
    [paragraph] = [line for line in (_ROOT / page).read_text(encoding="utf-8").splitlines() if start in line]
    assert [one for one in said if one not in paragraph] == []


_SAID_SINCE_T_0089 = {
    "docs/site/tui.md": ["somebody may have received your token: set a new one", "in version 0.7.2 `ws://` sends the token without encryption", "One server can then get the token of the other", "cancelled in the moment in which it connects does not count", "nothing on the screen says that the flag is on", "also when you forget `@` and the host, as in `http://user:12345`, if the password is a number that can be a port", "or without the first `127.0.0.1`, `ssh` goes on when another program already has `127.0.0.1` with that port"],
    "docs/site/zh-tw/tui.md": ["token 可能已經被別人收到，請換一個新的", "在 0.7.2，`ws://` 會在沒有加密的情況下送出 token", "一台 server 可能收到另一台的 token", "請求在連上的瞬間被取消時不算", "畫面不會顯示這個旗標已經打開", "忘了寫 `@` 和主機時也一樣，例如 `http://user:12345`，只要密碼是能當 port 的數字", "少了最前面的 `127.0.0.1`，別的程式已經佔用 `127.0.0.1` 的同一個 port 時"],
    "docs/site/quickstart-desktop.md": ["press `q` here first, then stop the tunnel and the server"],
    "docs/quickstart-desktop.md": ["press `q` here first, then stop the tunnel and the server"],
    "docs/site/zh-tw/quickstart-desktop.md": ["請先在這裡按 `q` 離開，再停止 tunnel 與伺服器"],
    "docs/site/protocols/serve.md": ["In version 0.7.2 or older, a log at `INFO` can hold the Telegram bot token"],
    "docs/site/zh-tw/protocols/serve.md": ["在 0.7.2 以前（含）的版本，`INFO` 等級的 log 可能含有 Telegram bot token"],
    "llms.txt": ["Write `127.0.0.1`, not `localhost`.", "only with `--allow-token-over-http`; prefer `https://`"],
}


@pytest.mark.parametrize("page", _SAID_SINCE_T_0089)
def test_what_a_reader_of_an_older_version_needs_is_told(page: str) -> None:
    text = (_ROOT / page).read_text(encoding="utf-8")
    assert [one for one in _SAID_SINCE_T_0089[page] if one not in text] == []


@pytest.mark.parametrize("page", ["docs/site/protocols/serve.md", "docs/site/zh-tw/protocols/serve.md"])
def test_the_word_on_proxies_comes_before_the_first_curl_with_a_token(page: str) -> None:
    """T-0089, stage 6, P-1. Later places lead back to it."""
    text = (_ROOT / page).read_text(encoding="utf-8")
    sends = [at.start() for at in re.finditer(r"Authorization: Bearer|X-API-Key: ", text) if "curl" in text[max(0, at.start() - 200) : at.start()]]
    leads = [at.start() for at in re.finditer(r"(?:proxy|proxy 時).{0,60}\(#enabling-api-key\)|\(#enabling-api-key\).{0,60}`curl` (?:can send|可能把)", text)]
    assert sends and len(leads) >= 3 and leads[0] < sends[0]
