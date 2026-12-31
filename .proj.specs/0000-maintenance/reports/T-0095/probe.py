"""Real SDKs against a loopback server; placeholder key, nothing leaves the computer. Usage: probe.py anthropic|google"""
# ruff: noqa: E402, E731

import json
import sys
import threading
import warnings
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

warnings.simplefilter("ignore")
for k in list(os.environ):
    if "PROXY" in k.upper() or k.startswith(("ANTHROPIC", "GOOGLE", "GEMINI")):
        del os.environ[k]
seen = []
reply = {"body": None, "sse": None}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("content-length", 0))
        seen.append((self.path.split("?")[0], json.loads(self.rfile.read(n) or b"{}")))
        out = (
            reply["sse"]
            if ("stream" in self.path or seen[-1][1].get("stream"))
            else json.dumps(reply["body"])
        )
        out = out.encode()
        self.send_response(200)
        self.send_header(
            "content-type",
            "text/event-stream" if out[:1] in b"ed" else "application/json",
        )
        self.send_header("content-length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}"
from cantus import Agent, ChatModelAsHandle, load_chat_model
from cantus.model.chat import Message, ToolCall


def show(name, f):
    seen.clear()
    try:
        r = f()
        r = repr(r)[:330]
    except BaseException as e:
        r = f"RAISES {type(e).__name__}: {str(e)[:210]!r}"
    print(f"- {name}\n    -> {r}")
    for p, b in seen:
        print("    sent", p, json.dumps(b, ensure_ascii=False)[:420])


u = [Message(role="user", content="hi")]
su = [Message(role="system", content="be brief")] + u
final = '{"final_answer": "ok"}'
if sys.argv[1] == "anthropic":
    import anthropic

    print("anthropic", anthropic.__version__, "python", sys.version.split()[0])

    def msg(content, stop="end_turn"):
        return {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "m",
            "content": content,
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {
                "input_tokens": 3,
                "output_tokens": 2,
                "output_tokens_details": {"thinking_tokens": 1},
            },
        }

    ev = [
        ("message_start", {"type": "message_start", "message": msg([], None)}),
        (
            "content_block_start",
            {
                "type": "content_block_start",
                "index": 0,
                "content_block": {"type": "text", "text": ""},
            },
        ),
        (
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "text_delta", "text": "Hel"},
            },
        ),
        (
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "text_delta", "text": "lo"},
            },
        ),
        ("content_block_stop", {"type": "content_block_stop", "index": 0}),
        (
            "message_delta",
            {
                "type": "message_delta",
                "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                "usage": {"output_tokens": 2},
            },
        ),
        ("message_stop", {"type": "message_stop"}),
    ]
    reply["sse"] = "".join(f"event: {n}\ndata: {json.dumps(d)}\n\n" for n, d in ev)
    m = load_chat_model(
        "anthropic/claude-sonnet-5-5",
        api_key="placeholder",
        base_url=url,
        max_retries=0,
    )
    reply["body"] = msg(
        [
            {"type": "thinking", "thinking": "", "signature": "x"},
            {"type": "text", "text": final},
        ]
    )
    show(
        "README: Agent.run, no max_tokens",
        lambda: Agent(model=ChatModelAsHandle(m)).run("hi"),
    )
    show("chat(), no max_tokens", lambda: m.chat(su))
    show("stream(), no max_tokens", lambda: list(m.stream(su)))
    show(
        "chat(max_tokens=64, system), today's reply with a thinking block",
        lambda: m.chat(su, max_tokens=64),
    )
    show("stream(max_tokens=64)", lambda: list(m.stream(su, max_tokens=64)))
    show("chat(max_tokens=21334)", lambda: m.chat(u, max_tokens=21334))
    show("chat(max_tokens=16000)", lambda: m.chat(u, max_tokens=16000))
    reply["body"] = msg(
        [{"type": "thinking", "thinking": "", "signature": "x"}], "max_tokens"
    )
    show("cut off while thinking: chat", lambda: m.chat(u, max_tokens=64))
    reply["body"] = msg([], "refusal")
    show("refusal", lambda: m.chat(u, max_tokens=64).stop_reason)
    reply["body"] = msg(
        [{"type": "tool_use", "id": "toolu_1", "name": "add", "input": {"a": 1}}],
        "tool_use",
    )
    t = [
        {
            "name": "add",
            "description": "d",
            "input_schema": {
                "type": "object",
                "properties": {"a": {"type": "integer"}},
            },
        }
    ]
    show("tools", lambda: m.chat(u, tools=t, max_tokens=64))
    show(
        "tool result",
        lambda: (
            m.chat(
                u
                + [
                    Message(
                        role="assistant",
                        tool_calls=[ToolCall("toolu_1", "add", {"a": 1})],
                    ),
                    Message(
                        role="tool", content="2", tool_call_id="toolu_1", name="add"
                    ),
                ],
                max_tokens=64,
            ).stop_reason
        ),
    )
