# ruff: noqa
"""Throwaway prototype of the background loop (epic 0003). Not the implementation.

RUN_MODE=thread : synchronous work goes through asyncio.to_thread (ADR-0016 as written)
RUN_MODE=caller : synchronous work goes back to the thread that is blocked in run()
RUN_MODE=daemon : synchronous work goes to a fresh daemon thread
"""
import asyncio, contextvars, functools, os, queue, signal, threading, time

MODE = os.environ.get("RUN_MODE", "thread")
POLL, GRACE = 0.1, 2.0
_lock = threading.Lock()
_loop = _thread = _pid = None
_caller = contextvars.ContextVar("caller", default=None)
_parent = contextvars.ContextVar("parent", default=None)


def get_loop():
    global _loop, _thread, _pid
    with _lock:
        if _loop is None or _pid != os.getpid():
            _loop = asyncio.new_event_loop()
            _thread = threading.Thread(target=_loop.run_forever, name="cantus-loop", daemon=True)
            _thread.start()
            _pid = os.getpid()
        return _loop


class Caller:
    def __init__(self):
        self.q, self.open = queue.SimpleQueue(), True

    async def submit(self, call):
        loop, done = asyncio.get_running_loop(), None
        done = loop.create_future()
        self.q.put((contextvars.copy_context(), call, loop, done))
        return await done


def _set(done, ok, value):
    if not done.done():
        done.set_result(value) if ok else done.set_exception(value)


async def blocking(fn, *a, **k):
    call, c = functools.partial(fn, *a, **k), _caller.get()
    if MODE == "caller" and c is not None and c.open:
        return await c.submit(call)
    if MODE == "daemon":
        loop = asyncio.get_running_loop(); done = loop.create_future(); ctx = contextvars.copy_context()
        def work():
            try: r = (True, ctx.run(call))
            except BaseException as e: r = (False, e)
            try: loop.call_soon_threadsafe(_set, done, *r)
            except RuntimeError: pass
        threading.Thread(target=work, daemon=True).start()
        return await done
    return await asyncio.to_thread(call)


class RunCancelled(RuntimeError):
    pass


def run_sync(make_coro):
    loop = get_loop()
    if threading.current_thread() is _thread:
        raise RuntimeError("run() was called on cantus's own event loop; use `await agent.arun(...)` here")
    caller, stopped, box = Caller(), threading.Event(), {}

    async def main():
        box["task"] = asyncio.current_task()
        try:
            return await make_coro()
        finally:
            stopped.set()

    def submit():
        _caller.set(caller)
        return asyncio.run_coroutine_threadsafe(main(), loop)

    fut = contextvars.copy_context().run(submit)
    fut.add_done_callback(lambda f: caller.q.put(None))
    asked = []

    def cancel():
        asked.append(True)
        t = box.get("task")
        (loop.call_soon_threadsafe(t.cancel) if t else fut.cancel())

    prev = None
    if threading.current_thread() is threading.main_thread():
        h = signal.getsignal(signal.SIGINT)
        if callable(h) and h is not signal.default_int_handler:
            prev = h
            signal.signal(signal.SIGINT, lambda s, f: (cancel(), prev(s, f)))
    try:
        while not fut.done():
            try:
                item = caller.q.get(timeout=POLL)
            except queue.Empty:
                continue
            if item is None:
                break
            ctx, call, lp, done = item
            try:
                r = (True, ctx.run(call))
            except Exception as e:
                r = (False, e)
            lp.call_soon_threadsafe(_set, done, *r)
        try:
            return fut.result()
        except (asyncio.CancelledError, __import__("concurrent.futures").futures.CancelledError) as e:
            if asked:
                raise KeyboardInterrupt from None
            raise RunCancelled("the run was cancelled from inside") from e
    except BaseException as e:
        if not stopped.is_set() and not fut.done():
            cancel()
            box["stopped_in_time"] = stopped.wait(GRACE)
        raise
    finally:
        caller.open = False
        if prev is not None:
            signal.signal(signal.SIGINT, prev)
