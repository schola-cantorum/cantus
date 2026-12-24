import asyncio
from textual.app import App
from textual.widgets import DataTable


class T(DataTable):
    def rebuild(self, n, row=0, quiet=True):
        import contextlib

        with (
            self.prevent(DataTable.RowHighlighted)
            if quiet
            else contextlib.nullcontext()
        ):
            self.clear()
            for i in range(n):
                self.add_row(str(i))
            if row:
                self.move_cursor(row=row)


class A(App):
    log_ = []

    def compose(self):
        yield T(cursor_type="row")

    def on_mount(self):
        self.query_one(T).add_column("a")

    def on_data_table_row_highlighted(self, e):
        self.log_.append(("hl", e.cursor_row))

    async def held(self, name):
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            self.log_.append(("cancelled", name))
            raise

    async def on_unmount(self):
        self.log_.append(("unmount", [w.state.name for w in self.workers]))


async def main():
    a = A()
    A.log_ = []
    async with a.run_test() as p:
        t = a.query_one(T)
        for q in (False, True):
            t.rebuild(5, quiet=q)
            await p.pause()
            t.rebuild(5, 3, quiet=q)
            await p.pause()
            t.rebuild(5, 3, quiet=q)
            await p.pause(0.2)
            print("quiet", q, A.log_)
            A.log_.clear()
        t.focus()
        await p.press("down")
        await p.pause()
        print("down", A.log_)
        A.log_.clear()
        w = a.run_worker(a.held("refresh"), group="cantus-refresh")
        await p.pause()
        print("state", w.state, w.is_finished)
        a.run_worker(a.held("mine"), exclusive=True)
        await p.pause()
        print(w.state.name)
        a.workers.cancel_all()
        await p.pause()
        print("after cancel_all", w.state.name, w.is_finished, A.log_)
        A.log_.clear()
        a.run_worker(a.held("trace"), group="cantus-trace")
        await p.pause()
    print("exit", A.log_, a.return_code)
    b = A()

    async def bad():
        raise MemoryError("x")

    try:
        async with b.run_test() as p:
            b.run_worker(bad(), group="cantus-refresh")
            await p.pause(0.2)
    except BaseException as e:
        print(
            "raised",
            type(e).__name__,
            repr(getattr(e, "error", None)),
            "rc",
            b.return_code,
        )


asyncio.run(main())
