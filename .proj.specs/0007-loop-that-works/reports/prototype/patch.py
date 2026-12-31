# ruff: noqa
"""Throwaway: turns a copy of 0.7.3 into the prototype of epic 0007."""
import re, pathlib, sys
R = pathlib.Path(sys.argv[1])
def sub(path, *pairs):
    p = R/path; s = p.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:60]); s = s.replace(a, b)
    p.write_text(s)

# --- reading a reply
sub("cantus/grammar/tool_call.py",
("class GrammarError(ValueError):", '''_LINE_ENDS = re.compile("\\r\\n|[\\n\\r\\v\\f\\x1c\\x1d\\x1e\\x85\\u2028\\u2029]")


def _one_line(text: str) -> str:
    """Show every line break of ``text`` as the two characters ``\\\\n``."""
    return _LINE_ENDS.sub(r"\\\\n", text)


def _read_reply(raw: Any) -> Any:
    """Read the JSON value of a model's reply; raises ValueError with the reason (rule N+)."""
    if not isinstance(raw, str):
        raise ValueError(f"expected JSON object, got {type(raw).__name__}")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        first = exc
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"expected JSON object, got {type(exc).__name__}") from exc
    text = raw.lstrip()
    if text.startswith("<think>"):
        _, end, text = text.partition("</think>")
        text = text.lstrip() if end else ""
    if text.startswith("```"):
        text = text[3:].removeprefix("json").lstrip()
    if text.startswith("{"):
        try:
            value, stop = json.JSONDecoder().raw_decode(text)
        except (ValueError, RecursionError):
            pass
        else:
            rest = text[stop:].rstrip().removesuffix("```")
            if not rest.strip("}]" + string.whitespace) or all(c.isspace() or c in "}]" for c in rest):
                return value
    raise ValueError(f"expected JSON object, got JSONDecodeError: {first.msg}")


class GrammarError(ValueError):'''),
("import json\n", "import json\nimport re\nimport string\n"),
('''        data = json.loads(raw)
    except json.JSONDecodeError as exc:''', '''        data = _read_reply(raw)
    except ValueError as exc:'''))

# --- validated objects
sub("cantus/protocols/tool.py",
('''        dumped: dict[str, Any] = self._args_model(**args).model_dump()
        return dumped''', '''        return dict(self._args_model(**args))'''))

# --- observations
sub("cantus/core/observation.py",
('''@dataclass(frozen=True)
class ValidationErrorObservation(Observation):''', '''@accepts_legacy_keyword
@dataclass(frozen=True)
class ToolArgumentsErrorObservation(ToolErrorObservation):
    """The arguments of a Tool call did not fit the Tool."""


@dataclass(frozen=True)
class MaxRetriesObservation(Observation):
    """The run ended: one Tool failed more than `max_retries` times without a success between."""

    tool_name: str
    failures: int
    message: str


@dataclass(frozen=True)
class ValidationErrorObservation(Observation):'''))

