# ruff: noqa
"""Second throwaway prototype: the repairs of review round 1. Nothing here catches SystemExit or KeyboardInterrupt without raising it
again (ADR-0002). run() = run_sync(coroutine function); the same coroutine awaited on another loop = arun()."""
import asyncio, contextvars, functools, os, queue, signal, threading, time

POLL, GRACE, PING = 0.1, 2.0, 0.2
_lock = threading.Lock()
_home = None                                        # the current Home
_run = contextvars.ContextVar("run", default=None)  # the innermost Run


class RunCancelled(RuntimeError): pass


class Home:
    """The loop, its thread, and why it ended."""
    def __init__(self):
        self.pid, self.loop, self.error, self.suspect = os.getpid(), asyncio.new_event_loop(), None, False
        self.thread = threading.Thread(target=self.serve, name="cantus-loop", daemon=True); self.thread.start()
    def serve(self):
        try: self.loop.run_forever()
        except BaseException as e:      # sys.exit() in async code: tell the callers, clean up, let it go on
            self.error = e
            for t in asyncio.all_tasks(self.loop): t.cancel()
            self.loop.run_until_complete(asyncio.sleep(0))
            raise
    def answers(self):
        if self.pid != os.getpid() or self.error is not None or not self.thread.is_alive(): return False
        if self.suspect:
            ok = threading.Event(); self.loop.call_soon_threadsafe(ok.set)
            if not ok.wait(PING): return False
            self.suspect = False
        return True


def home():
    global _home
    with _lock:
        if _home is None or not _home.answers(): _home = Home()
        return _home


class Run:
    """One run() or arun(). Once it is over, neither it nor a run inside it begins another step."""
    def __init__(self, caller=None):
        self.outer, self.over, self.caller = _run.get(), False, caller
    def ended(self): return self.over or (self.outer is not None and self.outer.ended())
    def check(self):
        if self.ended(): raise asyncio.CancelledError("the run is over")


class Caller:
    def __init__(self, loop): self.q, self.loop = queue.SimpleQueue(), loop


def _deliver(loop, done, ok, value):
    def put():
        if not done.done(): done.set_result((ok, value))   # as a value: a Future refuses StopIteration
    try: loop.call_soon_threadsafe(put)
    except RuntimeError: pass


async def outcome(fn, *a, **k):
    """Run synchronous code off the loop; (True, result) or (False, exception)."""
    r = _run.get()
    if r: r.check()
    loop = asyncio.get_running_loop(); done = loop.create_future(); ctx = contextvars.copy_context(); call = functools.partial(fn, *a, **k)
    c = r
    while c is not None and c.caller is None: c = c.outer
    if c is not None and c.caller.loop is loop:             # only the loop of that run() may use its caller
        c.caller.q.put((ctx, call, done))
    else:
        def work():
            try: v = ctx.run(call)
            except Exception as e: _deliver(loop, done, False, e)
            except BaseException as e: _deliver(loop, done, False, e); raise
            else: _deliver(loop, done, True, v)
        threading.Thread(target=work, name="cantus-call", daemon=True).start()
    ok, v = await done
    if ok and (asyncio.isfuture(v) or asyncio.iscoroutine(v)):
        try: return True, await v
        except Exception as e: return False, e
    return ok, v


async def blocking(fn, *a, **k):
    ok, v = await outcome(fn, *a, **k)
    if ok: return v
    if isinstance(v, StopIteration): raise RuntimeError("synchronous code raised StopIteration") from v
    raise v


async def arun(make):
    r = Run(); tok = _run.set(r)
    try: return await make()
    finally: r.over = True; _run.reset(tok)


def run_sync(make):
    h = home()
    if threading.current_thread() is h.thread: raise RuntimeError('run() was called from async code on cantus\'s own event loop')
    caller = Caller(h.loop); r = Run(caller); stopped = threading.Event(); box = {}; asked = []

    async def main():
        box["task"] = asyncio.current_task(); _run.set(r)
        try:
            r.check(); return await make()
        finally: stopped.set()

    def cancel():
        asked.append(1); r.over = True
        h.loop.call_soon_threadsafe(lambda: box["task"].cancel() if "task" in box else None)

    prev = None
    try:
        if threading.current_thread() is threading.main_thread():       # before the work is handed over
            s = signal.getsignal(signal.SIGINT)
            if callable(s) and s is not signal.default_int_handler:
                prev = s; signal.signal(signal.SIGINT, lambda a, b: (cancel(), prev(a, b)))
        fut = contextvars.copy_context().run(asyncio.run_coroutine_threadsafe, main(), h.loop)
        fut.add_done_callback(lambda f: caller.q.put(None))
        while not fut.done():
            if not h.thread.is_alive():
                t = box.get("task")
                raise h.error if h.error is not None else RunCancelled("the loop ended")
            try: item = caller.q.get(timeout=POLL)
            except queue.Empty: continue
            if item is None: break
            ctx, call, done = item
            if r.ended(): continue
            try: v = ctx.run(call)
            except Exception as e: _deliver(h.loop, done, False, e)
            else: _deliver(h.loop, done, True, v)
        import concurrent.futures as cf
        try: return fut.result()
        except (asyncio.CancelledError, cf.CancelledError) as e:
            if asked: raise KeyboardInterrupt from None
            raise RunCancelled("The run was cancelled from inside") from (h.error or e)
    finally:
        if not stopped.is_set():        # an exception is on its way out
            h.suspect = True            # first: a second Ctrl-C may end the wait below
            try:
                if h.thread.is_alive(): cancel(); stopped.wait(GRACE)
            finally: r.over = True
        r.over = True
        if prev is not None: signal.signal(signal.SIGINT, prev)
