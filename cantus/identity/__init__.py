"""cantus.identity — Soul as a first-class identity abstraction.

`Soul` loads a SOUL.md file with six H2 sections (`Name & Role`,
`Personality`, `Rules`, `Tools`, `Output format`, `Handoffs`) and
renders them back as stable text that `Agent(soul=...)` puts in front of
the prompt.

Failure to parse a SOUL.md raises `SoulParseError`, a `ValueError`
subclass that carries the missing / duplicate / unexpected section
lists so callers can show actionable error messages.
"""

from cantus.identity.soul import Soul, SoulParseError

__all__ = ["Soul", "SoulParseError"]
