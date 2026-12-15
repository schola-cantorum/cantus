"""cantus.config — 12-factor settings via pydantic-settings.

`cantus.config.Settings` is the single configuration object consumed by
`cantus.serve(...)`. Environment variables prefixed `CANTUS_SERVE_*` populate
fields with pydantic's standard type coercion. v0.4.1 (cantus-serve-security)
adds the opt-in auth gate fields (`auth_mode`, `api_key`, `bearer_token`,
`dashboard_requires_auth`) backed by `pydantic.SecretStr` so token values are
masked in `repr`, JSON dumps, and the generated OpenAPI schema. The `env_file`
option is still intentionally NOT enabled — `.env` loading remains out of
scope. The module gates on `pydantic_settings` so a missing SDK surfaces a
clear ImportError with the install hint, mirroring the `cantus.adapters.mcp`
pattern.
"""

from __future__ import annotations

import ipaddress
import re
from enum import Enum
from typing import NamedTuple

from pydantic import SecretStr, field_validator

from cantus._install_hint import install_command

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError as exc:
    raise ImportError(
        "cantus.config requires pydantic-settings. "
        f"Run: {install_command('serve')}"
    ) from exc


class AuthMode(str, Enum):
    """Authentication mode for `cantus.serve(...)`.

    Three modes:

    * ``NONE`` — no auth gate (v0.4.0 behaviour, the default).
    * ``BEARER`` — `Authorization: Bearer <token>` header required.
    * ``API_KEY`` — `X-API-Key: <token>` header required.

    The enum is `str`-valued so pydantic-settings can coerce the
    `CANTUS_SERVE_AUTH_MODE` env variable (a string) directly to a member.
    """

    NONE = "none"
    BEARER = "bearer"
    API_KEY = "api-key"


_HOST_NAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?")


def _allowed_host_entry(entry: object) -> str:
    """One ``allowed_hosts`` entry, lower-cased; raise ``ValueError`` if it is not a host.

    An entry is a host name (ASCII letters, digits, ``.``, ``-``, ``_``, starting and ending
    with a letter or digit), an IPv4 literal, or an IPv6 literal with or without brackets and
    without a zone identifier. It carries no port.
    """
    if isinstance(entry, str) and "%" not in entry:
        if entry.startswith("[") and entry.endswith("]"):
            try:
                ipaddress.IPv6Address(entry[1:-1])
            except ValueError:
                pass
            else:
                return entry.lower()
        else:
            try:
                ipaddress.ip_address(entry)
            except ValueError:
                if _HOST_NAME.fullmatch(entry):
                    return entry.lower()
            else:
                return entry.lower()
    raise ValueError(
        f"allowed_hosts entry {entry!r} is not a host name or an IP literal "
        "(no port, wildcard, space, slash or zone identifier)"
    )


def _checked_allowed_hosts(entries: object) -> list[str]:
    """``allowed_hosts`` as a list of valid, lower-cased entries; raise ``ValueError`` otherwise.

    ``Settings`` runs it at construction. ``serve()`` runs it again, because a value assigned
    to the field afterwards is not validated by pydantic.
    """
    if not isinstance(entries, (list, tuple)):
        raise ValueError(f"allowed_hosts must be a list of host names, not {entries!r}")
    return [_allowed_host_entry(entry) for entry in entries]


# ASCII only: without the flag, ignoring case lets U+017F (long s) stand for the "s" of https.
_ORIGIN = re.compile(
    r"(https?)://(\[[^\]]*\]|[^:\[\]]+)(?::([0-9]{1,5}))?", re.IGNORECASE | re.ASCII
)
_DEFAULT_PORTS = {"http": 80, "https": 443}


class _Origin(NamedTuple):
    """An origin as the ``Origin`` check compares it.

    ``host`` is a lower-case name (or IPv4 literal) or an IPv6 address; ``port`` is the
    scheme's default when the text names none.
    """

    scheme: str
    host: str | ipaddress.IPv6Address
    port: int


def _parse_origin(text: object) -> _Origin | None:
    """Read ``scheme://host`` or ``scheme://host:port``; ``None`` for anything else.

    The scheme is ``http`` or ``https`` in any case. The host is a name or IPv4 literal (the
    characters an ``allowed_hosts`` name may hold) or a bracketed IPv6 literal without a zone
    identifier. The port is 1 to 5 digits naming a number from 1 to 65535. A path (a
    trailing ``/`` included), a query, a fragment, userinfo, white space and ``null`` do not
    match. Both an ``allowed_origins`` entry and a request's ``Origin`` header are read this
    way.
    """
    if not isinstance(text, str):
        return None
    match = _ORIGIN.fullmatch(text)
    if match is None:
        return None
    scheme, host, port = match[1].lower(), match[2], match[3]
    key: str | ipaddress.IPv6Address
    if host.startswith("["):
        if "%" in host:
            return None
        try:
            key = ipaddress.IPv6Address(host[1:-1])
        except ValueError:
            return None
    elif _HOST_NAME.fullmatch(host):
        key = host.lower()
    else:
        return None
    number = int(port) if port is not None else _DEFAULT_PORTS[scheme]
    if not 1 <= number <= 65535:
        return None
    return _Origin(scheme, key, number)


