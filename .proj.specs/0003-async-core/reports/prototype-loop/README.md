# Prototype of the background loop, 2026-12-31

Throwaway code, not the implementation. Run on macOS (arm64) with `cantus` as on `main` at `6293b0a5`, on Python 3.12, 3.13 and 3.14, and in a
real Jupyter kernel (ipykernel 7.4.0, driven by `jupyter_client`). Everything here is *run* unless marked. Not run: Windows, Linux, Colab, Ollama;
of MLX older than 0.33.0 only the random numbers.

`runner.py` has one background loop and three ways to run a synchronous Tool: `thread` is `asyncio.to_thread` (ADR-0016 as written), `daemon`
is a fresh daemon thread per call, `caller` hands the call back to the thread that is blocked in `run()`. asgiref's `async_to_sync` with
`thread_sensitive=True` is the known form of `caller` (*read*, from memory; check before citing).

## The same in all three ways

Result and exception type arrive unchanged; context variables reach the run and the Tool, changes do not come back; a `CancelledError` from inside becomes a
`RuntimeError` subclass with its cause; `run()` on the loop's own thread raises instead of hanging; `run()` works inside a running loop, in a
kernel, and after `nest_asyncio.apply()`; an interrupt ends the run in about 0.1 s as `KeyboardInterrupt`, also under `asyncio.run`, and lets
async work clean up; output of a Tool appears in the right cell; `input()` in a Tool works in the kernel; a child made by `fork` can run when
the loop is made again for its process id. One call costs 0.1 to 0.2 ms.

## Where they differ

| | today (0.7.3) | `thread` | `daemon` | `caller` |
|---|---|---|---|---|
| `sqlite3` connection from the notebook, used in a Tool | works | `ToolErrorObservation`, `ProgrammingError: SQLite objects created in a thread can only be used in that same thread` | the same error | works |
| Ctrl-C while a Tool runs | the Tool stops | **the Tool goes on** | the Tool goes on | the Tool stops |
| A script after Ctrl-C | ends at once | waits until the Tool is done (3 s of a 4 s Tool) | ends at once | ends at once |
| A Tool that calls `run()` of another agent, interrupted | not measured | **the inner run goes on**, 4 steps then 9 | goes on | stops |
| Such calls 20 deep on an 8-core computer | not measured | **hangs**: the pool has 12 threads | works | works |

`caller` helps only under `run()`. With `await agent.arun()` nobody is blocked, so a synchronous Tool goes to a thread there and the
`sqlite3` error appears (`results-kernel.txt`). In that case an interrupt from Jupyter took effect only when the running Tool had ended
(2.7 s, not 1.0 s).

## For the spec, whichever way is taken

- `Future.cancel()` marks the future of `run_coroutine_threadsafe` as done at once, while the task still cleans up. ADR-0016 says to decide from
  the future whether the work has stopped; the prototype needed an event that the task sets at its end.
- A harness that starts its child in the background of a shell script has SIGINT ignored. The first run of the interrupt scenarios was
  empty for that reason; `child.py` now restores the handler. An interrupt test needs a control that shows that the signal arrived.

## MLX

On mlx 0.31.2 and 0.32.1 every fresh thread draws the same numbers, as ADR-0016 says; on 0.33.0 it does not. On all three the random state is per
thread: `mx.random.seed(1)` in the main thread does not reach a worker (`results-mlx-seed.txt`, raw draws, two processes each). `pyproject.toml` allows
all of them (`mlx-lm>=0.31`). Loading the model in one thread and generating in another raised no error on 0.33.0 (`results-other.txt`). Under
`caller`, `run()` generates on the thread that called it, so nothing changes against today; `arun()` still needs one dedicated thread.

## The default prompt

The only model on this computer is SmolLM-135M (76 MB). It produces no JSON with today's prompt nor with either of two wordings that state the format
(`results-other.txt`). That says nothing about the wordings: the model is too small. `prompts.py` is ready for a larger one.