# --- the assembler
(R/"cantus/core/prompt.py").write_text('''"""Prompt assembly: the seam that turns the agent's state into messages."""
from __future__ import annotations

import json
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Protocol

from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import ToolErrorObservation, ToolObservation, ValidationErrorObservation
from cantus.grammar.tool_call import _one_line
from cantus.model.chat import Message

RULE = """Always reply with exactly one JSON object and nothing else.
To use a tool, reply like this:
{"thought": "I need the tool.", "action": {"tool_name": "NAME", "args": {"ARGUMENT": "VALUE"}}}
To answer the user, reply like this:
{"thought": "I know the answer.", "action": {"final_answer": "TEXT"}}
Use a tool only when one fits the question. When the results are enough, reply with final_answer; if not, use the next tool."""


@dataclass(frozen=True)
class PromptContext:
    state: Any
    tools: Any
    soul: Any = None


class PromptAssembler(Protocol):
    def assemble(self, context: PromptContext) -> list[Message]: ...


def _json(value: Any) -> str:
    return _one_line(json.dumps(value, ensure_ascii=False, default=str))


class DefaultPromptAssembler:
    def assemble(self, context: PromptContext) -> list[Message]:
        tools = [_json(t) for t in context.tools.spec_for_llm()["tool"]] or ["none"]
        system = RULE + "\\n\\nTools:\\n" + "\\n".join(tools)
        if context.soul is not None:
            system = context.soul.to_system_prompt() + "\\n\\n" + system
        messages = [Message("system", system), Message("user", context.state.query)]
        for event in context.state.stream:
            if isinstance(event, CallToolAction):
                messages.append(Message("assistant", _json({"thought": event.thought, "action": {"tool_name": event.tool_name, "args": event.args}})))
            elif isinstance(event, FinalAnswerAction):
                messages.append(Message("assistant", _json({"thought": event.thought, "action": {"final_answer": event.answer}})))
            else:
                if isinstance(event, ToolObservation):
                    text = f"Result of {event.tool_name}: {_one_line(repr(event.result))}"
                elif isinstance(event, ToolErrorObservation):
                    text = f"Error from {event.tool_name}: {_one_line(repr(event.message))}"
                elif isinstance(event, ValidationErrorObservation):
                    if event.validator_name in ("action_parse", "non_empty_final_answer"):
                        text = f"Your last reply was not accepted. {event.feedback}"
                    else:
                        text = f"The check {event.validator_name} failed: {_one_line(repr(event.feedback))}"
                else:
                    text = _one_line(repr(event))
                messages.append(Message("user", text + "\\nReply with one JSON object."))
        return messages


def _checked_messages(assembler: Any, value: Any) -> list[Message]:
    wrong = None
    if not isinstance(value, list):
        wrong = type(value).__name__
        if hasattr(value, "close"):
            value.close()
    elif not value:
        wrong = "an empty list"
    else:
        for m in value:
            if not isinstance(m, Message):
                wrong = f"a list with a {type(m).__name__}"
            elif not isinstance(m.content, str) or m.role not in ("system", "user", "assistant", "tool"):
                wrong = f"a Message with role {m.role!r} and content of type {type(m.content).__name__}"
            if wrong:
                break
    if wrong:
        raise TypeError(f"{type(assembler).__name__}.assemble() must return a non-empty list of Message, got {wrong}")
    return value


def _joined(messages: list[Message]) -> list[Message]:
    out: list[Message] = []
    for m in messages:
        last = out[-1] if out else None
        if last and last.role == m.role != "tool" and not (last.tool_calls or m.tool_calls):
            out[-1] = replace(last, content=last.content + "\\n\\n" + m.content)
        else:
            out.append(m)
    return out


def _takes_messages(model: Any) -> bool:
    if "generate" in getattr(model, "__dict__", {}):
        return False
    for cls in type(model).__mro__:
        if "generate_messages" in vars(cls):
            return True
        if "generate" in vars(cls):
            return False
    return False


def _ask(model: Any, messages: list[Message]) -> Any:
    messages = _joined(messages)
    if _takes_messages(model):
        return model.generate_messages(messages)
    return model.generate("\\n\\n".join(m.content for m in messages))
''')

sub("cantus/model/bridge.py", ('''        messages: list[Message] = []
        if self._system:
            messages.append(Message(role="system", content=self._system))
        messages.append(Message(role="user", content=prompt))
        response = self._chat.chat(messages, **kwargs)
''', '''        return self._send([Message(role="user", content=prompt)], **kwargs)

    def generate_messages(self, messages: list[Message], **kwargs: Any) -> str:
        """Like ``generate``, for messages with roles."""
        return self._send(list(messages), **kwargs)

    def _send(self, messages: list[Message], **kwargs: Any) -> str:
        if self._system:
            if messages and messages[0].role == "system":
                first = messages.pop(0)
                messages.insert(0, Message(role="system", content=self._system + "\\n\\n" + first.content))
            else:
                messages.insert(0, Message(role="system", content=self._system))
        response = self._chat.chat(messages, **kwargs)
'''), ("stacklevel=2", "stacklevel=3"))

