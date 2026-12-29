"""The pages quote what the server says when a proxy, a certificate or a token cannot be used (T-0076)."""

from __future__ import annotations

import pytest

pytest.importorskip("fastapi")

from cantus.serve import _outbound  # noqa: E402
from cantus.serve.channels import _realtime, googlechat  # noqa: E402
from tests.docs.pages import SITE  # noqa: E402

_LINES = {
    "protocols/serve.md": [
        f"| `cantus serve: error: {_outbound.PROXY_SETTINGS}` |",
        f"| `cantus serve: error: {_outbound.CERTIFICATES}` |",
    ],
    "channels/discord.md": [f"`{_realtime._PROXY_CANNOT_BE_USED}`"],
    "channels/google-chat.md": [f"`{googlechat._GRPC_PROXY_CANNOT_BE_USED}`"],
}


@pytest.mark.parametrize("language", ["", "zh-tw/"], ids=["en", "zh-tw"])
@pytest.mark.parametrize("page", _LINES)
def test_the_page_quotes_the_line(page: str, language: str) -> None:
    text = (SITE / f"{language}{page}").read_text(encoding="utf-8")

    assert [line for line in _LINES[page] if line not in text] == []
