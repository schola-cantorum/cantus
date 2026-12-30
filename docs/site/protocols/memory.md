# `Memory` Protocol

## What it is, and when to use it

Memory handles an agent's stateful recall: it stores past conversation turns and retrieves them later under some query, so they can be folded into a new prompt. The key difference from tools, the hook helpers (analyzer/validator), and workflows is that memory **always carries state**: a buffer, an index, an embedding matrix. None of that can be expressed cleanly as a single pure function call.

## Why there is no `@memory` decorator and no `register_memory`

This is a deliberate asymmetry, and one of the framework's teaching points:

- The other protocols can start from a stateless function, so a decorator entry and a function-pass entry are the friendliest starting points for students.
- The smallest viable memory implementation (`ShortTermMemory`) needs a `deque(maxlen=n)` the moment you construct it; the BM25 and embedding variants need to build an index and cache embeddings. **State cannot be written as a single function**, and forcing it into a decorator would mislead students into thinking "memory is the same kind of thing as a tool."
- For that reason, `from cantus import memory` and `from cantus import register_memory` **raise ImportError on purpose** at the package surface, and tests guard that contract.

When students notice the gap, they learn that "can this be written as a decorator?" is a real design judgement, and that it correlates strongly with whether there is state involved.

## Class-first style (the only canonical style)

```python
from cantus.protocols.memory import Memory, Turn

def _classify(text: str) -> str:
    return "travel" if "Tainan" in text else "general"  # stand-in for a real topic classifier

class TopicMemory(Memory):
    """Group turns by topic keyword and recall the matching bucket."""

    def __init__(self) -> None:
        self._buckets: dict[str, list[Turn]] = {}

    def remember(self, turn: Turn) -> None:
        topic = _classify(turn.user)
        self._buckets.setdefault(topic, []).append(turn)

    def recall(self, query: str) -> list[Turn]:
        topic = _classify(query)
        return list(self._buckets.get(topic, []))

mem = TopicMemory()
mem.remember(Turn(user="What to eat in Tainan?", assistant="Danzai noodles."))
mem.remember(Turn(user="Explain recursion.", assistant="A function calling itself."))
print(len(mem.recall("Tainan snacks")))
```

An implementation only needs to override two methods: `remember(turn)` and `recall(query)`. `Turn` is a frozen dataclass, `Turn(user: str, assistant: str)`, with two more fields that you can leave out (`timestamp` and `type`).

## Trade-offs across the four built-in implementations

| Class | Mechanism | Trade-off |
| --- | --- | --- |
| `ShortTermMemory(n=10)` | `collections.deque(maxlen=n)`, strictly in arrival order | Fastest and simplest; ignores the query; remembers only the most recent turns, and old ones get pushed out |
| `BM25Memory(top_k=5)` | `rank-bm25` keyword retrieval | No model weights needed; accurate when the relevant keyword actually appears; the tokenizer is plain whitespace splitting, so judge it carefully for mixed CJK and English text |
| `EmbeddingMemory(top_k=5, model_name=...)` | sentence-transformers cosine similarity | Catches semantically similar sentences; slow to load the first time and needs an extra dependency; for short sentences or rare words it does not always beat BM25 |
| `MarkdownMemory(path, top_k=10)` | YAML-frontmatter chunks written into a single `.md` file | Human-readable and git-diff friendly; recall is a case-insensitive substring match; returns in file order; the cap is tunable through `top_k` |

The teaching progression maps neatly onto four levels: data structure (deque) → information retrieval (BM25) → machine learning (embeddings) → file persistence (markdown). You can introduce them one at a time as students advance.

## The two-tier API

cantus splits Memory into two tiers: the lower tier of four explicit `Memory` implementations, and the upper-tier `AutoMemory` that exposes four LLM-facing tools.

- **Lower tier**: host code calls `mem.recall(query)` and `mem.remember(turn)` itself. The student controls exactly when each retrieval and each write happens, which suits teaching and deterministic flows.
- **Upper tier**: `AutoMemory(backend=mem)` wraps any lower-tier memory into four cantus tools (`view`, `create`, `str_replace`, `delete`). The names are those of commands in Anthropic's memory tool, but these tools work on turns, not on files. Pass them with `Agent(model, tools=auto.tools)` and the LLM decides for itself when to read and write.