# --- the agent
sub("cantus/core/agent.py",
("from cantus.grammar.tool_call import _action_name\n", '''from cantus.core.prompt import DefaultPromptAssembler, PromptContext, _ask, _checked_messages
from cantus.grammar.tool_call import _action_name, _one_line, _read_reply
from cantus.core.observation import MaxRetriesObservation, ToolArgumentsErrorObservation
import functools
import inspect
'''),
("def _both_keywords_allowed(", '''class _AssemblerField:
    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return None
        return obj.__dict__.setdefault("_cantus_prompt_assembler", DefaultPromptAssembler())

    def __set__(self, obj: Any, value: Any) -> None:
        if value is None or isinstance(value, _AssemblerField):
            value = DefaultPromptAssembler()
        elif isinstance(value, type) or not callable(getattr(value, "assemble", None)):
            raise TypeError(f"prompt_assembler must be an object with a method assemble(context), got {value!r}")
        obj.__dict__["_cantus_prompt_assembler"] = value


def _checked(fn: Any) -> Any:
    """Wrap one class's allow_tool, so that super() too can only give True or False."""
    @functools.wraps(fn)
    def allow_tool(self: Any, *a: Any, **k: Any) -> bool:
        answer = fn(self, *a, **k)
        if answer is True or answer is False:
            return bool(answer)
        if inspect.iscoroutine(answer):
            answer.close()
        raise TypeError(f"{fn.__qualname__}() must return True or False, got {type(answer).__name__}. Did you forget \\"return\\"?")
    allow_tool._cantus_checked = allow_tool  # type: ignore[attr-defined]
    return allow_tool


def _named(tool: Any, args: tuple[Any, ...], kwargs: dict[str, Any]) -> dict[str, Any]:
    """What the Tool will receive, by name, with the defaults it fills in itself."""
    sig = inspect.signature(getattr(type(tool), "_fn", None) or tool.run)
    bound = sig.bind(*args, **kwargs)
    bound.apply_defaults()
    out: dict[str, Any] = {}
    for name, value in bound.arguments.items():
        if sig.parameters[name].kind is inspect.Parameter.VAR_KEYWORD:
            out.update(value)
        else:
            out[name] = value
    return out


def _no_coroutine(value: Any, what: str) -> Any:
    if inspect.iscoroutine(value):
        value.close()
        raise TypeError(f"{what} is \\"async def\\", which cantus does not run yet. Write it with \\"def\\".")
    return value


def _both_keywords_allowed('''),
('''    soul: "Soul | None" = field(default=None, kw_only=True)
''', '''    soul: "Soul | None" = field(default=None, kw_only=True)
    prompt_assembler: Any = field(default=_AssemblerField(), kw_only=True, compare=False, repr=False)  # type: ignore[assignment]
'''),
('''        super().__init_subclass__(**kwargs)
''', '''        super().__init_subclass__(**kwargs)
        if hasattr(cls, "_build_prompt"):
            raise TypeError(f"{cls.__name__} defines _build_prompt, which cantus 0.8.0 no longer calls")
        mro = cls.__mro__
        for i, c in enumerate(mro):
            fn = vars(c).get("allow_tool")
            if c is Agent or fn is None:
                continue
            if i > mro.index(Agent):
                raise TypeError(f"{c.__name__}.allow_tool would never be asked: write {c.__name__} in front of the agent class, class {cls.__name__}({c.__name__}, Agent)")
            if not inspect.isfunction(fn) or inspect.iscoroutinefunction(fn):
                raise TypeError(f"{c.__name__}.allow_tool has to be a plain method: def allow_tool(self, tool_name, args)")
            if getattr(fn, "_cantus_checked", None) is not fn:
                setattr(c, "allow_tool", _checked(fn))
'''),
('''        soul: "Soul | None" = None,
        registry''', '''        soul: "Soul | None" = None,
        prompt_assembler: Any = None,
        registry'''),
("        self.soul = soul\n", "        self.soul = soul\n        self.prompt_assembler = prompt_assembler\n"),
('''        prompt = self._build_prompt(state)
        raw = self.model.generate(prompt)
        return self._parse_action(raw)
''', '''        assembler = self.prompt_assembler
        messages = assembler.assemble(PromptContext(state, self.registry, self.soul))
        return self._parse_action(_ask(self.model, _checked_messages(assembler, messages)))

    def allow_tool(self, tool_name: str, args: dict[str, Any]) -> bool:
        """Say whether a Tool call may run. Override it; the default allows every call."""
        return True
'''),
('''        state = AgentState(query=query)
        retries_for_last_action = 0
''', '''        if type(max_retries) is not int or max_retries < 0:
            raise ValueError(f"max_retries must be a whole number, 0 or more, got {max_retries!r}")
        state = AgentState(query=query)
        failures: dict[str, int] = {}
'''),
('''                state.stream.append(outcome)
                if isinstance(outcome, ValidationErrorObservation):
                    if retries_for_last_action < max_retries:
                        retries_for_last_action += 1
                        continue
                retries_for_last_action = 0
                continue
''', '''                state.stream.append(outcome)
                continue
'''),
('''                if isinstance(obs, ValidationErrorObservation):
                    if retries_for_last_action < max_retries:
                        retries_for_last_action += 1
                        continue
                    # Out of retries; let the loop continue, the LLM
                    # will see the failure and decide.
                retries_for_last_action = 0
                continue
''', '''                name = action.tool_name
                if isinstance(obs, ToolObservation):
                    failures.pop(name, None)
                elif isinstance(obs, (ToolArgumentsErrorObservation, ValidationErrorObservation)):
                    failures[name] = failures.get(name, 0) + 1
                    if failures[name] > max_retries:
                        text = obs.feedback if isinstance(obs, ValidationErrorObservation) else obs.message
                        state.stream.append(MaxRetriesObservation(name, failures[name], text))
                        return state
'''))
p = R/"cantus/core/agent.py"; s = p.read_text()
a = s.index("    def _build_prompt(self"); b = s.index("    def _parse_action(self"); s = s[:a] + s[b:]
s = s.replace('''            data = json.loads(raw)
        except json.JSONDecodeError as exc:''', '''            data = _read_reply(raw)
        except ValueError as exc:''').replace('detail=f"expected JSON object, got JSONDecodeError: {exc.msg}",\n                    raw=raw,', 'detail=str(exc),\n                    raw=raw if isinstance(raw, str) else repr(raw),')
