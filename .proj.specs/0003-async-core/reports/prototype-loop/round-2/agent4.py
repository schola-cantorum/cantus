# ruff: noqa
"""Throwaway: today's cantus loop on runner3, with an async _dispatch_tool and allow_tool (ticket-rules, rule 8)."""
import copy, inspect, json
from cantus.core.agent import Agent, AgentState
from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import Observation, ToolErrorObservation, ToolObservation
import runner3 as R


def _same(v):
    try: return copy.deepcopy(v)
    except Exception: return v          # what cannot be copied is handed over as it is


class ProtoAgent(Agent):
    def __init_subclass__(cls, **k):
        super().__init_subclass__(**k)
        own = [c.__dict__["allow_tool"] for c in cls.__mro__ if c is not ProtoAgent and "allow_tool" in c.__dict__]
        if not own: return
        if not all(inspect.isfunction(f) for f in own):
            raise TypeError(f"{cls.__name__}.allow_tool has to be a method: def allow_tool(self, tool_name, args)")
        try: inspect.signature(own[0]).bind(None, "tool", {})
        except TypeError: raise TypeError(f"{cls.__name__}.allow_tool has to take (self, tool_name, args)") from None
        if len(own) > 1 and any(inspect.iscoroutinefunction(f) for f in own):
            raise TypeError(f"{cls.__name__}: when several classes define allow_tool, each has to be a \"def\"; a forgotten await would count as yes")

    def allow_tool(self, tool_name, args):
        return True

    async def _dispatch_tool(self, action):
        n = action.tool_name; t = self.registry.lookup("tool", n)
        if t is None: return ToolErrorObservation(tool_name=n, message=f"tool '{n}' not registered")
        ok, args = await R.outcome(t.validate_args, copy.deepcopy(action.args))
        if not ok: return ToolErrorObservation(tool_name=n, message=f"args validation failed: {type(args).__name__}: {args}")
        ok, yes = await R.outcome(self.allow_tool, n, {k: _same(v) for k, v in args.items()})
        if not ok: return ToolErrorObservation(tool_name=n, message=f"allow_tool {type(yes).__name__}: {yes}")
        if yes is False: return ToolErrorObservation(tool_name=n, message="not allowed")
        if yes is not True:
            if inspect.iscoroutine(yes): yes.close()
            raise TypeError(f"{type(self).__name__}.allow_tool() must return True or False, got {type(yes).__name__}. Did you forget \"return\" or \"await\"?")
        ok, v = await R.outcome(t, **args)
        return ToolObservation(tool_name=n, result=v) if ok else ToolErrorObservation(tool_name=n, message=f"{type(v).__name__}: {v}")

    async def _loop(self, query, max_iterations=8):
        st = AgentState(query=query)
        for _ in range(max_iterations):
            out = self._parse_action(await R.blocking(self.model.generate, self._build_prompt(st))); st.stream.append(out)
            if isinstance(out, FinalAnswerAction): break
            if isinstance(out, CallToolAction): st.stream.append(await self._dispatch_tool(out))
        return st
    async def arun(self, query, **k): return await R.arun(lambda: self._loop(query, **k))
    def run(self, query, **k): return R.run_sync(lambda: self._loop(query, **k))


class Script:
    """Says the replies again for every run."""
    def __init__(self, *r): self.r = r
    def generate(self, prompt, **k): return self.r[min(prompt.count("ToolObservation(") + prompt.count("ToolErrorObservation("), len(self.r) - 1)]
call = lambda n, **a: json.dumps({"thought": "", "action": {"tool_name": n, "args": a}})
final = lambda t: json.dumps({"thought": "", "action": {"final_answer": t}})
