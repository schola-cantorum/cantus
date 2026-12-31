# ruff: noqa
"""Can MLXChatModel stop at the token that ends a turn? Which one: the token that the chat template puts behind an assistant's text."""
import sys, mlx_lm
for path in sys.argv[1:]:
    m,t=mlx_lm.load(path); a=t.apply_chat_template([{"role":"user","content":"q"},{"role":"assistant","content":"XYZZY"}],tokenize=False); tail=a[a.rindex("XYZZY")+5:]
    ids=t.encode(tail,add_special_tokens=False); end=ids[0]; print(path.split("/")[-1],"| behind the text:",repr(tail),"| first token:",end,repr(t.decode([end])),"| one of mlx-lm's stops:",end in t.eos_token_ids)
    p=t.apply_chat_template([{"role":"user","content":"Say hi."}],add_generation_prompt=True); kept=set(t.eos_token_ids)
    for name,stops in (("no stop",set()),("only that token",{end})):
        t._eos_token_ids=stops; r=mlx_lm.generate(m,t,p,max_tokens=200); print(f"   {name:16s} {len(t.encode(r)):4d} tokens, ends {r[-60:]!r}")
    t._eos_token_ids=kept
