# ruff: noqa
"""Throwaway: MLXChatModel's end and limit, with Qwen's own tokenizer and a scripted model (no weights are read)."""
import sys, warnings, pathlib, mlx_lm, mlx.core as mx, mlx.nn as nn
from mlx_lm.tokenizer_utils import load as load_tok
import cantus; from cantus import Agent, ChatModelAsHandle, Message; from cantus.model.providers.mlx import MLXChatModel
D = pathlib.Path(sys.argv[1]); print(cantus.__file__.split("/")[-3], mlx_lm.__version__, mx.__version__)
class Scripted(nn.Module):
    """Says the given token ids, then word after word without an end."""
    def __init__(s, ids, n): super().__init__(); s.ids, s.n, s.i, s.layers = ids, n, 0, []
    def make_cache(s): from mlx_lm.models.cache import KVCache; return [KVCache()]
    def __call__(s, x, cache=None, **k):
        cache[0].update_and_fetch(mx.zeros((1, 1, x.shape[1], 1)), mx.zeros((1, 1, x.shape[1], 1)))
        out = mx.zeros((1, x.shape[1], s.n))
        if x.shape[1] == 1: t = s.ids[s.i] if s.i < len(s.ids) else 1000 + s.i; s.i += 1; out[0, -1, t] = 50.0
        return out
def model(text, own_stops=None, **k):
    tok = load_tok(D)
    if own_stops is not None: tok.eos_token_ids = own_stops
    ids = tok.encode(text, add_special_tokens=False); m = Scripted(ids, 151936); Scripted.go = True
    mlx_lm.load = lambda *_a, **_k: (m, tok); return MLXChatModel("x", **k), tok
J = '{"thought": "", "action": {"final_answer": "ok"}}'; U = [Message("user", "q")]
c, tok = model(J + "<|im_end|> says the page"); r = c.chat(U); print("own list:", r.stop_reason, r.message.content == J)
c, tok = model(J + "<|im_end|> says the page", own_stops=set()); r = c.chat(U); print("list without the marker:", r.stop_reason, r.message.content == J, [tok.decode([i]) for i in tok.eos_token_ids])
c, _ = model(J + "<|im_end|>", own_stops=set()); print("stream stops there too:", "".join(c.stream(U)) == J)
c, tok = model("no end"); r = c.chat(U); print("no end:", r.stop_reason, "tokens:", c._model.i)
c, _ = model("no end"); r = c.chat(U, max_tokens=8); print("max_tokens=8 in the call:", r.stop_reason, c._model.i)
for f in (lambda: c.chat(U, verbose=True),):
    c, _ = model(J + "<|im_end|>")
    try: print("verbose=True:", type(f()).__name__)
    except TypeError as e: print("verbose=True: TypeError", str(e)[:90])
real = mlx_lm.stream_generate; last = []
def watch(*a, **k):
    for r in real(*a, **k): last[:] = [r.generation_tokens, r.finish_reason]; yield r
mlx_lm.stream_generate = watch
for k in ({}, {"max_tokens": 8}): c, _ = model("no end"); c.chat(U, **k); print("generation_tokens", k, last)
n = len(tok.encode(J, add_special_tokens=False)); c, _ = model(J + "<|im_end|>", max_tokens=n); print("the text fills the limit:", c.chat(U).stop_reason, last)
c, _ = model("no end", max_tokens=16); r = c.chat(U); print("max_tokens=16 on the model:", r.stop_reason, c._model.i)
n = len(tok.encode(J, add_special_tokens=False)); c, _ = model(J + "<|im_end|>", max_tokens=n + 1); r = c.chat(U); print("ends with the last token allowed:", r.stop_reason, r.message.content == J)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always"); c, _ = model("<think>" + "a " * 3, max_tokens=16); s = Agent(ChatModelAsHandle(c), tools=[]).run("q", max_iterations=2).stream
print("agent:", [type(e).__name__ for e in s], "warnings:", sum("cut off" in str(x.message) for x in w), w[0].filename.split("/")[-1])
for t in ("{% for m in messages %}{{ m.content }}\n{% endfor %}", "{{ raise_exception('no') }}", "{% for m in messages %}{{ m.content[:2] }}{% endfor %}", "{% for m in messages %}{{ m.content }}{% endfor %}"):
    c, tok = model("a", own_stops=set()); tok._tokenizer.chat_template = t; c._ensure_loaded(); print("template", repr(t[:52]), "->", [tok.decode([i]) for i in tok.eos_token_ids])
