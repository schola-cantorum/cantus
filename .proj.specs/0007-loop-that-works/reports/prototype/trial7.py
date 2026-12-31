# ruff: noqa
"""AC-13: whole runs through Agent.run as shipped. trial7.py <trial.py of 2026-12-31> <model folder | scripted> <first> <last> <out>
Replies are kept at ChatModel.chat, so nothing between agent and model is overridden (an overridden generate would lose the roles, row D3).
Void when the first message that the model gets is not a `system` message on 0.8.0. Judged by the test of trial.py. Mark: 9 of 1 to 12."""
import inspect, json, re, sys
src, model, a, b, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
code = re.sub(r"^from cantus.model.providers.mlx.*$", "", open(src).read(), flags=re.M); ns = {}; exec(code[:code.index("RULE=")], ns)
import cantus; from cantus import Agent, ChatModelAsHandle, ChatResponse, FinalAnswerAction, Message, ToolObservation
NEW = hasattr(Agent, "allow_tool"); tools = [ns["get_weather"], ns["add"], ns["find_book"]]
if model == "scripted":
    class Chat:
        model_id = "scripted"; supports_tool_use = False
        def chat(self, ms, tools=None, **k):
            t = ms[-1].content; n = {"thought": "", "action": {"final_answer": "27"} if "Result of" in t or "ToolObservation" in t else {"tool_name": "get_weather", "args": {"city": "Kaohsiung"}}}
            return ChatResponse(Message("assistant", "<think>x</think>" + json.dumps(n)), "end_turn")
    chat = Chat()
else: chat = cantus.load_chat_model("mlx/" + model)
class Kept:
    """Around the chat model, not around the handle."""
    model_id = "kept"; supports_tool_use = False
    def __init__(self): self.replies = []; self.roles = None
    def chat(self, ms, tools=None, **k):
        self.roles = self.roles or [m.role for m in ms]; r = chat.chat(ms, **k); self.replies.append((r.message.content, r.stop_reason)); return r
res = []
for i, (q, need, facts) in enumerate(ns["Q"][a - 1:b], a):
    k = Kept(); s = Agent(ChatModelAsHandle(k), tools).run(q).stream; last = s[-1]; used = [e.tool_name for e in s if isinstance(e, ToolObservation)]
    ok = isinstance(last, FinalAnswerAction) and all(used.count(t) >= n for t, n in need.items()) and all(f.lower() in last.answer.lower() for f in facts)
    res.append(dict(n=i, question=q, as_wanted=ok, tools=used, ends=type(last).__name__, first_roles=k.roles, replies=k.replies)); json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(i, "ok " if ok else "NO ", "calls", len(k.replies), used, type(last).__name__, flush=True)
print(cantus.__version__, f"{a}-{b}:", sum(r["as_wanted"] for r in res), "of", len(res), "| cut off:", sum(x[1] == "max_tokens" for r in res for x in r["replies"]), "| void:", (not NEW and sum(r["as_wanted"] for r in res) > 2) or NEW and any(r["first_roles"][0] != "system" for r in res))
