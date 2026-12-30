"""AutoMemory — 4-tool LLM-facing wrapper over any lower-tier Memory."""

from __future__ import annotations

import inspect
import json
import re
import textwrap
import warnings

import pytest

from cantus import Agent, CantusDeprecationWarning
from cantus.core.observation import ToolErrorObservation, ValidationErrorObservation
from cantus.protocols.memory import MarkdownMemory, Memory, ShortTermMemory, Turn
from cantus.protocols.memory_auto import AutoMemory
from cantus.protocols.tool import Tool
from tests.agent_helpers import (
    ScriptedModel,
    call_json,
    final_json,
    prompt_tool_names,
    tool_results,
)


def test_tools_length_and_names():
    auto = AutoMemory(backend=ShortTermMemory(n=5))
    tools = auto.tools
    assert len(tools) == 4
    assert all(isinstance(t, Tool) for t in tools)
    assert [t.name for t in tools] == ["view", "create", "str_replace", "delete"]


def test_auto_not_subclass_of_memory():
    assert not issubclass(AutoMemory, Memory)
    auto = AutoMemory(backend=ShortTermMemory(n=3))
    assert not isinstance(auto, Memory)


def test_each_tool_spec_for_llm_shape():
    auto = AutoMemory(backend=ShortTermMemory(n=5))
    leak_pattern = re.compile(r"_+(?:backend|hook).*")
    for memory_tool in auto.tools:
        spec = memory_tool.spec_for_llm()
        assert set(spec.keys()) == {"name", "description", "args_schema"}
        for key in spec.keys():
            assert not leak_pattern.match(key), f"leaked key: {key}"


def test_create_invokes_backend_remember():
    backend = ShortTermMemory(n=10)
    auto = AutoMemory(backend=backend)
    create_tool = auto.tools[1]  # view, [create], str_replace, delete
    create_tool(user="q", assistant="a")
    recalled = backend.recall("anything")
    assert len(recalled) == 1
    assert recalled[0].user == "q"
    assert recalled[0].assistant == "a"


def test_view_invokes_backend_recall():
    backend = ShortTermMemory(n=10)
    backend.remember(Turn(user="hello", assistant="hi"))
    auto = AutoMemory(backend=backend)
    view_tool = auto.tools[0]
    out = view_tool(query="anything")
    assert isinstance(out, list)
    assert len(out) == 1
    assert out[0]["user"] == "hello"
    assert out[0]["assistant"] == "hi"


def test_tools_property_is_cached():
    auto = AutoMemory(backend=ShortTermMemory(n=5))
    t1 = auto.tools
    t2 = auto.tools
    assert t1 is t2


def test_tools_docstring_contains_warning():
    doc = AutoMemory.tools.fget.__doc__
    assert doc is not None
    assert "LLM has full CRUD access" in doc


