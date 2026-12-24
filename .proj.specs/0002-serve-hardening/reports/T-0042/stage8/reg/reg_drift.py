"""At import, replaces the class serve() instantiates with one whose schema route is elsewhere."""

import cantus.serve.app as app_module
from s11_common import registry, stamp  # noqa: F401


class Drifted(app_module.CantusFastAPI):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.router.routes[0].path = "/elsewhere.json"
        stamp(drifted_init_ran=True, routes=[r.path for r in self.router.routes])


app_module.CantusFastAPI = Drifted
