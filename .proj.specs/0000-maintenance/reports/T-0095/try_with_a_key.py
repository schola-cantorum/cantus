"""The README's example with a real key of your own (T-0095). It asks for the key without showing it, and never prints it.

From the repository folder:
    uv run --no-project --python 3.13 --with ".[anthropic]" python .proj.specs/0000-maintenance/reports/T-0095/try_with_a_key.py anthropic
    uv run --no-project --python 3.13 --with ".[google]" python .proj.specs/0000-maintenance/reports/T-0095/try_with_a_key.py google

At most three requests, billed to your account.
"""

import getpass
import os
import sys

from cantus import Agent, ChatModelAsHandle, load_chat_model

VARIABLE, MODEL = {
    "anthropic": ("ANTHROPIC_API_KEY", "anthropic/claude-sonnet-4-6"),
    "google": ("GOOGLE_API_KEY", "google/gemini-3.6-flash"),
}[sys.argv[1]]
key = os.environ.get(VARIABLE) or getpass.getpass(f"{VARIABLE} (not shown): ")


class Shown(ChatModelAsHandle):
    def generate(self, prompt: str, **kwargs: object) -> str:
        said = super().generate(prompt, **kwargs)
        print("the model said:", repr(said).replace(key, "<key>"))
        return said


try:
    agent = Agent(model=Shown(load_chat_model(MODEL, api_key=key), system="You are terse."))
    final = agent.run("What is 17 plus 25?", max_iterations=3).stream[-1]
    print("RESULT:", repr(getattr(final, "answer", type(final).__name__)).replace(key, "<key>"))
except Exception as error:  # noqa: BLE001 - shown without a traceback, which could hold the key
    print("FAILED:", type(error).__name__, str(error).replace(key, "<key>")[:600])