```python
from cantus.protocols.memory import MarkdownMemory, AutoMemory, Turn

backend = MarkdownMemory("memo.md")            # lower-tier explicit API
backend.remember(Turn(user="q", assistant="a"))
print(backend.recall("q"))                      # [Turn(user='q', assistant='a', ...)]

auto = AutoMemory(backend=backend)              # upper tier: 4 tools for the LLM
print([t.name for t in auto.tools])             # ['view', 'create', 'str_replace', 'delete']
```

**Design details**:

- `AutoMemory` uses **composition**: it holds any `Memory` as its backend rather than inheriting from `Memory`, so it does not disturb the lower-tier ABI. `AutoMemory` is itself not a `Memory` subclass.
- `auto.tools` is an **instance-level cache**: every access returns **the same list object**, so the spec the LLM sees does not drift between turns.
- The docstring on the `tools` property always contains the literal string `"LLM has full CRUD access"`, so static introspection and IDE hover both surface the warning.

## `MarkdownMemory` path safety

`MarkdownMemory(path)` runs a four-step "resolve-then-classify" check in its constructor:

1. **Windows UNC**: a raw string beginning with `\\` or `//` raises `ValueError("path traversal ...")`.
2. **Path traversal**: a raw string containing `..` whose `path.resolve()` lands outside the current cwd subtree raises `ValueError("path traversal ...")`.
3. **System path**: a path that resolves under `/etc`, `/sys`, `/proc`, `/dev`, or `/root` (including the macOS canonical forms such as `/private/etc`) raises `ValueError("system path ...")`. Symlink attacks (for example `/tmp/memo.md` pointing at `/etc/passwd`) are caught here because `resolve()` unwraps the link before classification.
4. **Unsafe file type**: a resolved target that is a FIFO, socket, or block device raises `ValueError("unsafe file type ...")`.

Every rejection completes **before** the file is opened. A rejected path is never created, opened, or touched by any IO beyond the `stat()` needed to classify it.

## Changing or deleting turns in a `MarkdownMemory` file

Do not change the file with an editor or with a script that rewrites it. cantus reads the `user:` and `assistant:` lines at the top of each turn. The indented text below them is a copy for people: changing or deleting it there changes nothing for the agent. And a change can turn text of an answer into a turn that nobody said, or lose a turn:

- **In a file that cantus 0.7.2 or older has written to,** saving the file or writing it back can be enough, because that can change the line ends.
- **In a file that only 0.7.3 or later has written to,** changing the line ends to LF or CRLF does no harm. Removing the spaces at the start of lines, breaking long lines, typing a line `---`, deleting all line ends at the end of the file, or running a Markdown formatter over it (format on save) can.

Let cantus 0.7.3 or later write a new file instead. The code below copies the turns into a new file: it leaves out those with a certain text, and shows how to change one. Stop whatever is using the memory file first.

Then check the version: `python -c "import cantus; print(cantus.__version__)"` has to print 0.7.3 or later. With 0.7.2 the code would store a turn that nobody said in the new file as a real one, and nothing could tell them apart any more.

```python
import dataclasses

from cantus.protocols.memory import MarkdownMemory

old = MarkdownMemory("memo.md", top_k=10**9)
new = MarkdownMemory("memo-new.md")
for turn in old.recall(""):
    if "0912" in turn.user + turn.assistant:  # what you want to drop
        continue
    if "Tainan" in turn.user:  # what you want to change
        turn = dataclasses.replace(turn, user=turn.user.replace("Tainan", "Kaohsiung"))
    new.remember(turn)
```

Run it once; a second run adds every turn to the new file again. An old file can hold turns that nobody said, so check the new one before you use it:

1. Print every turn. Do that in a new Python session; do not add it to the code above and run that again. First `from cantus.protocols.memory import MarkdownMemory`, then `for turn in MarkdownMemory("memo-new.md", top_k=10**9).recall(""): print(turn)`. If the text of a turn also stands inside an answer that was printed before it, probably nobody said that turn. Do not only open the file: Chinese that a user wrote is stored there as codes that begin with `\u`.
2. To drop another turn, add a condition to the code above, delete `memo-new.md` and run the code again.
3. If `memo.md` was ever damaged or edited, some turns may not be read, or have lost their answer, and nothing says so. Make sure that all you want to keep is in the new file. If the new file is missing or empty, do not delete `memo.md`. If the code ends with `UnicodeDecodeError`, `memo.md` is damaged: keep it, and go on with a new file.
4. The new file does not keep the permissions of the old one: if only you could read `memo.md`, set that again for `memo-new.md`, on macOS or Linux with `chmod 600 memo-new.md`.
5. Point your program at `memo-new.md` and delete `memo.md`: until then, what you wanted to drop is still in the old file.

