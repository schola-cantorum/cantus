"""Pure-function translators between cantus Tier 2 dataclasses and provider wire formats.

Adapters call these functions instead of inheriting from a shared base
class — that keeps provider-specific quirks (OpenAI's JSON-string tool
arguments, Anthropic's content-block messages and top-level system kwarg)
out of any abstraction layer and into one obvious place.

Every translator function is deterministic and side-effect free; tests
can call them with hand-crafted dicts without any SDK installed.
"""

from __future__ import annotations

import json
from typing import Any

from cantus.model.chat import ChatResponse, Message, ToolCall


# ---------------------------------------------------------------------------
# OpenAI Chat Completions
# ---------------------------------------------------------------------------

_OPENAI_FINISH_TO_STOP: dict[str, str] = {
    "stop": "end_turn",
    "length": "max_tokens",
    "tool_calls": "tool_use",
}


def to_openai_messages(messages: list[Message]) -> list[dict[str, Any]]:
    """Convert Tier 2 Messages to the OpenAI Chat Completions wire format."""
    out: list[dict[str, Any]] = []
    for msg in messages:
        if msg.role == "tool":
            out.append(
                {
                    "role": "tool",
                    "content": msg.content,
                    "tool_call_id": msg.tool_call_id,
                }
            )
            continue

        entry: dict[str, Any] = {"role": msg.role, "content": msg.content}
        if msg.tool_calls:
            entry["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.name,
                        "arguments": json.dumps(tc.arguments),
                    },
                }
                for tc in msg.tool_calls
            ]
        out.append(entry)
    return out


def from_openai_response(raw: Any) -> ChatResponse:
    """Convert an OpenAI ChatCompletion response (dict or pydantic object) to ChatResponse."""
    data = _as_dict(raw)
    choice = data["choices"][0]
    msg_data = choice["message"]

    tool_calls = extract_tool_calls_openai(msg_data)
    message = Message(
        role="assistant",
        content=msg_data.get("content") or "",
        tool_calls=tool_calls,
    )

    finish = choice.get("finish_reason", "stop")
    stop_reason = _OPENAI_FINISH_TO_STOP.get(finish, "error")

    usage_raw = data.get("usage")
    usage: dict[str, int] | None
    if usage_raw is not None:
        usage = {
            "input_tokens": int(usage_raw.get("prompt_tokens", 0)),
            "output_tokens": int(usage_raw.get("completion_tokens", 0)),
        }
    else:
        usage = None

    return ChatResponse(message=message, stop_reason=stop_reason, usage=usage, raw=raw)  # type: ignore[arg-type]


def extract_tool_calls_openai(message_dict: dict[str, Any]) -> list[ToolCall]:
    """Pull `tool_calls` out of an OpenAI message dict, parsing JSON arguments."""
    raw_calls = message_dict.get("tool_calls") or []
    return [
        ToolCall(
            id=tc["id"],
            name=tc["function"]["name"],
            arguments=json.loads(tc["function"]["arguments"]) if tc["function"]["arguments"] else {},
        )
        for tc in raw_calls
    ]


# ---------------------------------------------------------------------------
# Anthropic Messages
# ---------------------------------------------------------------------------

_ANTHROPIC_STOP_REASONS: set[str] = {
    "end_turn",
    "max_tokens",
    "stop_sequence",
    "tool_use",
}


def to_anthropic_messages(
    messages: list[Message],
) -> tuple[str | None, list[dict[str, Any]]]:
    """Convert Tier 2 Messages to Anthropic format.

    Returns ``(system, messages)`` because Anthropic puts the system prompt
    in a top-level kwarg, not in the ``messages`` list. The first system
    message wins; subsequent system messages are concatenated with newlines.
    """
    system_parts: list[str] = []
    out: list[dict[str, Any]] = []
    for msg in messages:
        if msg.role == "system":
            system_parts.append(msg.content)
            continue

        if msg.role == "tool":
            out.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": msg.tool_call_id,
                            "content": msg.content,
                        }
                    ],
                }
            )
            continue

        if msg.tool_calls:
            blocks: list[dict[str, Any]] = []
            if msg.content:
                blocks.append({"type": "text", "text": msg.content})
            for tc in msg.tool_calls:
                blocks.append(
                    {
                        "type": "tool_use",
                        "id": tc.id,
                        "name": tc.name,
                        "input": tc.arguments,
                    }
                )
            out.append({"role": msg.role, "content": blocks})
        else:
            out.append({"role": msg.role, "content": msg.content})

    system = "\n".join(system_parts) if system_parts else None
    return system, out