else:
    import google.genai as g

    print(
        "google-genai",
        g.version.__version__ if hasattr(g, "version") else "?",
        "python",
        sys.version.split()[0],
    )

    def rsp(parts, fin="STOP", usage=None, **c):
        d = {
            "candidates": [
                {
                    "content": {"role": "model", "parts": parts},
                    "finishReason": fin,
                    "index": 0,
                    **c,
                }
            ],
            "usageMetadata": usage
            or {
                "promptTokenCount": 3,
                "candidatesTokenCount": 2,
                "totalTokenCount": 5,
                "thoughtsTokenCount": 7,
            },
            "modelVersion": "x",
            "responseId": "r",
        }
        return d

    reply["sse"] = "".join(
        f"data: {json.dumps(rsp([{'text': x}]))}\r\n\r\n" for x in ("Hel", "lo")
    )
    m = load_chat_model(
        "google/gemini-2.5-flash", api_key="placeholder", http_options={"base_url": url}
    )
    reply["body"] = rsp([{"text": final}])
    sys_ = lambda s: Agent(model=ChatModelAsHandle(m, system=s)).run("hi")
    show("README: Agent.run with system", lambda: sys_("be brief"))
    show("Agent.run, no system", lambda: sys_(None))
    show("chat(system)", lambda: m.chat(su))
    show("stream(system)", lambda: list(m.stream(su)))
    show("chat()", lambda: m.chat(u))
    show("stream()", lambda: list(m.stream(u)))
    t = [
        {
            "function_declarations": [
                {
                    "name": "add",
                    "description": "d",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {"a": {"type": "INTEGER"}},
                    },
                }
            ]
        }
    ]
    show("chat(tools)", lambda: m.chat(u, tools=t))
    show("stream(tools)", lambda: list(m.stream(u, tools=t)))
    show("chat(temperature=0.1)", lambda: m.chat(u, temperature=0.1))
    show(
        "chat(config={temperature})",
        lambda: m.chat(u, config={"temperature": 0.1}).stop_reason,
    )
    show(
        "chat(config={systemInstruction})",
        lambda: m.chat(u, config={"systemInstruction": "x"}).stop_reason,
    )
    from google.genai import types

    show(
        "chat(config=GenerateContentConfig)",
        lambda: (
            m.chat(u, config=types.GenerateContentConfig(temperature=0.1)).stop_reason
        ),
    )
    show(
        "config with system and tools (what the fix would send)",
        lambda: m.chat(u, config={"system_instruction": "be brief", "tools": t}),
    )
    reply["body"] = rsp(
        [
            {
                "functionCall": {"name": "add", "args": {"a": 1}, "id": "c1"},
                "thoughtSignature": "eA==",
            }
        ]
    )
    show("function call, finishReason STOP", lambda: m.chat(u))
    show(
        "tool result, role function",
        lambda: (
            m.chat(
                u
                + [
                    Message(
                        role="assistant", tool_calls=[ToolCall("add", "add", {"a": 1})]
                    ),
                    Message(role="tool", content="2", tool_call_id="add", name="add"),
                ]
            ).stop_reason
        ),
    )
    reply["body"] = rsp([{"text": "plan", "thought": True}, {"text": final}])
    show("thought part before the answer", lambda: m.chat(u).message.content)
    reply["body"] = rsp([{"text": final}], "MAX_TOKENS")
    show("MAX_TOKENS", lambda: m.chat(u).stop_reason)
    reply["body"] = rsp(
        [],
        "MAX_TOKENS",
        {"promptTokenCount": 3, "totalTokenCount": 10, "thoughtsTokenCount": 7},
    )
    show("cut off while thinking: no parts, no candidatesTokenCount", lambda: m.chat(u))
    reply["body"] = {
        "promptFeedback": {"blockReason": "SAFETY"},
        "usageMetadata": {"promptTokenCount": 3},
    }
    show("blocked prompt, no candidates", lambda: m.chat(u))
    reply["body"] = rsp(
        [{"executableCode": {"language": "PYTHON", "code": "1"}}, {"text": "x"}]
    )
    show("a part that is neither text nor call", lambda: m.chat(u))
    reply["body"] = rsp([{"text": final}], "UNEXPECTED_TOOL_CALL")
    show("a finishReason the SDK does not know", lambda: m.chat(u).stop_reason)
