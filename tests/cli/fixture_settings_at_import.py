"""Registry module that builds `Settings()` while it is imported (T-0037, C2-14)."""

from cantus.config import Settings
from cantus.core.registry import Registry

settings = Settings()
registry = Registry()
