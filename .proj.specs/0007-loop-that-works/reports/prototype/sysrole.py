# ruff: noqa
"""A chat template that refuses the role system, as several published models have: what does an agent do? sysrole.py <folder with a tokenizer>"""
import sys, pathlib, json, mlx_lm
from mlx_lm.tokenizer_utils import load as load_tok
from cantus import Agent, ChatModelAsHandle, tool; from cantus.model.providers.mlx import MLXChatModel
STRICT = "{% for m in messages %}{% if (m['role'] == 'user') != (loop.index0 % 2 == 0) %}{{ raise_exception('Conversation roles must alternate user/assistant/user/assistant/...') }}{% endif %}[{{ m['role'] }}]{{ m['content'] }}{% endfor %}"
class R:
    def __init__(s, t): s.text, s.finish_reason, s.generation_tokens = t, "stop", 1
seen = []; replies = ['{"thought":"","action":{"tool_name":"add","args":{"a":1,"b":2}}}', "not json", '{"thought":"","action":{"final_answer":"3"}}']
tok = load_tok(pathlib.Path(sys.argv[1])); tok._tokenizer.chat_template = STRICT
def gen(m, t, p, **k): seen.append(t.decode(p)); r = replies[min(len(seen) - 1, 2)]; return r
def sgen(m, t, p, **k): yield R(gen(m, t, p))
mlx_lm.load = lambda *a, **k: (object(), tok); mlx_lm.generate = gen; mlx_lm.stream_generate = sgen
@tool
def add(a: int, b: int) -> int: return a + b
for name, k in (("no system=", {}), ("system='Be brief.'", dict(system="Be brief."))):
    seen.clear()
    try: s = Agent(ChatModelAsHandle(MLXChatModel("x"), **k), tools=[add]).run("1+2?").stream; print(name, "|", [type(e).__name__ for e in s][-1], "| roles in the last prompt:", [x for x in ("system", "user", "assistant") if f"[{x}]" in seen[-1]], "| begins:", repr(seen[-1][:50]))
    except Exception as e: print(name, "| RAISED out of run():", type(e).__name__, str(e)[:70])
