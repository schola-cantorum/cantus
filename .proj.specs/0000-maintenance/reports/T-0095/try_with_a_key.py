"""The README's example with a real key of your own (T-0095). It asks for the key without showing it, and never prints it.

From the repository folder:
    uv run --no-project --python 3.13 --refresh-package cantus-agent --with ".[anthropic]" python .proj.specs/0000-maintenance/reports/T-0095/try_with_a_key.py anthropic
    uv run --no-project --python 3.13 --refresh-package cantus-agent --with ".[google]" python .proj.specs/0000-maintenance/reports/T-0095/try_with_a_key.py google

It asks the model at most three times (the SDK can repeat a request that failed), billed to your account.
"""

import getpass
import os
import sys
import warnings

from cantus import Agent, ChatModelAsHandle, load_chat_model

VARIABLE, MODEL = {
    "anthropic": ("ANTHROPIC_API_KEY", "anthropic/claude-sonnet-4-6"),
    "google": ("GOOGLE_API_KEY", "google/gemini-3.6-flash"),
}[sys.argv[1]]
warnings.simplefilter("error", getpass.GetPassWarning)  # rather stop than show what is typed
key = (os.environ.get(VARIABLE) or getpass.getpass(f"{VARIABLE} (not shown): ")).strip()
if not key:
    sys.exit(f"{VARIABLE} is empty")


def hidden(text: str) -> str:
    return text.replace(key, "<key>").replace(repr(key)[1:-1], "<key>")


class Shown(ChatModelAsHandle):
    def generate(self, prompt: str, **kwargs: object) -> str:
        said = super().generate(prompt, **kwargs)
        print("the model said:", hidden(repr(said)))
        return said


try:
    agent = Agent(model=Shown(load_chat_model(MODEL, api_key=key), system="You are terse."))
    final = agent.run("What is 17 plus 25?", max_iterations=3).stream[-1]
    print("RESULT:", hidden(repr(getattr(final, "answer", type(final).__name__))))
except Exception as error:  # noqa: BLE001 - shown without a traceback, which could hold the key
    print("FAILED:", type(error).__name__, hidden(str(error))[:600])
