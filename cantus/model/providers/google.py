"""Google Gemini adapter for Tier 2 ChatModel.

Uses the **new** unified Gemini API SDK — `google-genai` on PyPI, import
path ``from google import genai``. The legacy `google-generativeai` package
is intentionally NOT supported: its `GenerativeModel(...).generate_content`
shape differs from `client.models.generate_content`, and the new SDK is the
forward-compatible path to Vertex AI in v0.3+.

`generate_content` takes `model`, `contents` and `config`, nothing else. The
system prompt (extracted by `to_google_messages()`), the tools and every
generation argument, such as `temperature`, go into `config`. A caller's own
`config=` is merged with them, field by field: a field that the call names
replaces the one in `config` as a whole. A Python function in `tools=` is
offered to the model but not run: `chat()` returns the call. In `chat()`
the SDK runs functions if the caller's `automatic_function_calling` leaves that
on, or if they are in `config` and the call names no `tools=`.

Tool use is content-block-shaped (`function_call` /
`function_response` parts); the translator hides that.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from cantus.model.chat import ChatResponse, Message
from cantus.model.providers._common import resolve_api_key
from cantus.model.providers._translate import (
    from_google_response,
    to_google_messages,
)


class GoogleChatModel:
    """Tier 2 adapter for the google-genai Gemini API."""

    supports_tool_use = True

    def __init__(
        self,
        model_id: str,
        api_key: str | None = None,
        **client_kwargs: Any,
    ) -> None:
        self.model_id = model_id
        self._api_key = resolve_api_key(api_key, "GOOGLE_API_KEY")
        self._client_kwargs = client_kwargs
        self._client: Any = None

    def _get_client(self) -> Any:
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self._api_key, **self._client_kwargs)
        return self._client

    def _request(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None,
        kwargs: dict[str, Any],
    ) -> dict[str, Any]:
        system, contents = to_google_messages(messages)
        request = {"model": self.model_id, "contents": contents}
        named = {k: v for k, v in kwargs.items() if k != "config"}
        request.update({k: named.pop(k) for k in ("model", "contents") if k in named})
        if system is not None:
            named["system_instruction"] = system
        if tools:
            named["tools"] = tools
        request["config"] = _merged_config(kwargs.get("config"), named)
        return request

    def chat(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> ChatResponse:
        client = self._get_client()
        raw = client.models.generate_content(**self._request(messages, tools, kwargs))
        return from_google_response(raw)

    def stream(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> Iterator[str]:
        client = self._get_client()
        for chunk in client.models.generate_content_stream(**self._request(messages, tools, kwargs)):
            # Not `chunk.text`: the SDK raises there on a piece that holds a call.
            text = from_google_response(chunk).message.content
            if text:
                yield text


def _merged_config(own: Any, named: dict[str, Any]) -> Any:
    """A new `GenerateContentConfig` from the caller's (a dict, an object or None) and what the call names.

    The SDK's model reads both, so `maxOutputTokens` and `max_output_tokens` are one field.
    """
    from google.genai import types

    config = types.GenerateContentConfig
    known = {name for field, info in config.model_fields.items() for name in (field, info.alias)}
    if unknown := sorted(named.keys() - known):
        # Said here, because pydantic's message shows the value, which can be a misplaced key.
        raise TypeError(f"Gemini's generate_content has no such argument: {', '.join(unknown)}")
    fields: dict[str, Any] = {}
    for part in (config.model_validate(own or {}), config.model_validate(named)):
        fields.update({name: getattr(part, name) for name in part.model_fields_set})
    if "tools" in named:
        # With the default number of calls beside `disable`, the SDK logs that the two contradict.
        fields.setdefault("automatic_function_calling", {"disable": True, "maximum_remote_calls": None})
    return config.model_validate(fields)
