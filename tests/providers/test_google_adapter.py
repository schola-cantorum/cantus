"""GoogleChatModel without its SDK: the key, the attributes, the lazy import.

What it sends and reads is tested with the real SDK in `test_real_sdks.py`.

Adapter MUST use the new `google-genai` SDK (`from google import genai`), NOT
the legacy `google-generativeai` SDK. The "rejects legacy SDK" scenario in
the spec is enforced by the fact that the lazy import at first chat() call
targets the new SDK namespace; if only the legacy SDK is installed, that
import raises `ModuleNotFoundError`.
"""

from __future__ import annotations

import sys
from types import ModuleType

import pytest

from cantus.model.providers._common import MissingAPIKeyError


# ---------- auth ------------------------------------------------------------


def test_constructor_resolves_api_key_from_env_var(monkeypatch):
    from cantus.model.providers.google import GoogleChatModel

    monkeypatch.setenv("GOOGLE_API_KEY", "ai-from-env")
    model = GoogleChatModel(model_id="gemini-2.0-flash")
    assert model._api_key == "ai-from-env"


def test_constructor_explicit_api_key_wins_over_env(monkeypatch):
    from cantus.model.providers.google import GoogleChatModel

    monkeypatch.setenv("GOOGLE_API_KEY", "ai-env")
    model = GoogleChatModel(model_id="gemini-2.0-flash", api_key="ai-explicit")
    assert model._api_key == "ai-explicit"


def test_missing_api_key_raises_missing_api_key_error_naming_google_api_key(monkeypatch):
    from cantus.model.providers.google import GoogleChatModel

    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(MissingAPIKeyError) as exc:
        GoogleChatModel(model_id="gemini-2.0-flash")
    assert "GOOGLE_API_KEY" in str(exc.value)


# ---------- protocol attributes ---------------------------------------------


def test_supports_tool_use_is_true(monkeypatch):
    from cantus.model.providers.google import GoogleChatModel

    monkeypatch.setenv("GOOGLE_API_KEY", "x")
    assert GoogleChatModel(model_id="gemini-2.0-flash").supports_tool_use is True


def test_model_id_attribute_is_set(monkeypatch):
    from cantus.model.providers.google import GoogleChatModel

    monkeypatch.setenv("GOOGLE_API_KEY", "x")
    assert GoogleChatModel(model_id="gemini-2.0-flash").model_id == "gemini-2.0-flash"


# ---------- rejection of legacy google-generativeai SDK ---------------------


def test_adapter_lazy_import_targets_google_genai_not_google_generativeai(monkeypatch):
    """If google-genai is missing but google-generativeai is present, chat() must raise.

    Guards the design decision that the new unified SDK is the only supported
    import path. The adapter MUST NOT silently fall back to the legacy SDK.
    """
    from cantus.model.providers.google import GoogleChatModel

    # Pretend the legacy SDK is installed but new SDK is not.
    legacy = ModuleType("google.generativeai")
    monkeypatch.setitem(sys.modules, "google.generativeai", legacy)
    # Force google.genai import to fail.
    monkeypatch.setitem(sys.modules, "google.genai", None)
    # `from google import genai` takes the package's attribute first, once another test has imported it.
    monkeypatch.delattr("google.genai", raising=False)

    monkeypatch.setenv("GOOGLE_API_KEY", "x")
    model = GoogleChatModel(model_id="gemini-2.0-flash")
    with pytest.raises((ImportError, ModuleNotFoundError)):
        model._get_client()
