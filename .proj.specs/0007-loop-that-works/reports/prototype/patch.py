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


_SURROGATES = re.compile("[\\ud800-\\udfff]")


def _one_line(text: str) -> str:
    """Line breaks as backslash-n, lone surrogates as their escape."""
    text = _LINE_ENDS.sub(r"\\\\n", text)
    return _SURROGATES.sub(lambda m: f"\\\\u{ord(m[0]):04x}", text)


def _read_reply(raw: Any) -> Any:
    """Read the JSON value of a model's reply; raises ValueError with the reason (rule N+)."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        first = exc
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"expected JSON object, got {type(exc).__name__}") from exc
    if not isinstance(raw, str):
        raise ValueError(f"expected JSON object, got JSONDecodeError: {first.msg}")
    text = raw.lstrip()
    if text.startswith("<think>"):
        _, end, text = text.partition("</think>")
        text = text.lstrip() if end else ""
    if text.startswith("```"):
        text = text[3:].removeprefix("json").lstrip()
    if text.startswith("{"):
        try:
            value, stop = json.JSONDecoder().raw_decode(text)
        except json.JSONDecodeError:
            pass
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"expected JSON object, got {type(exc).__name__}") from exc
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
        before = None
        for event in context.state.stream:
            called, before = isinstance(before, CallToolAction), event
            if isinstance(event, CallToolAction):
                messages.append(Message("assistant", _json({"thought": event.thought, "action": {"tool_name": event.tool_name, "args": event.args}})))
            elif isinstance(event, FinalAnswerAction):
                messages.append(Message("assistant", _json({"thought": event.thought, "action": {"final_answer": event.answer}})))
            else:
                if isinstance(event, ToolObservation):
                    text = f"Result of {_one_line(event.tool_name)}: {_one_line(repr(event.result))}"
                elif isinstance(event, ToolErrorObservation):
                    text = f"Error from {_one_line(event.tool_name)}: {_one_line(repr(event.message))}"
                elif isinstance(event, ValidationErrorObservation):
                    if not called and event.validator_name in ("action_parse", "non_empty_final_answer"):
                        text = f"Your last reply was not accepted. {event.feedback}"
                    else:
                        text = f"The validator {_one_line(event.validator_name)} rejected the result: {_one_line(repr(event.feedback))}"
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
                wrong = "a Message whose content is no str" if not isinstance(m.content, str) else "a Message whose role is not system, user, assistant or tool"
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
    from cantus.model.bridge import _GENERATE, ChatModelAsHandle

    if "generate" in getattr(model, "__dict__", {}):
        return False
    if isinstance(model, ChatModelAsHandle) and type(model).generate is not _GENERATE:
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
        name, raw = "generate_messages", model.generate_messages(messages)
    else:
        name, raw = "generate", model.generate("\\n\\n".join(m.content for m in messages))
    if not isinstance(raw, str):
        if hasattr(raw, "close"):
            raw.close()
        raise TypeError(f"{type(model).__name__}.{name}() must return a str, got {type(raw).__name__}")
    return raw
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
q = R/"cantus/model/bridge.py"; q.write_text(q.read_text() + "\n\n_GENERATE = ChatModelAsHandle.generate\n")
sub("cantus/serve/introspection.py", ('return f"ToolErrorObservation tool={event.tool_name!r}"', 'return f"{type(event).__name__} tool={event.tool_name!r}"\n    if isinstance(event, MaxRetriesObservation):\n        return f"MaxRetriesObservation tool={event.tool_name!r} failures={event.failures}"'),
("from cantus.core.observation import ToolErrorObservation, ToolObservation", "from cantus.core.observation import MaxRetriesObservation, ToolErrorObservation, ToolObservation"))

# --- the agent
sub("cantus/core/agent.py",
("from cantus.grammar.tool_call import _action_name\n", '''from cantus.core.prompt import DefaultPromptAssembler, PromptContext, _ask, _checked_messages
from cantus.grammar.tool_call import _action_name, _one_line, _read_reply
from cantus.core.observation import MaxRetriesObservation, ToolArgumentsErrorObservation
import dataclasses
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


def _checked(fn: Any, owner: str) -> Any:
    """Wrap one class's allow_tool, so that super() too can only give True or False."""
    @functools.wraps(fn)
    def allow_tool(self: Any, *a: Any, **k: Any) -> bool:
        answer = fn(self, *a, **k)
        if answer is True or answer is False:
            return bool(answer)
        if inspect.iscoroutine(answer):
            answer.close()
        raise TypeError(f"{owner}.allow_tool() must return True or False, got {type(answer).__name__}. Did you forget \\"return\\"?")
    allow_tool._cantus_checked = allow_tool  # type: ignore[attr-defined]
    return allow_tool


def _plain_copy(value: Any) -> Any:
    """Copy dicts and lists, as JSON makes them; every other object stays the same one."""
    if type(value) is dict:
        return {k: _plain_copy(v) for k, v in value.items()}
    if type(value) is list:
        return [_plain_copy(v) for v in value]
    return value


