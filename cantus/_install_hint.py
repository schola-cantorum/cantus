"""The install command every cantus hint gives for a missing extra.

cantus is imported as ``cantus`` but installed as ``cantus-agent``. A hint names the
distribution, quotes the requirement in double quotes (single quotes fail in Windows
``cmd.exe``; an unquoted bracket is a glob pattern in bash and zsh), and gives the uv form
too, because a uv-created virtual environment has no ``pip`` of its own.
"""

from __future__ import annotations


def install_command(extra: str) -> str:
    """The command that installs ``extra``, in its pip and uv forms.

    Args:
        extra: The name of an optional-dependency group of ``cantus-agent``.

    Returns:
        ``pip install "cantus-agent[<extra>]" (in a uv environment: uv pip install
        "cantus-agent[<extra>]")``.
    """
    requirement = f'"cantus-agent[{extra}]"'
    return f"pip install {requirement} (in a uv environment: uv pip install {requirement})"
