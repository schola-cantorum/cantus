"""An unrelated RuntimeError raised while the app is built (a channel's mount())."""

from s11_common import registry  # noqa: F401


class Broken:
    name = "broken"

    async def receive(self):
        return None

    async def send(self, *a, **k):
        return None

    def mount(self, app):
        raise RuntimeError("mine")


channel = Broken()
