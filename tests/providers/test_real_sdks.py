"""The Anthropic and Gemini adapters against the real SDKs (T-0095).

Only the network is replaced: a server on this computer takes the request and gives a prepared answer.
So the SDK checks what the adapter hands it, and the adapter reads what the SDK makes of an answer.
A missing SDK is an error here, not a skip: fakes that take every argument hid the faults of 0.7.2.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import warnings
from collections.abc import Callable, Iterable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import anthropic  # noqa: F401
import pytest
from google.genai import types

from cantus import Agent, ChatModelAsHandle, load_chat_model
from cantus.core.action import FinalAnswerAction
from cantus.model.chat import ChatModel, Message, ToolCall

ANSWER = '{"action": {"final_answer": "ok"}}'
ASK = [Message(role="user", content="hi")]
ASK_BRIEFLY = [Message(role="system", content="be brief"), *ASK]


class Provider(ThreadingHTTPServer):
    """`answer`: what a request gets. `pieces`: what a streaming request gets, each with what stands before its data.
    `bodies` and `paths`: what was sent, and to where."""

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), _Handler)
        self.answer: dict[str, Any] = {}
        self.pieces: list[tuple[str, dict[str, Any]]] = []
        self.bodies: list[dict[str, Any]] = []
        self.paths: list[str] = []

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"

    @property
    def body(self) -> dict[str, Any]:
        [only] = self.bodies
        return only


class _Handler(BaseHTTPRequestHandler):
    server: Provider

    def log_message(self, *args: Any) -> None: ...

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.bodies.append(body)
        self.server.paths.append(self.path.split("?")[0])
        if body.get("stream") or ":stream" in self.path:
            kind = "text/event-stream"
            answer = "".join(f"{name}data: {json.dumps(data)}\r\n\r\n" for name, data in self.server.pieces)
        else:
            kind, answer = "application/json", json.dumps(self.server.answer)
        self.send_response(200)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(answer.encode())))
        self.end_headers()
        self.wfile.write(answer.encode())


@pytest.fixture
def provider(monkeypatch: pytest.MonkeyPatch) -> Iterator[Provider]:
    for name in list(os.environ):
        if "PROXY" in name.upper() or name.startswith(("ANTHROPIC_", "GOOGLE_", "GEMINI_")):
            monkeypatch.delenv(name)
    monkeypatch.setenv("NO_PROXY", "*")  # nor a proxy from the settings of the system
    with Provider() as server:
        threading.Thread(target=server.serve_forever, args=[0.01], daemon=True).start()
        yield server
        server.shutdown()


def claude(provider: Provider) -> ChatModel:
    return load_chat_model("anthropic/claude-sonnet-5-5", api_key="placeholder", base_url=provider.url, max_retries=0)


def claude_says(*content: dict[str, Any], stop: str = "end_turn") -> dict[str, Any]:
    return {
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-sonnet-5-5", "content": list(content),
        "stop_reason": stop, "stop_sequence": None, "usage": {"input_tokens": 3, "output_tokens": 2},
    }  # fmt: skip


def text(value: str) -> dict[str, Any]:
    return {"type": "text", "text": value}


THINKING = {"type": "thinking", "thinking": "", "signature": "c2ln"}


def claude_streams(*texts: str) -> list[tuple[str, dict[str, Any]]]:
    pieces: list[dict[str, Any]] = [
        {"type": "message_start", "message": {**claude_says(), "stop_reason": None}},
        {"type": "content_block_start", "index": 0, "content_block": text("")},
        *({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": t}} for t in texts),
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 2}},
        {"type": "message_stop"},
    ]
    return [(f"event: {piece['type']}\r\n", piece) for piece in pieces]


def run_agent(model: ChatModel, system: str | None) -> list[Any]:
    return list(Agent(model=ChatModelAsHandle(model, system=system)).run("hi").stream)


# --- Anthropic ----------------------------------------------------------------


@pytest.mark.parametrize("system", [None, "be brief"])
def test_the_readme_way_works_with_claude(provider: Provider, system: str | None) -> None:
    provider.answer = claude_says(THINKING, text(ANSWER))

    [event] = run_agent(claude(provider), system)

    assert isinstance(event, FinalAnswerAction) and event.answer == "ok"
    assert json.loads(provider.body["messages"][0]["content"])["query"] == "hi"
    assert {k: v for k, v in provider.body.items() if k != "messages"} == {
        "model": "claude-sonnet-5-5", "max_tokens": 16_000, **({"system": system} if system else {})
    }  # fmt: skip


def test_claude_streams_without_max_tokens(provider: Provider) -> None:
    provider.pieces = claude_streams("Hel", "lo")

    assert list(claude(provider).stream(ASK_BRIEFLY)) == ["Hel", "lo"]
    assert provider.body["max_tokens"] == 16_000
    assert provider.body["system"] == "be brief"


def test_the_callers_max_tokens_goes_to_claude_unchanged(provider: Provider) -> None:
    provider.answer, provider.pieces = claude_says(text("ok")), claude_streams("ok")
    model = claude(provider)

    model.chat(ASK, max_tokens=64)
    list(model.stream(ASK, max_tokens=64))

    assert [body["max_tokens"] for body in provider.bodies] == [64, 64]


def test_the_other_arguments_go_to_claude_too(provider: Provider) -> None:
    provider.answer, provider.pieces = claude_says(text("ok")), claude_streams("ok")
    model = claude(provider)

    model.chat(ASK, temperature=0.5, stop_sequences=["END"])
    list(model.stream(ASK, temperature=0.5, stop_sequences=["END"]))

    assert [(body["temperature"], body["stop_sequences"], body["max_tokens"]) for body in provider.bodies] == [(0.5, ["END"], 16_000)] * 2


def test_claude_gets_tools_and_their_results(provider: Provider) -> None:
    provider.answer = claude_says({"type": "tool_use", "id": "toolu_1", "name": "add", "input": {"a": 1}}, stop="tool_use")
    provider.pieces = claude_streams("ok")
    tools = [{"name": "add", "description": "Add.", "input_schema": {"type": "object", "properties": {"a": {"type": "integer"}}}}]
    model = claude(provider)

    asked = model.chat(ASK, tools=tools)
    list(model.stream(ASK, tools=tools))
    model.chat([*ASK, asked.message, Message(role="tool", content="2", tool_call_id="toolu_1", name="add")])

    assert asked.message.tool_calls == [ToolCall(id="toolu_1", name="add", arguments={"a": 1})]
    assert (asked.stop_reason, asked.usage) == ("tool_use", {"input_tokens": 3, "output_tokens": 2})
    first, streamed, second = provider.bodies
    assert first["tools"] == streamed["tools"] == tools
    assert second["messages"][1:] == [
        {"role": "assistant", "content": [{"type": "tool_use", "id": "toolu_1", "name": "add", "input": {"a": 1}}]},
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_1", "content": "2"}]},
    ]


# --- Google Gemini ------------------------------------------------------------


def gemini(provider: Provider) -> ChatModel:
    return load_chat_model("google/gemini-3.6-flash", api_key="placeholder", http_options={"base_url": provider.url})


def gemini_says(*parts: dict[str, Any], finish: str = "STOP", **usage: int) -> dict[str, Any]:
    """An answer of `generateContent`. A field without a value is left out, as the API does."""
    return {
        "candidates": [{"content": {"role": "model", **({"parts": list(parts)} if parts else {})}, "finishReason": finish, "index": 0}],
        "usageMetadata": usage or {"promptTokenCount": 3, "candidatesTokenCount": 2, "totalTokenCount": 5},
        "modelVersion": "gemini-3.6-flash",
        "responseId": "r1",
    }  # fmt: skip


def gemini_streams(*answers: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    return [("", answer) for answer in answers]


def talk(model: ChatModel, how: str, messages: list[Message], /, **kwargs: Any) -> None:
    if how == "chat":
        model.chat(messages, **kwargs)
    else:
        assert list(model.stream(messages, **kwargs)) == ["ok"]


CHAT_AND_STREAM = pytest.mark.parametrize("how", ["chat", "stream"])
ADD = {"function_declarations": [{"name": "add", "description": "Add.", "parameters": {"type": "OBJECT", "properties": {"a": {"type": "INTEGER"}}}}]}
ADD_AS_SENT = {"functionDeclarations": ADD["function_declarations"]}


def system_of(body: dict[str, Any]) -> str | None:
    return body["systemInstruction"]["parts"][0]["text"] if "systemInstruction" in body else None


@pytest.fixture
def ok(provider: Provider) -> Provider:
    provider.answer, provider.pieces = gemini_says({"text": "ok"}), gemini_streams(gemini_says({"text": "ok"}))
    return provider


@pytest.mark.parametrize("system", [None, "be brief"])
def test_the_readme_way_works_with_gemini(provider: Provider, system: str | None) -> None:
    provider.answer = gemini_says({"text": ANSWER, "thoughtSignature": "c2ln"})

    [event] = run_agent(gemini(provider), system)

    assert isinstance(event, FinalAnswerAction) and event.answer == "ok"
    assert system_of(provider.body) == system
    assert provider.paths == ["/v1beta/models/gemini-3.6-flash:generateContent"]


@CHAT_AND_STREAM
def test_gemini_gets_system_text_tools_and_arguments_where_the_api_wants_them(ok: Provider, how: str) -> None:
    talk(gemini(ok), how, ASK_BRIEFLY, tools=[ADD], temperature=0.5, max_output_tokens=64)

    assert system_of(ok.body) == "be brief"
    assert ok.body["tools"] == [ADD_AS_SENT]
    assert ok.body["generationConfig"] == {"temperature": 0.5, "maxOutputTokens": 64}
    assert ok.body["contents"] == [{"role": "user", "parts": [{"text": "hi"}]}]


@CHAT_AND_STREAM
@pytest.mark.parametrize("alone", ["system", "tools", "temperature", "nothing"])
def test_gemini_gets_each_of_them_alone(ok: Provider, how: str, alone: str) -> None:
    kwargs: dict[str, Any] = {"tools": {"tools": [ADD]}, "temperature": {"temperature": 0.5}}.get(alone, {})
    talk(gemini(ok), how, ASK_BRIEFLY if alone == "system" else ASK, **kwargs)

    assert system_of(ok.body) == ("be brief" if alone == "system" else None)
    assert ("tools" in ok.body) == (alone == "tools")
    assert ok.body.get("generationConfig", {}) == ({"temperature": 0.5} if alone == "temperature" else {})


@CHAT_AND_STREAM
@pytest.mark.parametrize("form", ["dict", "camelCase", "object"])
def test_the_callers_config_for_gemini_is_merged(ok: Provider, how: str, form: str) -> None:
    own: Any = {"system_instruction": "from config", "tools": [{"function_declarations": [{"name": "old"}]}], "temperature": 0.1, "top_p": 0.9}
    if form == "camelCase":
        own = {"systemInstruction": own["system_instruction"], "tools": own["tools"], "temperature": 0.1, "topP": 0.9}
    if form == "object":
        own = types.GenerateContentConfig(**own)
    before = repr(own)
    model = gemini(ok)

    talk(model, how, ASK, config=own)
    talk(model, how, ASK_BRIEFLY, config=own, tools=[ADD], temperature=0.5)

    kept, over = ok.bodies
    assert (system_of(kept), kept["tools"]) == ("from config", [{"functionDeclarations": [{"name": "old"}]}])
    assert kept["generationConfig"] == {"temperature": 0.1, "topP": 0.9}
    assert (system_of(over), over["tools"]) == ("be brief", [ADD_AS_SENT])
    assert over["generationConfig"] == {"temperature": 0.5, "topP": 0.9}
    assert repr(own) == before


@CHAT_AND_STREAM
def test_model_and_contents_can_still_be_given_in_the_call(ok: Provider, how: str) -> None:
    talk(gemini(ok), how, ASK, model="other", contents="hello", temperature=0.5)

    assert ok.paths[0].startswith("/v1beta/models/other:")
    assert ok.body["contents"][0]["parts"] == [{"text": "hello"}]


@CHAT_AND_STREAM
def test_an_argument_that_gemini_does_not_know_is_refused_without_its_value(ok: Provider, how: str) -> None:
    with pytest.raises(TypeError, match="api_key, temprature") as caught:
        talk(gemini(ok), how, ASK, temprature=1, api_key="a-secret", topP=0.9)

    assert "a-secret" not in str(caught.value) and "topP" not in str(caught.value)
    assert ok.bodies == []


def function_named_add(ran: list[int]) -> Any:
    def add(a):  # type: ignore[no-untyped-def]
        """Add."""
        ran.append(a)
        return a

    add.__annotations__ = {"a": int, "return": int}  # not as text, which the SDK cannot read
    return add


@pytest.mark.parametrize("tool", [ADD, "function"], ids=["declaration", "function"])
def test_tools_make_the_sdk_log_no_warning(ok: Provider, caplog: pytest.LogCaptureFixture, tool: Any) -> None:
    talk(gemini(ok), "chat", ASK, tools=[function_named_add([]) if tool == "function" else tool])

    assert [r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING] == []


def test_a_python_function_among_the_tools_is_offered_and_not_run(provider: Provider) -> None:
    ran: list[int] = []
    provider.answer = gemini_says(CALL)
    model = gemini(provider)
    got = model.chat(ASK, tools=[function_named_add(ran)])

    assert (ran, got.message.tool_calls, got.stop_reason) == ([], A_CALL, "tool_use")
    assert provider.body["tools"][0]["functionDeclarations"][0]["name"] == "add"


def test_the_sdk_runs_functions_that_are_only_in_the_callers_config(provider: Provider) -> None:
    ran: list[int] = []
    provider.answer = gemini_says(CALL)

    gemini(provider).chat(ASK, config={"tools": [function_named_add(ran)]})

    assert ran and set(ran) == {1}


def test_the_sdk_runs_functions_when_the_callers_config_asks_for_it(provider: Provider) -> None:
    ran: list[int] = []
    provider.answer = gemini_says(CALL)
    config = {"automatic_function_calling": {"maximum_remote_calls": 2}}

    gemini(provider).chat(ASK, tools=[function_named_add(ran)], config=config)

    assert ran == [1, 1]


CALL = {"functionCall": {"name": "add", "args": {"a": 1}}}
CODE = {"executableCode": {"language": "PYTHON", "code": "1"}}
THOUGHT = {"text": "a plan", "thought": True}
SIGNED = {"thoughtSignature": "c2ln"}
A_CALL = [ToolCall(id="add", name="add", arguments={"a": 1})]


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        pytest.param(gemini_says({"text": "a"}, {"text": "b"}), ("ab", [], "end_turn", 3, 2), id="text"),
        pytest.param(gemini_says(finish="MAX_TOKENS", promptTokenCount=3, thoughtsTokenCount=7), ("", [], "max_tokens", 3, 0), id="cut off while thinking"),
        pytest.param(gemini_says({"text": "ok"}, thoughtsTokenCount=7), ("ok", [], "end_turn", 0, 0), id="no counts"),
        pytest.param({"candidates": [{"content": {"parts": [{"text": "ok"}]}}], "usageMetadata": {}}, ("ok", [], "end_turn", 0, 0), id="no reason"),
        pytest.param(gemini_says({"text": "a"}, CODE, {"text": "b"}), ("ab", [], "end_turn", 3, 2), id="neither text nor call"),
        pytest.param(gemini_says(THOUGHT, {"text": "ok"}), ("ok", [], "end_turn", 3, 2), id="a thought"),
        pytest.param(gemini_says(CALL), ("", A_CALL, "tool_use", 3, 2), id="a call"),
        pytest.param(gemini_says({"text": "ok", **SIGNED}, {**CALL, **SIGNED}, promptTokenCount=3, candidatesTokenCount=2, thoughtsTokenCount=7), ("ok", A_CALL, "tool_use", 3, 2), id="Gemini 3"),
        pytest.param(gemini_says(CALL, finish="MAX_TOKENS"), ("", A_CALL, "max_tokens", 3, 2), id="cut off at a call"),
    ],
)  # fmt: skip
def test_answers_of_gemini_are_read(provider: Provider, answer: dict[str, Any], expected: tuple[Any, ...]) -> None:
    provider.answer = answer

    got = gemini(provider).chat(ASK)

    assert got.usage is not None
    assert (got.message.content, got.message.tool_calls, got.stop_reason, got.usage["input_tokens"], got.usage["output_tokens"]) == expected


def the_sdk_reads(finish: str) -> bool:
    """Asked of the SDK itself: google-genai 0.8 reads a reason it does not know, but not on Python 3.10; 0.3 to 0.7 refuse it.

    pydantic 2.7 hands on the enum's ValueError; from 2.8 on it is a ValidationError, which is one as well.
    """
    try:
        types.GenerateContentResponse.model_validate({"candidates": [{"finish_reason": finish}]})
    except ValueError:
        return False
    return True


@pytest.mark.parametrize("part", [{"text": "ok"}, CALL], ids=["text", "call"])
@pytest.mark.parametrize("finish", ["MISSING_THOUGHT_SIGNATURE", "UNEXPECTED_TOOL_CALL", "IMAGE_SAFETY"])
def test_a_finish_reason_that_the_sdk_does_not_know_is_an_error(provider: Provider, finish: str, part: dict[str, Any]) -> None:
    provider.answer = gemini_says(part, finish=finish)
    model = gemini(provider)

    if the_sdk_reads(finish):  # as a member of its enum, and that member is false
        assert model.chat(ASK).stop_reason == "error"
    else:
        with pytest.raises(ValueError, match=finish):
            model.chat(ASK)


def test_a_prompt_that_gemini_blocks_is_an_error_without_text(provider: Provider) -> None:
    provider.answer = {"promptFeedback": {"blockReason": "SAFETY"}, "usageMetadata": {"promptTokenCount": 3}}

    got = gemini(provider).chat(ASK)

    assert (got.message.content, got.stop_reason) == ("", "error")


def test_gemini_streams_the_answer_only(provider: Provider) -> None:
    provider.pieces = gemini_streams(
        gemini_says(THOUGHT), gemini_says({"text": "Hel"}), gemini_says(THOUGHT, {"text": "lo", **SIGNED}), gemini_says(CALL), gemini_says(CODE),
        gemini_says(promptTokenCount=3, thoughtsTokenCount=7), {"usageMetadata": {"promptTokenCount": 3}},
    )  # fmt: skip

    assert list(gemini(provider).stream(ASK)) == ["Hel", "lo"]


def test_the_result_of_a_tool_goes_to_gemini_as_a_user(provider: Provider) -> None:
    provider.answer = gemini_says(CALL)
    model = gemini(provider)

    asked = model.chat(ASK)
    model.chat([*ASK, asked.message, Message(role="tool", content="2", tool_call_id="add", name="add")])

    assert provider.bodies[1]["contents"][1:] == [
        {"role": "model", "parts": [CALL]},
        {"role": "user", "parts": [{"functionResponse": {"name": "add", "response": {"result": "2"}}}]},
    ]


# --- An answer that was cut off -----------------------------------------------


CUT_OFF = (
    "The model's answer was cut off at the output limit (stop_reason: max_tokens). It may be incomplete or empty. "
    "Try a smaller task, or ask for a shorter answer."
)


def ours(caught: Iterable[warnings.WarningMessage]) -> list[tuple[str, str]]:
    """Without those of pydantic: anthropic 0.40 has no thinking blocks, and dumping one makes it warn."""
    return [(str(w.message), w.filename) for w in caught if "Pydantic" not in str(w.message)]


@pytest.mark.parametrize("said", ['{"action": {"final_', ""])
@pytest.mark.parametrize("which", [claude, gemini])
def test_an_answer_that_was_cut_off_warns(provider: Provider, which: Callable[[Provider], ChatModel], said: str) -> None:
    if which is claude:
        provider.answer = claude_says(THINKING, *([text(said)] if said else []), stop="max_tokens")
    else:
        provider.answer = gemini_says(*([{"text": said}] if said else []), finish="MAX_TOKENS")
    handle = ChatModelAsHandle(which(provider))

    with pytest.warns(UserWarning) as caught:
        assert handle.generate("hi") == said

    assert ours(caught) == [(CUT_OFF, __file__)]


def test_an_agent_that_is_cut_off_on_every_turn_says_so_once(provider: Provider) -> None:
    provider.answer = claude_says(THINKING, stop="max_tokens")

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("default")
        run_agent(claude(provider), None)

    assert len(provider.bodies) == 8
    assert [text for text, _ in ours(caught)] == [CUT_OFF]


@pytest.mark.parametrize("stop", ["end_turn", "stop_sequence", "refusal"])
def test_another_reason_to_stop_does_not_warn(provider: Provider, stop: str) -> None:
    provider.answer = claude_says(text("ok"), stop=stop)

    with warnings.catch_warnings():
        warnings.filterwarnings("error", message="The model's answer")
        assert ChatModelAsHandle(claude(provider)).generate("hi") == "ok"
