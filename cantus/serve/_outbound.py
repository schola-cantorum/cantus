"""cantus.serve._outbound — outgoing connections, and what is said when one cannot be made.

The address of a proxy can hold a password, and the libraries put that address, or a part of it,
into the text of their errors. So what leaves here has a fixed text and is chained to nothing.
Not public.
"""

from __future__ import annotations

import logging
import re

import httpx

# `cantus tui` says the same two sentences. The TUI needs another extra, so they stand here again;
# a test holds them equal.
PROXY_SETTINGS = (
    "the proxy settings cannot be used; check HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY, "
    "also in lower case, and the proxy settings of the system"
)
CERTIFICATES = "the certificates cannot be loaded; check SSL_CERT_FILE and SSL_CERT_DIR"

# The addresses with a token in them: Telegram's hold the bot's, Discord's an interaction's or the
# one of a webhook.
_ADDRESS_WITH_A_TOKEN = re.compile(
    r"(https://api\.telegram\.org/(?:file/)?bot"
    r"|https://(?:[a-z]+\.)?discord(?:app)?\.com/api/(?:v[0-9]+/)?(?:interactions|webhooks)/[^/]+/)"
    r"[^/?#]+"
)


class _HideTokens(logging.Filter):
    """Writes ``***`` for the token in an address that httpx logs, at INFO, for each request."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Change the record's address if it has a token; keep every record."""
        if isinstance(record.args, tuple):
            record.args = tuple(_without_token(value) for value in record.args)
        return True


def _without_token(value: object) -> object:
    """``value``, or the text of it with ``***`` when it is an address with a token."""
    if not isinstance(value, httpx.URL):
        return value
    text, found = _ADDRESS_WITH_A_TOKEN.subn(r"\1***", str(value))
    return text if found else value


# One object for the whole process: a logger takes the same filter only once.
_HIDE_TOKENS = _HideTokens()


def http_client() -> httpx.AsyncClient:
    """The HTTP client of an application, which every channel shares.

    From the first one on, the log of httpx shows no token in an address of Telegram or Discord.

    Raises:
        RuntimeError: httpx cannot build a client from the proxy settings or the certificates of
            the environment, or for another reason, of which the text names the type only.
    """
    logging.getLogger("httpx").addFilter(_HIDE_TOKENS)
    try:
        return httpx.AsyncClient(timeout=10.0)
    except OSError:  # also ssl.SSLError, which can be a ValueError as well
        problem = CERTIFICATES
    except (httpx.InvalidURL, ValueError, ImportError):  # there is no URL here but a proxy's
        problem = PROXY_SETTINGS
    except Exception as error:
        problem = f"the HTTP client cannot be built ({type(error).__name__})"
    # Raised out here, because what is raised inside `except` is chained to the first error.
    raise RuntimeError(problem)


def check_token(token: str, setting: str) -> None:
    """Raise ``ValueError`` when ``token`` cannot be sent after a word in an HTTP header.

    It has to be printable ASCII without a space at its end; one at its start can be sent. The
    libraries would put the whole header into their error. The text names ``setting`` only.
    """
    if not (token.isascii() and token.isprintable() and token == token.rstrip()):
        raise ValueError(f"{setting} holds a character that cannot be sent in an HTTP header")
