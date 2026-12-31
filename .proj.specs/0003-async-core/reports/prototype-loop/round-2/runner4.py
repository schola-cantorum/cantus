# ruff: noqa
"""Fourth throwaway prototype: also what the challenger found. Nothing here catches SystemExit or KeyboardInterrupt without raising it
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
            left = asyncio.all_tasks(self.loop)
            for t in left: t.cancel()
            if left: self.loop.run_until_complete(asyncio.wait(left, timeout=GRACE))   # the others may clean up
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
        self.outer, self.over, self.caller = _run.get(), False, caller   # over: interrupted, cancelled or failed
    def ended(self): return self.over or (self.outer is not None and self.outer.ended())
    def check(self):
        if self.ended(): raise asyncio.CancelledError("the run is over")


class Caller:
    def __init__(self, loop): self.q, self.loop, self.open, self.lock = queue.SimpleQueue(), loop, True, threading.Lock()
    def put(self, item):
        with self.lock:
            if self.open: self.q.put(item)
            return self.open
    def close(self):                # what still waits gets threads: the caller goes away
        with self.lock: self.open = False
        while True:
            try: item = self.q.get_nowait()
            except queue.Empty: return
            if item is not None and not item[3].ended(): _thread(self.loop, *item[:3])


def _thread(loop, ctx, call, done):
    def work():
        try: v = ctx.run(call)
        except Exception as e: _deliver(loop, done, False, e)
        except BaseException as e: _deliver(loop, done, False, e); raise
        else: _deliver(loop, done, True, v)
    threading.Thread(target=work, name="cantus-call", daemon=True).start()


def _deliver(loop, done, ok, value):
    def put():
        if not done.done(): done.set_result((ok, value))   # as a value: a Future refuses StopIteration
    try: loop.call_soon_threadsafe(put)
    except RuntimeError: pass


def adopt(ctx):
    here = contextvars.copy_context()
    for var, value in ctx.items():
        if var not in (_run,) and here.get(var, adopt) is not value: var.set(value)


async def outcome(fn, *a, **k):
    """Run synchronous code off the loop; (True, result) or (False, exception)."""
    r = _run.get()
    if r: r.check()
    loop = asyncio.get_running_loop(); done = loop.create_future(); ctx = contextvars.copy_context(); call = functools.partial(fn, *a, **k)
    c = r
    while c is not None and c.caller is None: c = c.outer
    # only the loop of that run() may use its caller, and only while it waits
    if not (c is not None and c.caller.loop is loop and c.caller.put((ctx, call, done, r))): _thread(loop, ctx, call, done)
    ok, v = await done
    adopt(ctx)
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
    """In a task of its own, so that no context variable stays behind in the caller's task for the next user."""
    async def main():
        r = Run(); _run.set(r)
        try: return await make()
        except BaseException: r.over = True; raise
    return await asyncio.get_running_loop().create_task(main())


def run_sync(make):
    h = home()
    if threading.current_thread() is h.thread: raise RuntimeError('run() was called from async code on cantus\'s own event loop')
    caller = Caller(h.loop); r = Run(caller); stopped = threading.Event(); box = {}; asked = []

    async def main():
        box["task"] = asyncio.current_task(); _run.set(r)
        try:
            r.check(); v = await make(); box["ctx"] = contextvars.copy_context(); return v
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
            if h.error is not None and stopped.is_set() or not h.thread.is_alive():
                t = box.get("task")
                raise h.error if h.error is not None else RunCancelled("the loop ended")
            try: item = caller.q.get(timeout=POLL)
            except queue.Empty: continue
            if item is None: break
            ctx, call, done, whose = item
            if whose.ended() or done.cancelled(): continue
            try: v = ctx.run(call)
            except Exception as e: _deliver(h.loop, done, False, e)
            else: _deliver(h.loop, done, True, v)
        import concurrent.futures as cf
        try:
            v = fut.result(); adopt(box["ctx"]); return v
        except (asyncio.CancelledError, cf.CancelledError) as e:
            if asked: raise KeyboardInterrupt from None
            raise RunCancelled("The run was cancelled from inside") from (h.error or e)
    finally:
        if not stopped.is_set():        # an exception is on its way out
            h.suspect = True            # first: a second Ctrl-C may end the wait below
            try:
                if h.thread.is_alive():
                    cancel(); end = time.monotonic() + GRACE
                    while not stopped.wait(POLL) and time.monotonic() < end: pass     # in pieces: Windows
            finally: r.over = True
        caller.close()
        if prev is not None: signal.signal(signal.SIGINT, prev)
