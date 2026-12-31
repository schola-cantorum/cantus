"""Stage-8 registry for T-0037: one Tool with no side effects, and a LINE channel."""
from cantus import Registry, tool
from cantus.serve.channels.line import LineWebhookChannel


def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


registry = Registry(tools=[tool(add)])
line = LineWebhookChannel(channel_secret="s8-throwaway-secret", channel_access_token="s8-throwaway-token")