s = s.replace('preview.replace("\\n", "\\\\n")', "_one_line(preview)")
a = s.index("            return ToolErrorObservation(\n                tool_name=action.tool_name,\n                message=f\"args validation"); s = s[:a] + s[a:].replace("ToolErrorObservation(", "ToolArgumentsErrorObservation(", 1)
s = s.replace("pre_out = pre_hook(**args) if isinstance(args, dict) else pre_hook(args)", 'pre_out = _no_coroutine(pre_hook(**args), "the pre_hook")')
a = s.index('            args = pre_out if isinstance(pre_out, dict)'); b = s.index("        post_hook = getattr(instance")
s = s[:a] + '''            call = ((), pre_out) if isinstance(pre_out, dict) else ((pre_out,), {})
        else:
            call = ((), args)

        try:
            named = _named(instance, *call)
        except TypeError as exc:
            return ToolErrorObservation(tool_name=action.tool_name, message=f"TypeError: {exc}")
        shown = dict(named)
        allowed = self.allow_tool(action.tool_name, shown)
        if shown.keys() != named.keys() or any(shown[k] is not named[k] for k in named):
            raise TypeError(f"{type(self).__name__}.allow_tool() must not change args; use a pre_hook for that")
        if allowed is False:
            return ToolErrorObservation(tool_name=action.tool_name, message="not allowed")
        if allowed is not True:
            if inspect.iscoroutine(allowed):
                allowed.close()
            raise TypeError(f"{type(self).__name__}.allow_tool() must return True or False, got {type(allowed).__name__}. Did you forget \\"return\\"?")

        try:
            result = _no_coroutine(instance(*call[0], **call[1]), f"the Tool '{action.tool_name}'")
        except Exception as exc:
            return ToolErrorObservation(
                tool_name=action.tool_name,
                message=f"{type(exc).__name__}: {exc}",
            )

''' + s[b:]
a = "instance.validate_args(action.args)"; assert s.count(a) == 1; s = s.replace(a, "instance.validate_args(copy.deepcopy(action.args))")
s = s.replace("result = post_hook(result)", 'result = _no_coroutine(post_hook(result), "the post_hook")')
p.write_text(s)
s = (R/"cantus/__init__.py").read_text()
s = s.replace("from cantus.core.registry import Registry, get", "from cantus.core.observation import MaxRetriesObservation, ToolArgumentsErrorObservation  # noqa\nfrom cantus.core.prompt import DefaultPromptAssembler, PromptAssembler, PromptContext  # noqa\nfrom cantus.core.registry import Registry, get", 1)
(R/"cantus/__init__.py").write_text(s)