def _same(a: Any, b: Any) -> bool:
    try:
        return a is b or (type(a) is type(b) and bool(a == b))
    except Exception:
        return False


class _Args:
    """The arguments of one call, as objects for the Tool and as plain data for its hooks."""

    def __init__(self, tool: Any, raw: dict[str, Any]) -> None:
        self.model = tool._args_model
        self.first = self.model(**_plain_copy(raw))
        self.objects = dict(self.first)

    def plain(self) -> dict[str, Any]:
        out: dict[str, Any] = self.first.model_dump()
        return out

    def after(self, given: dict[str, Any], untouched: dict[str, Any]) -> dict[str, Any]:
        """What the pre_hook returned: unchanged values as objects, changed ones read like the model's."""
        fields = self.model.model_fields
        out: dict[str, Any] = {}
        for k, v in given.items():
            if k not in fields:
                out[k] = v
            elif k in untouched and _same(v, untouched[k]):
                out[k] = self.objects[k]
            else:
                read = self.first.model_copy()
                self.model.__pydantic_validator__.validate_assignment(read, k, v)
                new = getattr(read, k) if k not in read.__dict__ else read.__dict__[k]
                out[k] = v if _same(new, v) else new
        return {**self.defaults(set(given)), **out}

    def defaults(self, given: set[str]) -> dict[str, Any]:
        return {k: f.get_default(call_default_factory=True) for k, f in self.model.model_fields.items() if k not in given and not f.is_required()}

    def back(self, args: dict[str, Any], result: Any) -> Any:
        """A Tool that returns an object it received: hand it on as plain data, as in 0.7.3."""
        if not (hasattr(result, "model_dump") or dataclasses.is_dataclass(result) or isinstance(result, (list, tuple, set, frozenset, dict))):
            return result
        for k, v in args.items():
            if v is result and k in self.model.model_fields:
                return self.model.model_construct(**{k: v}).model_dump(include={k}, warnings=False)[k]
        return result


def _no_coroutine(value: Any, what: str) -> Any:
    if inspect.iscoroutine(value):
        value.close()
        raise TypeError(f"{what} returned a coroutine, which cantus does not run yet. Write it with \\"def\\".")
    return value


def _refuse_async(tool: Any) -> str | None:
    def is_async(f: Any) -> bool:
        f = getattr(f, "run", None) or f
        return inspect.iscoroutinefunction(f) or inspect.isasyncgenfunction(f)
    if is_async(getattr(type(tool), "_fn", None) or tool):
        return f"the Tool '{tool.name}' is \\"async def\\", which cantus does not run yet. Write it with \\"def\\"."
    for role in ("pre_hook", "post_hook"):
        hook = getattr(tool, "_" + role, None)
        fn = getattr(type(hook), "_fn", None) or hook
        if hook is not None and is_async(fn):
            return f"the {role} of '{tool.name}' is \\"async def\\", which cantus does not run yet. Write it with \\"def\\"."
    return None


_REMOVED = "cantus 0.8.0 no longer calls _build_prompt"


