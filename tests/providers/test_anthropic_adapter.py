"""AnthropicChatModel without its SDK: the key and the attributes.

What it sends and reads is tested with the real SDK in `test_real_sdks.py`.
"""

from __future__ import annotations

import pytest

from cantus.model.providers._common import MissingAPIKeyError
from cantus.model.providers.anthropic import AnthropicChatModel


# ---------- auth ------------------------------------------------------------


def test_constructor_resolves_api_key_from_env_var(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-from-env")
    model = AnthropicChatModel(model_id="claude-sonnet-4-6")
    assert model._api_key == "sk-from-env"


def test_constructor_explicit_api_key_wins_over_env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-env")
    model = AnthropicChatModel(model_id="claude-sonnet-4-6", api_key="sk-explicit")
    assert model._api_key == "sk-explicit"


def test_missing_api_key_raises_missing_api_key_error(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(MissingAPIKeyError) as exc:
        AnthropicChatModel(model_id="claude-sonnet-4-6")
    assert "ANTHROPIC_API_KEY" in str(exc.value)


# ---------- protocol attributes ---------------------------------------------


def test_supports_tool_use_is_true():
    mp = pytest.MonkeyPatch()
    mp.setenv("ANTHROPIC_API_KEY", "x")
    try:
        assert AnthropicChatModel(model_id="m").supports_tool_use is True
    finally:
        mp.undo()


def test_model_id_attribute_is_set():
    mp = pytest.MonkeyPatch()
    mp.setenv("ANTHROPIC_API_KEY", "x")
    try:
        assert AnthropicChatModel(model_id="claude-sonnet-4-6").model_id == "claude-sonnet-4-6"
    finally:
        mp.undo()
