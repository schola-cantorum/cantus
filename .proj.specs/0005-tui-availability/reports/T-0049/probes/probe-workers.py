"""Probes for T-0049, Textual 8.2.8: when is a worker over, and what happens in which order when the app ends?"""

import asyncio
import warnings
from textual.app import App

warnings.simplefilter("ignore")


class A(App):
    BINDINGS = [("q", "quit", "")]

    def __init__(s, slow=0, wait=True):
        super().__init__()
        s.log_ = []
        s.slow = slow
        s.wait_ = wait
        s.w = None

    async def held(s):
        s.log_.append("began")
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            s.log_.append("cancelled")
            try:
                await asyncio.sleep(s.slow)
            except asyncio.CancelledError:
                s.log_.append("cancelled again")
                raise
            s.log_.append("ended")
            raise

    async def on_unmount(s):
        s.log_.append(
            f"unmount: worker {s.w.state.name}, is_cancelled {s.w.is_cancelled}"
        )
        if s.wait_:
            if not s.w.is_cancelled:
                s.w.cancel()
            done, late = await asyncio.wait(
                {asyncio.ensure_future(s.w.wait())}, timeout=0.5
            )
            s.log_.append(
                f"waited: {[type(d.exception()).__name__ for d in done]} late {len(late)}"
            )
            for t in late:
                t.cancel()
        s.log_.append("aclose")


async def main():
    a = A()
    async with a.run_test() as p:
        w = a.w = a.run_worker(a.held, group="cantus-refresh")
        a.workers.cancel_all()
        await p.pause(0.1)
        print(
            "cancelled before it began:",
            a.log_,
            "state",
            w.state.name,
            "finished",
            w.is_finished,
            "is_cancelled",
            w.is_cancelled,
            "in workers",
            w in a.workers,
        )
    for how in ("q", "leave"):
        for slow in (0, 0.2, 5):
            a = A(slow)
            async with a.run_test() as p:
                a.w = a.run_worker(a.held, group="cantus-refresh")
                await p.pause()
                if how == "q":
                    await p.press("q")
            print(how, "client ends", slow, "s after:", a.log_, "rc", a.return_code)


asyncio.run(main())