def _origin_text(origin: _Origin) -> str:
    """An origin in its normal form.

    Lower case, an IPv6 host in its compressed spelling, and no port when it is the scheme's
    default.
    """
    host = origin.host if isinstance(origin.host, str) else f"[{origin.host.compressed}]"
    default_port = origin.port == _DEFAULT_PORTS[origin.scheme]
    return f"{origin.scheme}://{host}" + ("" if default_port else f":{origin.port}")


def _allowed_origin_entry(entry: object) -> str:
    """One ``allowed_origins`` entry in its normal form; raise ``ValueError`` if it is not one.

    An entry is ``http://host[:port]`` or ``https://host[:port]`` with a port from 1 to 65535.
    """
    origin = _parse_origin(entry)
    if origin is None:
        raise ValueError(
            f"allowed_origins entry {entry!r} is not an origin: write scheme://host[:port] "
            "with http or https (no path, trailing slash, wildcard, space or null)"
        )
    return _origin_text(origin)


def _checked_allowed_origins(entries: object) -> list[str]:
    """``allowed_origins`` as valid entries in normal form; raise ``ValueError`` otherwise.

    ``Settings`` runs it at construction. ``serve()`` runs it again, because a value assigned
    to the field afterwards is not validated by pydantic.
    """
    if not isinstance(entries, (list, tuple)):
        raise ValueError(f"allowed_origins must be a list of origins, not {entries!r}")
    return [_allowed_origin_entry(entry) for entry in entries]


class Settings(BaseSettings):
    """12-factor configuration for `cantus.serve(...)`.

    Each field maps to an environment variable named
    ``CANTUS_SERVE_<UPPER_FIELD>`` (pydantic-settings handles the prefix
    + uppercase conversion). String env values are coerced into the
    declared field type by pydantic's standard validation pipeline.
    """

    model_config = SettingsConfigDict(env_prefix="CANTUS_SERVE_")

    host: str = "127.0.0.1"
    port: int = 8765
    dashboard: bool = True
    # v0.4.8 cantus-runtime-introspection-api: read-only /introspection endpoint
    # group, gated and auth-gated independently of the dashboard.
    introspection: bool = True
    # When auth_mode is NONE this flag — like dashboard_requires_auth — has no
    # effect: there is no authentication to apply, so the /introspection
    # endpoints stay reachable without credentials and cantus.serve() emits a
    # startup UserWarning at build time. The flag only gates the surface when
    # auth_mode is bearer or api-key.
    introspection_requires_auth: bool = True
    # Epic 0002 (T-0040): with auth_mode bearer or api-key the three documentation routes
    # (and the Swagger OAuth2 redirect route) need the credential. None or "" switches a
    # route off. serve() refuses a value under /channels/ or with a path parameter.
    docs_url: str | None = "/docs"
    openapi_url: str | None = "/openapi.json"
    redoc_url: str | None = "/redoc"

    # v0.4.1 cantus-serve-security: opt-in auth gate.
    auth_mode: AuthMode = AuthMode.NONE
    api_key: SecretStr | None = None
    bearer_token: SecretStr | None = None
    dashboard_requires_auth: bool = True
    # Epic 0002 (T-0037): the operator's explicit opt-out that lets remote
    # requests (other machines, tunnels, proxies) through with auth_mode none,
    # and lets serve() build an app for a non-loopback host without auth.
    allow_unauthenticated_remote: bool = False
    # Epic 0002 (T-0038): names (host names or IP literals, no port) a request may give in its
    # Host header besides localhost and loopback IP literals. Which requests meet the check is
    # decided in cantus.serve._guard: local ones, and remote ones that did not arrive on a
    # remote IP address and are not exempt.
    allowed_hosts: list[str] = []

    @field_validator("allowed_hosts")
    @classmethod
    def _check_allowed_hosts(cls, entries: list[str]) -> list[str]:
        """Reject entries that are not host names or IP literals; lower-case the rest."""
        return _checked_allowed_hosts(entries)

    # Epic 0002 (T-0039): origins (scheme://host[:port]) a browser page may send requests
    # from, besides the server's own origins. Which requests meet the check is decided in
    # cantus.serve._guard. It adds no CORS headers.
    allowed_origins: list[str] = []

    @field_validator("allowed_origins")
    @classmethod
    def _check_allowed_origins(cls, entries: list[str]) -> list[str]:
        """Reject entries that are not origins; store the rest in their normal form."""
        return _checked_allowed_origins(entries)

    # v0.4.5 cantus-channel-gateway-webhook: per-platform channel secrets.
    channel_line_secret: SecretStr | None = None
    channel_line_access_token: SecretStr | None = None
    channel_telegram_secret_token: SecretStr | None = None
    channel_telegram_bot_token: SecretStr | None = None

    # v0.4.6 cantus-channel-gateway-realtime: Discord bot + Ed25519 public
    # key are SecretStr; application_id is a publicly-visible identifier
    # (shows up in OAuth invite URLs) and stays plain str.
    channel_discord_bot_token: SecretStr | None = None
    channel_discord_public_key: SecretStr | None = None
    channel_discord_application_id: str | None = None

    # v0.4.7 cantus-channel-gateway-pubsub: Google Chat over Pub/Sub.
    # All three are plain str (NOT SecretStr): the credentials_path is a
    # filesystem location pointer (the JSON file's contents are sensitive,
    # but the path itself is not), and the subscription path and space ID
    # are publicly-assigned Google identifiers.
    channel_google_chat_credentials_path: str | None = None
    channel_google_chat_subscription: str | None = None
    channel_google_chat_space: str | None = None


__all__ = ["AuthMode", "Settings"]