def from_anthropic_response(raw: Any) -> ChatResponse:
    """Convert an Anthropic Messages response to ChatResponse."""
    data = _as_dict(raw)
    blocks = data.get("content") or []

    text_parts: list[str] = []
    tool_calls: list[ToolCall] = []
    for block in blocks:
        btype = block.get("type")
        if btype == "text":
            text_parts.append(block.get("text", ""))
        elif btype == "tool_use":
            tool_calls.append(
                ToolCall(
                    id=block["id"],
                    name=block["name"],
                    arguments=block.get("input") or {},
                )
            )

    stop_raw = data.get("stop_reason", "end_turn")
    stop_reason = stop_raw if stop_raw in _ANTHROPIC_STOP_REASONS else "error"

    usage_raw = data.get("usage")
    usage: dict[str, int] | None
    if usage_raw is not None:
        usage = {
            "input_tokens": int(usage_raw.get("input_tokens", 0)),
            "output_tokens": int(usage_raw.get("output_tokens", 0)),
        }
    else:
        usage = None

    message = Message(
        role="assistant",
        content="".join(text_parts),
        tool_calls=tool_calls,
    )
    return ChatResponse(message=message, stop_reason=stop_reason, usage=usage, raw=raw)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Google Gemini (google-genai SDK)
# ---------------------------------------------------------------------------

_GOOGLE_FINISH_TO_STOP: dict[str, str] = {
    "STOP": "end_turn",
    "MAX_TOKENS": "max_tokens",
    "SAFETY": "error",
    "RECITATION": "error",
}


def to_google_messages(
    messages: list[Message],
) -> tuple[str | None, list[dict[str, Any]]]:
    """Convert Tier 2 Messages to google-genai `generate_content` format.

    Returns ``(system_instruction, contents)`` because google-genai takes the
    system prompt in ``config``, not inside ``contents``. Multiple
    system messages are concatenated with newlines (the first system message
    wins on its own; subsequent ones are appended).
    """
    system_parts: list[str] = []
    out: list[dict[str, Any]] = []
    for msg in messages:
        if msg.role == "system":
            system_parts.append(msg.content)
            continue

        if msg.role == "tool":
            out.append(
                {
                    "role": "user",  # the API knows "user" and "model" only
                    "parts": [
                        {
                            "function_response": {
                                "name": msg.name,
                                "response": {"result": msg.content},
                            }
                        }
                    ],
                }
            )
            continue

        google_role = "model" if msg.role == "assistant" else msg.role
        parts: list[dict[str, Any]] = []
        if msg.content:
            parts.append({"text": msg.content})
        if msg.tool_calls:
            for tc in msg.tool_calls:
                parts.append(
                    {"function_call": {"name": tc.name, "args": tc.arguments}}
                )
        out.append({"role": google_role, "parts": parts})

    system = "\n".join(system_parts) if system_parts else None
    return system, out


def from_google_response(raw: Any) -> ChatResponse:
    """Convert a google-genai `GenerateContentResponse` to ChatResponse.

    Gemini wire shape: ``candidates[0].content.parts`` is a heterogeneous list
    of ``{"text": ...}`` and ``{"function_call": {"name", "args"}}`` blocks.
    `function_call` blocks lack an explicit call id, so the call's `name` is
    reused as the cantus `ToolCall.id` (Gemini relies on positional matching
    for tool results, not opaque ids).

    The SDK's model has every field, and a field that the answer lacks is None.
    Gemini gives a call no finish reason of its own: with ``STOP`` and a call,
    ``stop_reason`` is ``tool_use``. The model's thoughts are not part of the text.
    """
    data = _as_dict(raw)
    candidates = data.get("candidates") or []
    if not candidates:
        message = Message(role="assistant", content="")
        return ChatResponse(message=message, stop_reason="error", usage=None, raw=raw)

    cand = candidates[0]
    content = cand.get("content") or {}
    parts = content.get("parts") or []

    text_parts: list[str] = []
    tool_calls: list[ToolCall] = []
    for part in parts:
        fc = part.get("function_call")
        if part.get("text") is not None:
            if not part.get("thought"):
                text_parts.append(part["text"])
        elif fc is not None:
            tool_calls.append(
                ToolCall(
                    id=fc["name"],
                    name=fc["name"],
                    arguments=fc.get("args") or {},
                )
            )

    finish_raw = cand.get("finish_reason")
    if finish_raw is None:  # not `or`: a reason that the SDK does not know is false, too
        finish_raw = "STOP"
    stop_reason = _GOOGLE_FINISH_TO_STOP.get(finish_raw, "error")
    if tool_calls and stop_reason == "end_turn":
        stop_reason = "tool_use"

    usage_raw = data.get("usage_metadata")
    if usage_raw is not None:
        usage: dict[str, int] | None = {
            "input_tokens": int(usage_raw.get("prompt_token_count") or 0),
            "output_tokens": int(usage_raw.get("candidates_token_count") or 0),
        }
    else:
        usage = None

    message = Message(
        role="assistant",
        content="".join(text_parts),
        tool_calls=tool_calls,
    )
    return ChatResponse(message=message, stop_reason=stop_reason, usage=usage, raw=raw)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _as_dict(obj: Any) -> dict[str, Any]:
    """Normalise SDK pydantic models or raw dicts to a plain dict for translation."""
    if isinstance(obj, dict):
        return obj
    if hasattr(obj, "model_dump"):
        dumped: dict[str, Any] = obj.model_dump()
        return dumped
    if hasattr(obj, "to_dict"):
        converted: dict[str, Any] = obj.to_dict()
        return converted
    raise TypeError(f"cannot normalise object of type {type(obj).__name__} to dict")
