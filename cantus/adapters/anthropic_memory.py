"""expose_as_anthropic_memory_tool — cantus Memory → dict of memory commands.

Returns a pure Python `dict` (no callables, no Memory instance references)
that describes four commands (`view`, `create`, `str_replace`, `delete`),
each with a fixed argument schema. It round-trips through `json.dumps`.

Do not send the dict to the Anthropic API. The tool entry that Anthropic
documents for its memory tool is

    {"type": "memory_20250818", "name": "memory"}

and the commands of that tool work on files, not on the turns of a cantus
Memory.

To let a model read and write a Memory, give the tools of `AutoMemory` to an
agent: `Agent(model, tools=AutoMemory(backend=memory).tools)`. The model can
then write to the backend with no built-in filter; see `AutoMemory.tools`.
"""

from __future__ import annotations

from typing import Any

from cantus.protocols.memory import AutoMemory, Memory

_VIEW_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {
            "type": "string",
            "description": "Substring to match against stored turn content (case-insensitive).",
        }
    },
    "required": ["query"],
}

_CREATE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "user": {"type": "string", "description": "User-side content of the turn."},
        "assistant": {"type": "string", "description": "Assistant-side content of the turn."},
    },
    "required": ["user", "assistant"],
}

_STR_REPLACE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Substring filter selecting turns to modify."},
        "old": {"type": "string", "description": "Old substring to replace within matched turns."},
        "new": {"type": "string", "description": "Replacement substring."},
    },
    "required": ["query", "old", "new"],
}

_DELETE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Substring filter selecting turns to delete."},
    },
    "required": ["query"],
}


def expose_as_anthropic_memory_tool(memory: Memory | AutoMemory) -> dict[str, Any]:
    """Return a JSON-serialisable dict of memory commands (not for the Anthropic API).

    Args:
        memory: A Memory or an AutoMemory; only its class name is used.

    Returns:
        A dict with the keys ``type``, ``name``, ``description`` and ``commands``.

    Raises:
        TypeError: If ``memory`` is neither a Memory nor an AutoMemory.
    """
    if not isinstance(memory, (Memory, AutoMemory)):
        raise TypeError(
            f"expose_as_anthropic_memory_tool expects Memory or AutoMemory, "
            f"got {type(memory).__name__}"
        )

    backend_name = type(memory).__name__
    description = f"Cantus {backend_name} exposed as Anthropic Memory tool"

    commands: dict[str, dict[str, Any]] = {
        "view": {
            "description": "Recall stored turns whose user or assistant field matches the query.",
            "args_schema": _VIEW_SCHEMA,
        },
        "create": {
            "description": "Remember a new (user, assistant) turn.",
            "args_schema": _CREATE_SCHEMA,
        },
        "str_replace": {
            "description": (
                "Asks to replace `old` with `new` in stored turns. A cantus Memory cannot "
                "edit or delete the original turns on request, so the old text can remain; "
                "the program that runs this command decides what happens."
            ),
            "args_schema": _STR_REPLACE_SCHEMA,
        },
        "delete": {
            "description": (
                "Asks to delete the stored turns that match the query. A cantus Memory cannot "
                "delete turns; the program that runs this command decides what happens. Do not "
                "tell the user that anything was deleted unless the result says so."
            ),
            "args_schema": _DELETE_SCHEMA,
        },
    }

    return {
        "type": "memory",
        "name": "memory",
        "description": description,
        "commands": commands,
    }


__all__ = ["expose_as_anthropic_memory_tool"]
