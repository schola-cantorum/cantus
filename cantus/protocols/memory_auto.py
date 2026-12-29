"""AutoMemory — LLM-facing wrapper that exposes a Memory backend as 4 Tools.

`AutoMemory(backend=...)` holds any lower-tier `Memory` instance via
composition (NOT inheritance) and surfaces a list of 4 cached `Tool`
instances — `view`, `create`, `str_replace`, `delete`. The names are those
of commands in Anthropic's memory tool, but these work on turns, not on
files. Each `Tool` keeps the backend in a private attribute and reports a
`spec_for_llm()` shape identical to any other cantus tool: name,
description and args_schema. The backend reference never leaks into the
LLM-facing spec.

Pass `auto.tools` into an `Agent` so the LLM can drive memory CRUD
itself as it would any other Tool.
"""

from __future__ import annotations

from cantus.protocols.memory import Memory, Turn
from cantus.protocols.tool import Tool


class _MemoryTool(Tool):
    """Internal base for AutoMemory tools. Carries the backend privately."""

    def __init__(self, backend: Memory) -> None:
        self._backend = backend
        super().__init__()


class _ViewTool(_MemoryTool):
    """Recall stored turns whose user/assistant field matches the query."""

    name = "view"
    description = (
        "Recall stored turns whose user or assistant field contains the query "
        "as a case-insensitive substring. Returns a list of {user, assistant} dicts."
    )

    def run(self, query: str) -> list[dict[str, str]]:
        turns = self._backend.recall(query)
        return [{"user": t.user, "assistant": t.assistant} for t in turns]


class _CreateTool(_MemoryTool):
    """Append a new (user, assistant) turn to memory."""

    name = "create"
    description = (
        "Append a new turn to the memory backend. Constructs Turn(user, assistant) "
        "and calls backend.remember(turn)."
    )

    def run(self, user: str, assistant: str) -> str:
        self._backend.remember(Turn(user=user, assistant=assistant))
        return "ok"


class _StrReplaceTool(_MemoryTool):
    """Store an edited copy of each turn found that contains `old`.

    The base `Memory` protocol cannot edit or delete a turn, so this tool
    leaves the original alone. The backend can still drop it: a full
    `ShortTermMemory` pushes out its oldest turn when the copy comes in.
    """

    name = "str_replace"
    description = (
        "Looks up stored turns with the query. For each one that contains `old`, "
        "stores an edited copy with `old` replaced by `new`. Stores no copy if "
        "`old` is empty or if the copy would be blank or unchanged. Does not edit "
        "or delete the original turn, so the old text can still be in the memory. "
        "Do not tell the user that the old text is gone. Returns how many copies "
        "were stored."
    )

    def run(self, query: str, old: str, new: str) -> int:
        if not old:
            return 0
        turns = self._backend.recall(query)
        replaced = 0
        for t in turns:
            new_user = t.user.replace(old, new)
            new_assistant = t.assistant.replace(old, new)
            if new_user == t.user and new_assistant == t.assistant:
                continue
            if not new_user.strip() and not new_assistant.strip():
                # Skip writes that would produce an invalid empty Turn.
                continue
            self._backend.remember(Turn(user=new_user, assistant=new_assistant))
            replaced += 1
        return replaced


class _DeleteTool(_MemoryTool):
    """Return how many turns a lookup with the query gives back.

    The base `Memory` protocol cannot delete a turn, so nothing is deleted,
    and the description says so to the model.
    """

    name = "delete"
    description = (
        "Deletes nothing. Looks up stored turns with the query and only returns "
        "how many came back. That number can include turns that do not contain "
        "the query. Do not tell the user that anything was deleted."
    )

    def run(self, query: str) -> int:
        return len(self._backend.recall(query))


class AutoMemory:
    """LLM-facing wrapper around any lower-tier Memory.

    Construct with any `Memory` backend (`ShortTermMemory`, `BM25Memory`,
    `EmbeddingMemory`, or `MarkdownMemory`) and feed `auto.tools` to an
    `Agent` so the LLM can self-manage memory:

        backend = MarkdownMemory("memo.md")
        auto = AutoMemory(backend=backend)
        agent = Agent(model, tools=auto.tools)

    `AutoMemory` is NOT a subclass of `Memory`. Host code still calls
    `backend.recall(...)` / `backend.remember(...)` directly for explicit
    flows; `AutoMemory` is the parallel surface that lets the LLM drive
    the same backend.
    """

    def __init__(self, backend: Memory) -> None:
        self._backend = backend
        # Construct the 4 Tool instances eagerly so `tools` returns the
        # identical list object on every access (instance-level cache).
        self._tools: list[Tool] = [
            _ViewTool(backend),
            _CreateTool(backend),
            _StrReplaceTool(backend),
            _DeleteTool(backend),
        ]

    @property
    def tools(self) -> list[Tool]:
        """Four LLM-facing memory CRUD tools.

        Returns the identical list object on every access (instance-level
        cache so the LLM-facing spec is stable across turns).

        WARNING: LLM has full CRUD access to the memory backend with no
        built-in content filter. The LLM can view entries, create them and
        store edited copies (str_replace) on its own. The tool named
        `delete` removes nothing; it only returns how many entries
        recall(query) gives back. For production use, put a tool of your own
        in front of a memory tool and give the agent only the tools it needs:

            from cantus import Agent, AutoMemory, tool

            memory = AutoMemory(backend=backend)
            view, create, str_replace, delete = memory.tools

            @tool
            def remember(user: str, assistant: str) -> str:
                \"\"\"Save one turn, unless it contains the word password.\"\"\"
                if "password" in f"{user} {assistant}".lower():
                    raise ValueError("refusing to store a password")
                return create(user=user, assistant=assistant)

            agent = Agent(model, tools=[view, remember])
        """
        return self._tools


__all__ = ["AutoMemory"]