def _both_keywords_allowed('''),
('''    soul: "Soul | None" = field(default=None, kw_only=True)
''', '''    soul: "Soul | None" = field(default=None, kw_only=True)
    prompt_assembler: Any = field(default=_AssemblerField(), kw_only=True, compare=False, repr=False)  # type: ignore[assignment]
'''),
('''        super().__init_subclass__(**kwargs)
''', '''        super().__init_subclass__(**kwargs)
        if cls._build_prompt is not Agent._build_prompt:
            raise TypeError(f"{cls.__name__} defines _build_prompt, which cantus 0.8.0 no longer calls")
        for c in cls.__mro__[: cls.__mro__.index(Agent)]:
            if "prompt_assembler" in vars(c):
                raise TypeError(f"{c.__name__}.prompt_assembler: pass the assembler to the agent, prompt_assembler=...")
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
                setattr(c, "allow_tool", _checked(fn, c.__name__))
'''),
('''        soul: "Soul | None" = None,
        registry''', '''        soul: "Soul | None" = None,
        prompt_assembler: Any = None,
        registry'''),
("        self.soul = soul\n", "        self.soul = soul\n        self.prompt_assembler = prompt_assembler\n"),
('''        prompt = self._build_prompt(state)
        raw = self.model.generate(prompt)
        return self._parse_action(raw)
''', '''        if "_build_prompt" in self.__dict__ or type(self)._build_prompt is not _BUILD_PROMPT:
            raise TypeError(f"{type(self).__name__} replaces _build_prompt, which cantus 0.8.0 no longer calls")
        assembler = self.prompt_assembler
        messages = assembler.assemble(PromptContext(state, self.registry, self.soul))
        return self._parse_action(_ask(self.model, _checked_messages(assembler, messages)))

    def _build_prompt(self, state: AgentState) -> str:
        raise TypeError("cantus 0.8.0 has no _build_prompt; use agent.prompt_assembler.assemble(PromptContext(state, agent.registry, agent.soul))")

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
a = s.index("    def _build_prompt(self, state: AgentState) -> str:\n        # Minimal"); b = s.index("    def _parse_action(self"); s = s[:a] + s[b:]
s = s.replace('''            data = json.loads(raw)
        except json.JSONDecodeError as exc:''', '''            data = _read_reply(raw)
        except ValueError as exc:''').replace('detail=f"expected JSON object, got JSONDecodeError: {exc.msg}",', 'detail=str(exc),')
s = s.replace('preview.replace("\\n", "\\\\n")', "_one_line(preview)")
a = s.index("        try:\n            args = (\n                instance.validate_args"); b = s.index("        if isinstance(result, Result):")
s = s[:a] + '''        refused = _refuse_async(instance)
        if refused:
            return ToolErrorObservation(tool_name=action.tool_name, message=f"TypeError: {refused}")

        own = getattr(type(instance), "validate_args", None) is not _VALIDATE or "validate_args" in instance.__dict__
        try:
            if own:
                call = None
                args = instance.validate_args(action.args) if hasattr(instance, "validate_args") else action.args
            else:
                call = _Args(instance, action.args)
                args = call.objects
        except Exception as exc:
            return ToolArgumentsErrorObservation(tool_name=action.tool_name, message=f"args validation failed: {type(exc).__name__}: {exc}")

        single: tuple[Any, ...] = ()
        pre_hook = getattr(instance, "_pre_hook", None)
        if pre_hook is not None:
            if getattr(pre_hook, "_debug_enabled", False):
                _emit_hook_debug_label("pre_hook", pre_hook, action.tool_name)
            try:
                given = call.plain() if call else args
                untouched = call.plain() if call else {}
                out = _no_coroutine(pre_hook(**given) if isinstance(given, dict) else pre_hook(given), f"the pre_hook of '{action.tool_name}'")
            except Exception as exc:
                return ToolErrorObservation(tool_name=action.tool_name, message=f"pre_hook {type(exc).__name__}: {exc}")
            if isinstance(out, dict):
                try:
                    args = call.after(out, untouched) if call else out
                except Exception as exc:
                    return ToolArgumentsErrorObservation(tool_name=action.tool_name, message=f"args validation failed after pre_hook: {type(exc).__name__}: {exc}")
            else:
                single = (out,)
                name = next(iter(call.model.model_fields), "_pre_hook_value") if call else "_pre_hook_value"
                args = {name: out, **(call.defaults({name}) if call else {})}
        if not isinstance(args, dict):
            return ToolArgumentsErrorObservation(tool_name=action.tool_name, message=f"args validation failed: TypeError: validate_args() must return a dict, got {type(args).__name__}")

        shown = dict(args)
        allowed = self.allow_tool(action.tool_name, shown)
        if allowed is not True and allowed is not False:
            if inspect.iscoroutine(allowed):
                allowed.close()
            raise TypeError(f"{type(self).__name__}.allow_tool() must return True or False, got {type(allowed).__name__}. Did you forget \\"return\\"?")
        if shown.keys() != args.keys() or any(shown[k] is not args[k] for k in args):
            raise TypeError(f"{type(self).__name__}.allow_tool() must not change args; use a pre_hook for that")
        if allowed is False:
            return ToolErrorObservation(tool_name=action.tool_name, message="not allowed")

        try:
            rest = dict(args)
            if single:
                rest.pop(next(iter(rest)))
            result = _no_coroutine(instance(*single, **rest), f"the Tool '{action.tool_name}'")
        except Exception as exc:
            return ToolErrorObservation(tool_name=action.tool_name, message=f"{type(exc).__name__}: {exc}")
        if call:
            result = call.back(args, result)

        post_hook = getattr(instance, "_post_hook", None)
        if post_hook is not None:
            if getattr(post_hook, "_debug_enabled", False):
                _emit_hook_debug_label("post_hook", post_hook, action.tool_name)
            try:
                result = _no_coroutine(post_hook(result), f"the post_hook of '{action.tool_name}'")
            except Exception as exc:
                return ToolErrorObservation(tool_name=action.tool_name, message=f"post_hook {type(exc).__name__}: {exc}")

''' + s[b:]
s += "\n\n_BUILD_PROMPT = Agent._build_prompt\nfrom cantus.protocols.tool import Tool as _Tool  # noqa\n_VALIDATE = _Tool.validate_args\n"
p.write_text(s)
s = (R/"cantus/__init__.py").read_text()
s = s.replace("from cantus.core.registry import Registry, get", "from cantus.core.observation import MaxRetriesObservation, ToolArgumentsErrorObservation  # noqa\nfrom cantus.core.prompt import DefaultPromptAssembler, PromptAssembler, PromptContext  # noqa\nfrom cantus.core.registry import Registry, get", 1)
(R/"cantus/__init__.py").write_text(s)
