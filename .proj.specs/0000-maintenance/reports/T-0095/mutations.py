"""Mutations of T-0095. Run in a clone of its own, from its root, with the project's Python; every file is put back.

Each must fail a test whose name contains the text given, and the control must pass.
"""

import os
import platform
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

CLAUDE, GEMINI, READER, BRIDGE = (Path("cantus/model", f) for f in ("providers/anthropic.py", "providers/google.py", "providers/_translate.py", "bridge.py"))
MERGE = "(config.model_validate(own or {}), config.model_validate(named))"
CASES: dict[str, tuple[Path, str, str, str]] = {
    "control": (CLAUDE, "16_000", "16_000", ""),
    "Claude: no default": (CLAUDE, '            "max_tokens": _DEFAULT_MAX_TOKENS,\n', "", "claude_streams_without_max_tokens"),
    "Claude: no default in stream() only": (CLAUDE, "messages.stream(**self._request(messages, tools, kwargs))", "messages.stream(**{k: v for k, v in self._request(messages, tools, kwargs).items() if k != 'max_tokens' or k in kwargs})", "claude_streams_without_max_tokens"),
    "Claude: the default over the caller's": (CLAUDE, "        return request\n", '        request["max_tokens"] = _DEFAULT_MAX_TOKENS\n        return request\n', "callers_max_tokens"),
    "Claude: more than the SDK takes without streaming": (CLAUDE, "16_000", "21_334", "readme_way_works_with_claude"),
    "Claude: no tools": (CLAUDE, "        if tools:\n", "        if False:\n", "claude_gets_tools"),
    "Gemini: the caller's config is dropped": (GEMINI, MERGE, "(config.model_validate(named),)", "config_for_gemini_is_merged"),
    "Gemini: the caller's config wins": (GEMINI, MERGE, "(config.model_validate(named), config.model_validate(own or {}))", "config_for_gemini_is_merged"),
    "Gemini: the caller's object is changed": (GEMINI, "    fields: dict[str, Any] = {}\n", "    fields: dict[str, Any] = {}\n    if isinstance(own, config):\n        own.temperature = 1.0\n", "config_for_gemini_is_merged[object"),
    "Gemini: the caller's dict is changed": (GEMINI, "    fields: dict[str, Any] = {}\n", "    fields: dict[str, Any] = {}\n    if isinstance(own, dict):\n        own.clear()\n", "config_for_gemini_is_merged[dict"),
    "Gemini: system text beside config": (GEMINI, 'named["system_instruction"] = system', 'request["system_instruction"] = system', "readme_way_works_with_gemini"),
    "Gemini: tools left out": (GEMINI, "        if tools:\n", "        if False:\n", "gemini_gets_each_of_them_alone[tools"),
    "Gemini: wrong model": (GEMINI, '{"model": self.model_id, "contents"', '{"model": "gemini-x", "contents"', "readme_way_works_with_gemini"),
    "Gemini: model= in the call is ignored": (GEMINI, "        request.update({k: named.pop(k) for k in", "        _ = ({k: named.pop(k) for k in", "model_and_contents"),
    "Gemini: an unknown name goes to pydantic": (GEMINI, "    if unknown := sorted(named.keys() - known):", "    if unknown := []:", "refused_without_its_value"),
    "Gemini: aliases are unknown": (GEMINI, "for name in (field, info.alias)}", "for name in (field,)}", "refused_without_its_value"),
    "Gemini: the SDK runs functions": (GEMINI, '    if "tools" in named:\n', "    if False:\n", "offered_and_not_run"),
    "Gemini: never, whatever config says": (GEMINI, 'fields.setdefault("automatic_function_calling", {"disable": True, "maximum_remote_calls": None})', 'fields["automatic_function_calling"] = {"disable": True, "maximum_remote_calls": None}', "when_the_callers_config_asks"),
    "Gemini: disable alone": (GEMINI, '"disable": True, "maximum_remote_calls": None', '"disable": True', "log_no_warning"),
    "reader: no finish reason": (READER, "    if finish_raw is None:", "    if False:", "answers_of_gemini_are_read[no reason"),
    "reader: an unknown reason is a normal end": (READER, "    if finish_raw is None:", "    if not finish_raw:", "does_not_know_is_an_error"),
    "Claude: other arguments left out": (CLAUDE, "            **kwargs,\n", '            **{k: v for k, v in kwargs.items() if k == "max_tokens"},\n', "other_arguments_go_to_claude"),
    "Gemini: functions in config are not run either": (GEMINI, '    if "tools" in named:\n', "    if True:\n", "only_in_the_callers_config"),
    "reader: input count None": (READER, '"prompt_token_count") or 0', '"prompt_token_count")', "answers_of_gemini_are_read[no counts"),
    "reader: output count None": (READER, '"candidates_token_count") or 0', '"candidates_token_count")', "answers_of_gemini_are_read[cut off while thinking"),
    "reader: another part": (READER, "        elif fc is not None:\n", "        else:\n", "answers_of_gemini_are_read[neither text nor call"),
    "reader: thoughts in the text": (READER, 'if not part.get("thought"):', "if True:", "gemini_streams_the_answer_only"),
    "reader: a call is end_turn": (READER, 'stop_reason == "end_turn":', "False:", "answers_of_gemini_are_read[a call"),
    "reader: every call is tool_use": (READER, 'if tool_calls and stop_reason == "end_turn":', "if tool_calls:", "answers_of_gemini_are_read[cut off at a call"),
    "stream: chunk.text": (GEMINI, "from_google_response(chunk).message.content", "chunk.text", "gemini_streams_the_answer_only"),
    "result of a tool as function": (READER, '"role": "user",  # the API', '"role": "function",  # the API', "result_of_a_tool"),
    "bridge: no warning": (BRIDGE, 'response.stop_reason == "max_tokens"', "False", "cut_off"),
    "bridge: a warning at every reason": (BRIDGE, 'if response.stop_reason == "max_tokens":', "if True:", "another_reason"),
}
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
print(f"commit {commit}, {platform.platform()}, Python {platform.python_version()}, anthropic {version('anthropic')}, google-genai {version('google-genai')}", flush=True)
wrong = 0
for name, (file, old, new, expected) in CASES.items():
    before = file.read_text()
    assert before.count(old) == 1, (name, before.count(old))
    try:
        file.write_text(before.replace(old, new))
        run = [sys.executable, "-m", "pytest", "-q", "--no-cov", "-W", "ignore", "-p", "no:cacheprovider", "tests/providers/test_real_sdks.py"]
        out = subprocess.run(run, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": os.getcwd()}).stdout.splitlines()
    finally:
        file.write_text(before)
    failed = [x.split("::", 1)[1].split(" - ")[0] for x in out if x.startswith("FAILED")]
    hit = [f for f in failed if expected and expected in f]
    ok = bool(hit) if expected else not failed and " passed" in out[-1]
    wrong += not ok
    print(f"{'as expected' if ok else 'WRONG      '} | {name} | {hit[0] if hit else 'none' if not failed else 'other: ' + failed[0]} | {out[-1].strip('= ')}", flush=True)
sys.exit(bool(wrong))
