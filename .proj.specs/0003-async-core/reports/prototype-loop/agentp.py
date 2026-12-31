# ruff: noqa
"""ProtoAgent: today's cantus loop, with arun() on the prototype runner."""
import asyncio, inspect
from cantus.core.agent import Agent, AgentState
from cantus.core.action import CallToolAction, FinalAnswerAction
from cantus.core.observation import Observation
import runner

class ProtoAgent(Agent):
    async def arun(self, query, max_iterations=8):
        st = AgentState(query=query)
        for _ in range(max_iterations):
            out = await runner.blocking(self.step, st)
            st.stream.append(out)
            if isinstance(out, FinalAnswerAction): return st
            if isinstance(out, CallToolAction):
                st.stream.append(await runner.blocking(self._dispatch_tool, out))
        return st
    def run(self, query, **k):
        return runner.run_sync(lambda: self.arun(query, **k))

class Script:
    def __init__(self, *replies): self.r = list(replies); self.prompts=[]
    def generate(self, prompt, **k):
        self.prompts.append(prompt); return self.r.pop(0)
import json
def call(n, **a): return json.dumps({"thought":"","action":{"tool_name":n,"args":a}})
def final(t): return json.dumps({"thought":"","action":{"final_answer":t}})