## `AutoMemory`: autonomous LLM CRUD, and a production warning {#automemory-production-warning}

The four tools returned by `AutoMemory.tools` **let the LLM read and write memory by default**, with no built-in content filter. In a teaching setting that is intentional: students need to see the trade-offs of letting an LLM write on its own. The base `Memory` protocol has no hard delete, so `delete` removes nothing and only reports how many turns `recall(query)` finds, and `str_replace` adds a corrected copy and does not remove the original. **Before any production use**, put a tool of your own in front of a memory tool and give the agent only the tools it needs:

```python
from cantus import Agent, AutoMemory, ChatModelAsHandle, load_chat_model, tool
from cantus.protocols.memory import MarkdownMemory

model = ChatModelAsHandle(load_chat_model("openai/gpt-4o-mini"))  # under docs tests: cantus_docs_model()
backend = MarkdownMemory("memo.md")

memory = AutoMemory(backend=backend)
view, create, str_replace, delete = memory.tools

@tool
def remember(user: str, assistant: str) -> str:
    """Save one turn, unless it contains the word password."""
    if "password" in f"{user} {assistant}".lower():
        raise ValueError("refusing to store a password")
    return create(user=user, assistant=assistant)

agent = Agent(model, tools=[view, remember])
```

The check is only an example. It looks for the word `password`; it does not notice a password such as `hunter2`.

Treat what `view` gives back as text you cannot trust. If a stranger's message was stored, the model reads it again later, and the message can hold instructions for the model.

## EventStream JSON-Lines persistence

`cantus.core.event_stream_persistence.JsonLinesPersistence(path)` is an optional persistence plug for the EventStream. Each `append(event)` immediately calls `os.fsync` and writes to a single `.jsonl` file; `load()` rebuilds the event list from that file. The default `EventStream` stays in memory, so this plug is an explicit opt-in.

```python
from cantus.core.event_stream_persistence import JsonLinesPersistence

p = JsonLinesPersistence("session-001.jsonl")
p.append({"action": "search", "query": "Tainan"})
p.append({"observation": "found 3 books"})

# Reload across sessions
restored = JsonLinesPersistence("session-001.jsonl").load()
print(restored)  # [{'action': 'search', ...}, {'observation': ...}]
```

You should see, across the five blocks above:

```text
1
[Turn(user='q', assistant='a', timestamp=None, type='assistant')]
['view', 'create', 'str_replace', 'delete']
[{'action': 'search', 'query': 'Tainan'}, {'observation': 'found 3 books'}]
```

This is the output in an empty folder. `memo.md`, `memo-new.md` and `session-001.jsonl` stay there, so a second run prints more entries and stores every turn in `memo-new.md` again.

**Design constraints**:

- `json.dumps` runs **before** `open()`. A non-serializable event raises `TypeError("... not JSON serializable ...")`, and the file is neither created (cold start) nor modified (existing file).
- A newly created file uses POSIX mode `0o600`, so other users on a shared machine cannot read sensitive conversation logs.
- Every `append` calls fsync. The teaching positioning assumes a single-digit number of events per second, where the performance cost is negligible. At hundreds of events per second the fsync can become the bottleneck: use a real database for that, not this file plug.

## Common mistakes

- **Forgetting to initialize the internal container in `__init__`**, so the first call to `recall` raises `AttributeError`.
- **Assuming you can register with `@memory`**: the package surface raises ImportError directly. Use a class instead.
- **Putting an LLM call inside `recall`**: memory should be pure retrieval. For summarization, split it into a tool or a workflow, then let memory store the result.
- **Using `BM25Memory` or `EmbeddingMemory` without installing the extras**: at runtime you will be told to run `pip install "cantus-agent[memory]"` (in a uv environment, `uv pip install "cantus-agent[memory]"`).
