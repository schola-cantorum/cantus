import os
from cantus.serve.channels.discord import DiscordRealtimeChannel

channel = DiscordRealtimeChannel(os.environ["P_TOK"], "00" * 32, "1")