def test_auto_memory_tools_drive_backend_through_agent():
    backend = ShortTermMemory(n=10)
    memory = AutoMemory(backend=backend)
    tools_before = memory.tools
    model = ScriptedModel(
        [
            call_json("create", user="q1", assistant="a1"),
            call_json("view", query="q1"),
            call_json("str_replace", query="q1", old="a1", new="b1"),
            call_json("delete", query="q1"),
            final_json(),
        ]
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error", CantusDeprecationWarning)
        stream = Agent(model, tools=memory.tools).run("q").stream
    assert tool_results(stream) == [
        ("create", "ok"),
        ("view", [{"user": "q1", "assistant": "a1"}]),
        ("str_replace", 1),
        ("delete", 2),
    ]
    assert not [e for e in stream if isinstance(e, ToolErrorObservation)]
    assert [(t.user, t.assistant) for t in backend.recall("q1")] == [
        ("q1", "a1"),
        ("q1", "b1"),
    ]
    assert prompt_tool_names(model) == ["create", "delete", "str_replace", "view"]
    assert memory.tools is tools_before
    assert len(memory.tools) == 4


def _indented_blocks(doc):
    """Indented code blocks of a docstring, dedented and stripped of outer blank lines."""
    blocks = []
    run = []
    for line in doc.splitlines():
        if line.startswith("    ") or (run and not line.strip()):
            run.append(line)
        else:
            if run:
                blocks.append(run)
            run = []
    if run:
        blocks.append(run)
    return [textwrap.dedent("\n".join(r)).strip("\n") for r in blocks]


class _RecordingMemory(ShortTermMemory):
    def __init__(self, n):
        super().__init__(n=n)
        self.writes = []

    def remember(self, turn):
        self.writes.append((turn.user, turn.assistant))
        super().remember(turn)


def test_tools_docstring_example_runs_and_refuses_password():
    doc = inspect.getdoc(AutoMemory.tools.fget)
    assert "post_hook" not in doc
    blocks = _indented_blocks(doc)
    assert len(blocks) == 1
    backend = _RecordingMemory(n=10)
    model = ScriptedModel(
        [
            call_json("remember", user="my password is hunter2", assistant="ok"),
            call_json("create", user="raw", assistant="write"),
            call_json("remember", user="hi", assistant="yo"),
            final_json(),
        ]
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error", CantusDeprecationWarning)
        ns = {"model": model, "backend": backend}
        exec(
            compile(blocks[0], "<AutoMemory.tools docstring>", "exec", dont_inherit=True),
            ns,
        )
        stream = ns["agent"].run("q").stream
    observed = [
        e
        for e in stream
        if isinstance(e, (ToolErrorObservation, ValidationErrorObservation))
    ]
    assert isinstance(observed[0], ToolErrorObservation)
    assert observed[0].tool_name == "remember"
    assert observed[0].message == "ValueError: refusing to store a password"
    assert len(observed) == 2
    # `create` was not handed to the agent: the call is rejected before any dispatch
    assert isinstance(observed[1], ValidationErrorObservation)
    assert observed[1].validator_name == "action_parse"
    assert prompt_tool_names(model) == ["remember", "view"]
    assert tool_results(stream) == [("remember", "ok")]
    assert backend.writes == [("hi", "yo")]
    assert [(t.user, t.assistant) for t in backend.recall("hi")] == [("hi", "yo")]


def _description_in_prompt(name):
    """The description of one memory tool, as the model reads it in the agent's prompt."""
    model = ScriptedModel([final_json()])
    Agent(model, tools=AutoMemory(backend=ShortTermMemory(n=5)).tools).run("q")
    catalog = json.loads(model.prompts[0])["tools"]["tool"]
    return {tool["name"]: tool["description"] for tool in catalog}[name]


def test_the_model_reads_that_delete_deletes_nothing():
    assert _description_in_prompt("delete") == (
        "Deletes nothing. Looks up stored turns with the query and only returns how many "
        "came back. That number can include turns that do not contain the query. Do not tell "
        "the user that anything was deleted."
    )


def test_the_model_reads_that_str_replace_leaves_the_original():
    assert _description_in_prompt("str_replace") == (
        "Looks up stored turns with the query. For each one that contains `old`, stores an "
        "edited copy with `old` replaced by `new`. Stores no copy if `old` is empty or if the "
        "copy would be blank or unchanged. Does not edit or delete the original turn, so the "
        "old text can still be in the memory. Do not tell the user that the old text is gone. "
        "Returns how many copies were stored."
    )


def _tool(backend, name):
    return {tool.name: tool for tool in AutoMemory(backend=backend).tools}[name]


def _pairs(turns):
    return [(turn.user, turn.assistant) for turn in turns]


def test_delete_leaves_short_term_memory_as_it_was():
    backend = ShortTermMemory(n=5)
    backend.remember(Turn(user="my phone is 0912", assistant="noted"))
    backend.remember(Turn(user="tea", assistant="25 dollars"))

    # The query is in no turn: short-term memory gives back every turn all the same.
    assert _tool(backend, "delete")(query="zzz") == 2

    assert _pairs(backend.recall("")) == [("my phone is 0912", "noted"), ("tea", "25 dollars")]


@pytest.mark.parametrize(("query", "found"), [("zzz", 0), ("phone", 1)])
def test_delete_leaves_the_markdown_file_as_it_was(tmp_path, query, found):
    backend = MarkdownMemory(tmp_path / "memo.md")
    backend.remember(Turn(user="my phone is 0912", assistant="noted"))
    backend.remember(Turn(user="tea", assistant="25 dollars"))
    before = backend.path.read_bytes()

    assert _tool(backend, "delete")(query=query) == found

    assert backend.path.read_bytes() == before


def test_str_replace_adds_a_copy_beside_the_original():
    backend = ShortTermMemory(n=5)
    backend.remember(Turn(user="my phone is 0912", assistant="noted"))
    backend.remember(Turn(user="tea", assistant="25 dollars"))

    copies = _tool(backend, "str_replace")(query="phone", old="0912", new="***")

    # "tea" came back from recall as well, but does not contain the old text.
    assert _pairs(backend.recall("")) == [
        ("my phone is 0912", "noted"),
        ("tea", "25 dollars"),
        ("my phone is ***", "noted"),
    ]
    assert copies == 1


@pytest.mark.parametrize(
    ("turn", "old", "new"),
    [
        (Turn(user="tea", assistant="25"), "", "x"),
        (Turn(user="tea", assistant="25"), "tea", "tea"),
        (Turn(user="tea", assistant="tea"), "tea", " "),
    ],
    ids=["old-is-empty", "copy-unchanged", "copy-blank"],
)
def test_str_replace_stores_no_copy(turn, old, new):
    backend = ShortTermMemory(n=5)
    backend.remember(turn)

    copies = _tool(backend, "str_replace")(query="tea", old=old, new=new)

    assert _pairs(backend.recall("")) == [(turn.user, turn.assistant)]
    assert copies == 0


def test_a_copy_can_push_the_original_out_of_a_full_short_term_memory():
    """Why the text says that the old text "can" still be in the memory, not that it is."""
    backend = ShortTermMemory(n=1)
    backend.remember(Turn(user="my phone is 0912", assistant="noted"))

    copies = _tool(backend, "str_replace")(query="phone", old="0912", new="***")

    assert _pairs(backend.recall("")) == [("my phone is ***", "noted")]
    assert copies == 1


def test_argument_schemas_of_the_memory_tools():
    schemas = {
        tool.name: tool.spec_for_llm()["args_schema"]
        for tool in AutoMemory(backend=ShortTermMemory(n=5)).tools
    }
    arguments = {
        name: (
            {key: value["type"] for key, value in schema["properties"].items()},
            schema["required"],
        )
        for name, schema in schemas.items()
    }
    assert arguments == {
        "view": ({"query": "string"}, ["query"]),
        "create": ({"user": "string", "assistant": "string"}, ["user", "assistant"]),
        "str_replace": (
            {"query": "string", "old": "string", "new": "string"},
            ["query", "old", "new"],
        ),
        "delete": ({"query": "string"}, ["query"]),
    }


def test_str_replace_copies_only_turns_that_the_query_finds(tmp_path):
    backend = MarkdownMemory(tmp_path / "memo.md")
    backend.remember(Turn(user="tea costs 25", assistant="noted"))
    backend.remember(Turn(user="noodles cost 25", assistant="noted"))

    assert _tool(backend, "str_replace")(query="noodles", old="25", new="60") == 1

    assert _pairs(backend.recall("")) == [
        ("tea costs 25", "noted"),
        ("noodles cost 25", "noted"),
        ("noodles cost 60", "noted"),
    ]


@pytest.mark.parametrize(
    ("turn", "copy"),
    [
        (Turn(user="tea", assistant=""), ("coffee", "")),
        (Turn(user="", assistant="tea"), ("", "coffee")),
        (Turn(user="tea or tea", assistant="tea, tea"), ("coffee or coffee", "coffee, coffee")),
    ],
    ids=["user-alone", "assistant-alone", "every-occurrence"],
)
def test_str_replace_edits_both_fields(turn, copy):
    backend = ShortTermMemory(n=5)
    backend.remember(turn)

    assert _tool(backend, "str_replace")(query="tea", old="tea", new="coffee") == 1

    assert _pairs(backend.recall("")) == [(turn.user, turn.assistant), copy]
