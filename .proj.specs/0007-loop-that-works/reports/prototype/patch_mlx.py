# ruff: noqa
import pathlib, sys
p = pathlib.Path(sys.argv[1])/"cantus/model/providers/mlx.py"; s = p.read_text()
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r("def __init__(self, model_id: str, **kwargs: Any) -> None:\n", "def __init__(self, model_id: str, *, max_tokens: int = 1024, **kwargs: Any) -> None:\n        self._max_tokens = max_tokens\n")
r("            self._model, self._tokenizer = loaded[0], loaded[1]\n", '''            self._model, self._tokenizer = loaded[0], loaded[1]
            self._stop_at_end_of_turn()

    def _stop_at_end_of_turn(self) -> None:
        """Stop at the marker that the chat template puts behind an assistant's text."""
        tok, mark = self._tokenizer, "XYZZY"
        try:
            text = tok.apply_chat_template([{"role": "user", "content": "q"}, {"role": "assistant", "content": mark}], tokenize=False)
            ids = tok.encode(text[text.rindex(mark) + len(mark):], add_special_tokens=False)
        except Exception:
            return
        if ids and ids[0] in set(tok.get_added_vocab().values()):
            tok.eos_token_ids = {*tok.eos_token_ids, ids[0]}
''')
r('''        text = mlx_lm.generate(self._model, self._tokenizer, prompt, **kwargs)
        return ChatResponse(
            message=Message(role="assistant", content=str(text)),
            stop_reason="end_turn",
        )''', '''        kwargs.setdefault("max_tokens", self._max_tokens)
        parts, reason = [], None
        for chunk in mlx_lm.stream_generate(self._model, self._tokenizer, prompt, **kwargs):
            parts.append(chunk.text)
            reason = chunk.finish_reason
        return ChatResponse(
            message=Message(role="assistant", content="".join(parts)),
            stop_reason="max_tokens" if reason == "length" else "end_turn",
        )''')
r('''        return self._tokenizer.apply_chat_template(
            conversation, add_generation_prompt=True
        )''', '''        try:
            return self._tokenizer.apply_chat_template(conversation, add_generation_prompt=True)
        except Exception:
            # Some templates refuse the role `system`: its text goes in front of the first question.
            if [m["role"] for m in conversation[:2]] != ["system", "user"]:
                raise
            first = {"role": "user", "content": conversation[0]["content"] + "\\n\\n" + conversation[1]["content"]}
            return self._tokenizer.apply_chat_template([first, *conversation[2:]], add_generation_prompt=True)''')
r("    def _stream_impl(self, prompt: Any, **kwargs: Any) -> Iterator[str]:\n", "    def _stream_impl(self, prompt: Any, **kwargs: Any) -> Iterator[str]:\n        kwargs.setdefault(\"max_tokens\", self._max_tokens)\n")
p.write_text(s)
