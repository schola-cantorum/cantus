"""cantus CLI entry point.

`main(argv)` does the work and returns the exit status. The `cantus` console
script (`pyproject.toml [project.scripts]`) and `cantus.__main__` both run
`_command()`, which calls `main()` and then ends the process, so that
`cantus serve ...` and `python -m cantus serve ...` behave identically.

The serve subcommand is a thin wrapper around `cantus.serve(...)` —
argparse parses CLI args, the helpers below resolve them into a `Settings`
instance plus a `Registry` (and optional channel list), and finally
`uvicorn.run(app, host=settings.host, port=settings.port)` runs the server.
The wrapper deliberately leaves `KeyboardInterrupt` uncaught so uvicorn's
own SIGINT handler can drive graceful shutdown with exit code 0.
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import ipaddress
import logging
import os
import re
import signal
import sys
import textwrap
import threading
import time
import warnings
from collections.abc import Iterator
from contextlib import contextmanager
from types import ModuleType
from typing import TYPE_CHECKING, Any, NoReturn

from pydantic import ValidationError

from cantus._install_hint import install_command
from cantus.core.registry import Registry

if TYPE_CHECKING:
    from pydantic_settings import SettingsError

    from cantus.config import Settings

# `cantus.cli` imports nothing from the serve extra (pydantic-settings, FastAPI, uvicorn), so
# `cantus tui` and every `--help` work in an install without it; the serve path imports them
# inside the functions that need them, after `_cmd_serve` has checked they are there.

# The `--auth-mode` values; each is the value of a `cantus.config.AuthMode` member.
_AUTH_MODE_CLI_VALUES: tuple[str, ...] = ("none", "bearer", "api-key")

# The modules `cantus serve` needs; `_cmd_serve` checks them before anything else.
_SERVE_EXTRA_MODULES: tuple[str, ...] = ("uvicorn", "fastapi", "pydantic_settings")


class _KeepCommandsWhole(argparse.HelpFormatter):
    """Help formatter that wraps the description at spaces only, never inside a word.

    argparse's default also wraps at hyphens, which splits ``cantus-agent`` across two lines
    of a narrow terminal. Words stay whole; a narrow terminal can still put ``pip install``
    and the requirement on separate lines.
    """

    def _fill_text(self, text: str, width: int, indent: str) -> str:
        text = " ".join(text.split())
        return textwrap.fill(
            text,
            width,
            initial_indent=indent,
            subsequent_indent=indent,
            break_on_hyphens=False,
            break_long_words=False,
        )


class RegistryImportError(Exception):
    """Raised when `--registry-import` cannot be resolved to a Registry instance."""


def _poll_interval(text: str) -> float:
    """The value of ``--poll-interval``. argparse shows the message of an ``ArgumentTypeError`` only."""
    from cantus.tui import _INTERVAL_RULE, _check_interval

    try:
        seconds = float(text)
        _check_interval(seconds)
    except ValueError:
        raise argparse.ArgumentTypeError(_INTERVAL_RULE) from None
    return seconds


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cantus",
        description="cantus — polyphonic LLM agent harness CLI.",
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    serve_parser = subparsers.add_parser(
        "serve",
        help="Start a FastAPI server exposing a cantus Registry over HTTP.",
        description=(
            "Start a FastAPI server exposing a cantus Registry over HTTP. "
            "Wraps cantus.serve(registry, ...) + uvicorn.run."
        ),
    )
    serve_parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Bind host (default: CANTUS_SERVE_HOST env or 127.0.0.1).",
    )
    serve_parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Bind port (default: CANTUS_SERVE_PORT env or 8765).",
    )
    serve_parser.add_argument(
        "--registry-import",
        type=str,
        required=True,
        metavar="DOTTED_PATH",
        help=(
            "Dotted import path of the Registry instance, "
            "format `module.dotted.path:variable_name`."
        ),
    )
    serve_parser.add_argument(
        "--auth-mode",
        type=str,
        choices=list(_AUTH_MODE_CLI_VALUES),
        default=None,
        help=(
            "Authentication mode (default: CANTUS_SERVE_AUTH_MODE env or none). "
            "`bearer` requires CANTUS_SERVE_BEARER_TOKEN; "
            "`api-key` requires CANTUS_SERVE_API_KEY."
        ),
    )
    dashboard_group = serve_parser.add_mutually_exclusive_group()
    dashboard_group.add_argument(
        "--dashboard",
        dest="dashboard",
        action="store_const",
        const=True,
        default=None,
        help="Force dashboard endpoints on (overrides CANTUS_SERVE_DASHBOARD).",
    )
    dashboard_group.add_argument(
        "--no-dashboard",
        dest="dashboard",
        action="store_const",
        const=False,
        help="Force dashboard endpoints off (overrides CANTUS_SERVE_DASHBOARD).",
    )
    serve_parser.add_argument(
        "--allow-unauthenticated-remote",
        dest="allow_unauthenticated_remote",
        action="store_const",
        const=True,
        default=None,
        help=(
            "Let requests from other machines, tunnels and proxies run Tools without "
            "authentication when auth-mode is none (same as "
            "CANTUS_SERVE_ALLOW_UNAUTHENTICATED_REMOTE=true). Prefer --auth-mode."
        ),
    )
    serve_parser.add_argument(
        "--channels",
        nargs="+",
        default=None,
        metavar="DOTTED_PATH",
        help=(
            "One or more channel dotted import paths "
            "(format `module.dotted.path:variable_name`)."
        ),
    )
    serve_parser.set_defaults(func=_cmd_serve)

    tui_parser = subparsers.add_parser(
        "tui",
        help="Launch the terminal dashboard client for a running cantus serve.",
        formatter_class=_KeepCommandsWhole,
        description=(
            "Launch a standalone terminal dashboard that connects over HTTP to "
            "a running `cantus serve` instance and polls its read-only "
            "/introspection + /health endpoints. "
            f"Requires the tui extra: {install_command('tui')}."
        ),
    )
    tui_parser.add_argument(
        "--url",
        type=str,
        default="http://127.0.0.1:8765",
        help="Base URL of the running cantus serve instance "
        "(default: http://127.0.0.1:8765).",
    )
    tui_parser.add_argument(
        "--auth-mode",
        type=str,
        choices=list(_AUTH_MODE_CLI_VALUES),
        default="none",
        help=(
            "Authentication mode (default: none). `bearer` reads "
            "CANTUS_SERVE_BEARER_TOKEN; `api-key` reads CANTUS_SERVE_API_KEY."
        ),
    )
    tui_parser.add_argument(
        "--poll-interval",
        type=_poll_interval,
        default=2.0,
        help="Seconds between automatic refresh ticks, at least 0.01 (default: 2.0).",
    )
    tui_parser.add_argument(
        "--allow-token-over-http",
        action="store_true",
        help=(
            "Not needed for a server on this computer. Sends the bearer token or API key over http:// to another "
            "computer, where whoever is on the way, a proxy included, can read it."
        ),
    )
    tui_parser.set_defaults(func=_cmd_tui)
    return parser


def _format_attribute_error(module: ModuleType, attr_name: str, spec: str) -> str:
    """Build a candidate-listing message for a getattr failure on `module`.

    Lists public (non-underscore-prefixed) attribute names sorted alphabetically
    and capped at 10 entries; longer lists are truncated with the literal
    suffix `(truncated)`. Modules with zero public attributes report
    `; available: (none)`. Pure function — input fully determines output.
    """
    public_names = sorted(name for name in dir(module) if not name.startswith("_"))
    if not public_names:
        candidates = "(none)"
    elif len(public_names) > 10:
        candidates = ", ".join(public_names[:10]) + " (truncated)"
    else:
        candidates = ", ".join(public_names)
    return (
        f"module {module.__name__!r} has no attribute {attr_name!r} "
        f"(spec {spec!r}); available: {candidates}"
    )


def _resolve_registry_import(spec: str) -> Registry:
    module_name, _, attr_name = spec.partition(":")
    if not module_name or not attr_name:
        raise RegistryImportError(
            f"expected `module.dotted.path:variable_name`, got {spec!r}"
        )
    if not attr_name.isidentifier():
        raise RegistryImportError(
            f"attr_name {attr_name!r} is not a valid Python identifier "
            f"(spec {spec!r})"
        )
    from pydantic_settings import SettingsError

    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        raise RegistryImportError(str(exc)) from exc
    except (ValidationError, SettingsError) as exc:  # Settings() built while the module imports
        raise RegistryImportError(_settings_error_text(exc)) from exc
    try:
        obj = getattr(module, attr_name)
    except AttributeError as exc:
        raise RegistryImportError(
            _format_attribute_error(module, attr_name, spec)
        ) from exc
    if not isinstance(obj, Registry):
        raise RegistryImportError(
            f"{spec!r} resolved to {type(obj).__name__}, expected Registry"
        )
    return obj


def _resolve_channels_import(specs: list[str]) -> list[Any]:
    """Resolve one or more dotted-import channel specs into channel objects.

    Each resolved attribute SHALL satisfy the `cantus.serve.channel.Channel`
    Protocol (`@runtime_checkable`); non-conforming values raise
    `RegistryImportError` at startup rather than crashing later. `Channel`
    is imported lazily so that `import cantus.cli` does not transitively
    pull `cantus.serve.channel` into sys.modules.
    """
    from pydantic_settings import SettingsError

    from cantus.serve.channel import Channel

    channels = []
    for spec in specs:
        module_name, _, attr_name = spec.partition(":")
        if not module_name or not attr_name:
            raise RegistryImportError(
                f"expected `module.dotted.path:variable_name`, got {spec!r}"
            )
        if not attr_name.isidentifier():
            raise RegistryImportError(
                f"attr_name {attr_name!r} is not a valid Python identifier "
                f"(spec {spec!r})"
            )
        try:
            module = importlib.import_module(module_name)
        except ImportError as exc:
            raise RegistryImportError(
                f"cannot import channel from {spec!r}: {exc}"
            ) from exc
        except (ValidationError, SettingsError) as exc:  # Settings() built while the module imports
            raise RegistryImportError(
                f"cannot import channel from {spec!r}: {_settings_error_text(exc)}"
            ) from exc
        try:
            obj = getattr(module, attr_name)
        except AttributeError as exc:
            raise RegistryImportError(
                _format_attribute_error(module, attr_name, spec)
            ) from exc
        if not isinstance(obj, Channel):
            raise RegistryImportError(
                f"channel {spec!r} resolved to {type(obj).__name__}, "
                f"expected cantus.serve.channel.Channel-compatible object"
            )
        channels.append(obj)
    return channels


def _apply_override(
    settings: Settings,
    args: argparse.Namespace,
    settings_attr: str,
    cli_attr: str,
) -> None:
    """Apply a CLI override to `settings` only when the user supplied a value.

    argparse defaults are all `None`; this preserves the precedence
    CLI > env > Settings field default (see spec Requirement
    "Settings override precedence is CLI args, then env vars, then Settings
    defaults").
    """
    value = getattr(args, cli_attr)
    if value is not None:
        setattr(settings, settings_attr, value)


def _unspecified_bind_hint(host: str, port: int, allowed_hosts: list[str]) -> str | None:
    """The line telling the operator which URL to open when ``host`` is the unspecified address.

    That is ``0.0.0.0`` or ``::`` in any spelling ``ipaddress`` reads. uvicorn prints the bind
    address, and the Host check refuses it (T-0038, R2-F16). None for any other host (a name,
    ``0``, an IPv4-mapped literal), and when the operator listed the address in
    ``allowed_hosts``.
    """
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return None
    if not address.is_unspecified or getattr(address, "ipv4_mapped", None) is not None:
        return None
    if any(_same_address(entry, address) for entry in allowed_hosts):
        return None
    loopback, printed = ("127.0.0.1", host) if address.version == 4 else ("[::1]", f"[{host}]")
    return (
        f"cantus serve: on this machine, open http://{loopback}:{port} "
        f"(http://{printed}:{port} is refused: Host not allowed)\n"
    )


def _same_address(entry: str, address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """Whether an ``allowed_hosts`` entry is the IP literal ``address``, brackets allowed."""
    try:
        return ipaddress.ip_address(entry.removeprefix("[").removesuffix("]")) == address
    except ValueError:
        return False


_JSON_LIST_HINT = (
    "A list variable takes a JSON list, for example "
    "CANTUS_SERVE_ALLOWED_HOSTS='[\"dev.local\"]'."
)


def _settings_error_text(exc: ValidationError | SettingsError) -> str:
    """``invalid settings: ...`` for an error ``Settings()`` raised.

    A ``SettingsError`` is what pydantic-settings raises when a variable for a list or other
    structured field is not JSON; its message names the field but not the cure, so one
    sentence is added to every such error.
    """
    from pydantic_settings import SettingsError

    if isinstance(exc, SettingsError):
        return f"invalid settings: {exc}. {_JSON_LIST_HINT}"
    return f"invalid settings: {exc}"


class _DropMessage(logging.Filter):
    """Logging filter that drops the records whose message is exactly ``text``."""

    def __init__(self, text: str) -> None:
        """Remember the message to drop."""
        super().__init__()
        self._text = text

    def filter(self, record: logging.LogRecord) -> bool:
        """Keep every record except the one carrying the remembered message."""
        return record.getMessage() != self._text


def _cmd_serve(args: argparse.Namespace) -> int:
    # Look for the modules without importing them: FastAPI's own imports can fail or warn, and
    # an error in the registry module should show first.
    if any(importlib.util.find_spec(name) is None for name in _SERVE_EXTRA_MODULES):
        print(
            "cantus serve: error: the serve extra is not installed. "
            f"Run: {install_command('serve')}",
            file=sys.stderr,
        )
        return 1

    import uvicorn
    from pydantic_settings import SettingsError

    from cantus.config import AuthMode, Settings

    try:
        registry = _resolve_registry_import(args.registry_import)
    except RegistryImportError as exc:
        print(
            f"cantus serve: error: cannot import registry from "
            f"{args.registry_import!r}: {exc}",
            file=sys.stderr,
        )
        return 1

    if args.channels is not None:
        try:
            channels = _resolve_channels_import(args.channels)
        except RegistryImportError as exc:
            print(f"cantus serve: error: {exc}", file=sys.stderr)
            return 1
    else:
        channels = None

    try:
        settings = Settings()
    except (ValidationError, SettingsError) as exc:
        print(f"cantus serve: error: {_settings_error_text(exc)}", file=sys.stderr)
        return 1
    _apply_override(settings, args, "host", "host")
    _apply_override(settings, args, "allow_unauthenticated_remote", "allow_unauthenticated_remote")
    _apply_override(settings, args, "port", "port")
    _apply_override(settings, args, "dashboard", "dashboard")
    if args.auth_mode is not None:
        settings.auth_mode = AuthMode(args.auth_mode)

    # An installed FastAPI that cannot be imported shows its own error here; the import gate of
    # `cantus.serve` would call it missing.
    import fastapi  # noqa: F401

    from cantus.serve import serve as _build_app

    from cantus.serve._outbound import http_client
    from cantus.serve.app import OPT_OUT_WARNING, _DocumentationRoutesError

    # Only to see whether it can be built: the application builds its own when it starts. An error
    # there ends in uvicorn's traceback; here it is one line, before any warning.
    try:
        http_client()
    except RuntimeError as exc:
        print(f"cantus serve: error: {exc}", file=sys.stderr)
        return 1

    # serve() warns and logs the opt-out. Both are silenced here and the CLI prints the text
    # itself below, once, so it reaches stderr whatever the registry module did to logging.
    serve_logger = logging.getLogger("cantus.serve")
    drop_opt_out = _DropMessage(OPT_OUT_WARNING)
    serve_logger.addFilter(drop_opt_out)
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=re.escape(OPT_OUT_WARNING))
            app = _build_app(registry, channels=channels, settings=settings)
    except (ValueError, _DocumentationRoutesError) as exc:
        print(f"cantus serve: error: {exc}", file=sys.stderr)
        return 1
    finally:
        serve_logger.removeFilter(drop_opt_out)

    if settings.auth_mode == AuthMode.NONE and settings.allow_unauthenticated_remote:
        text = OPT_OUT_WARNING.removeprefix("cantus.serve: ")
        sys.stderr.write(f"cantus serve: WARNING: {text}\n")

    if settings.auth_mode == AuthMode.NONE and settings.dashboard is True:
        sys.stderr.write(
            "cantus serve: WARNING: auth-mode=none AND dashboard=on — "
            "server is unauthenticated and exposes dashboard endpoints. "
            "Set --auth-mode (bearer|api-key) or "
            "CANTUS_SERVE_DASHBOARD=false for production deployment.\n"
        )

    hint = _unspecified_bind_hint(settings.host, settings.port, settings.allowed_hosts)
    if hint is not None:
        sys.stderr.write(hint)

    uvicorn.run(app, host=settings.host, port=settings.port)
    return 0


def _cmd_tui(args: argparse.Namespace) -> int:
    try:
        import textual  # noqa: F401  -- probe the cantus-agent[tui] extra
    except ModuleNotFoundError as exc:
        if exc.name != "textual":  # installed but broken: show its own error
            raise
        print(
            "cantus tui: error: the tui extra is not installed. "
            f"Run: {install_command('tui')}",
            file=sys.stderr,
        )
        return 1

    from cantus.tui import _run_to_the_end

    # This blocks in the Textual event loop until the user quits; it leaves
    # KeyboardInterrupt uncaught so Textual can drive its own clean teardown.
    return _run_to_the_end(
        args.url,
        auth_mode=args.auth_mode,
        poll_interval=args.poll_interval,
        allow_token_over_http=args.allow_token_over_http,
    )


def main(argv: list[str] | None = None) -> int:
    """What the `cantus` command does, also for a program that calls it; it never ends the process.

    After ``tui``, TLS can still be worked on in a daemon thread for a moment. A program that ends
    just then can in rare cases crash.

    Returns the int exit code; raises `SystemExit` only when argparse
    decides to (unknown args, missing required, bad enum value → exit 2).
    Internal cantus errors map to exit 1; normal shutdown returns 0.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)
    # argparse stores the handler untyped; pin the int so strict mypy
    # (no-any-return) sees the declared exit-code contract.
    exit_code: int = args.func(args)
    return exit_code


# How long the end of `cantus tui` waits for TLS work, for all of it together. What is left of a
# usual key exchange when `main()` returns ends within it; the costliest one takes about a second.
_LAST_WAIT = 0.1

# How long it then waits for threads that Python would wait for, such as one that saves a screenshot.
_OTHER_WAIT = 5.0


@contextmanager
def _no_interrupt() -> Iterator[bool]:
    """Ignore Ctrl+C; gives whether it had an effect before. Only the main thread can, and only it is interrupted."""
    if threading.current_thread() is not threading.main_thread():
        yield False
        return
    before = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield before is not signal.SIG_IGN
    finally:  # None: a handler that Python did not set and cannot put back
        signal.signal(signal.SIGINT, signal.SIG_DFL if before is None else before)


def _end_if_tls_is_at_work(status: int, exc: BaseException | None = None) -> None:
    """End the process if a TLS thread of the TUI goes on after a last wait, in which Ctrl+C is ignored.

    ``is_alive()`` is not asked: before Python 3.13 it can be wrong once a ``join`` was interrupted.
    """

    def at_work() -> list[threading.Thread]:
        named = [thread for thread in threading.enumerate() if thread.name == "cantus-tui-tls"]
        return [thread for thread in named if thread.ident is not None]  # None: it never started

    with _no_interrupt() as had_effect:
        until = time.monotonic() + _LAST_WAIT
        for thread in at_work():
            thread.join(max(0.0, until - time.monotonic()))
        if at_work():
            if had_effect:
                # What follows can take long, when nobody reads the output: now Ctrl+C ends the process.
                signal.signal(signal.SIGINT, signal.SIG_DFL)
            _end_at_once(status, exc)


def _end_at_once(status: int, exc: BaseException | None) -> NoReturn:
    """End the process with the status Python would give, but without its clean-up: no ``atexit`` function runs.

    ``exc`` is printed first; for a ``KeyboardInterrupt`` the process ends with the status of one.
    """
    if exc is not None:
        try:
            sys.excepthook(type(exc), exc, exc.__traceback__)
        except Exception:
            sys.__excepthook__(type(exc), exc, exc.__traceback__)
    main_thread, here = threading.main_thread(), threading.current_thread()
    until = time.monotonic() + _OTHER_WAIT
    for thread in threading.enumerate():
        if not thread.daemon and thread.ident is not None and thread not in (main_thread, here):
            thread.join(max(0.0, until - time.monotonic()))
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream is not None and not getattr(stream, "closed", False):
                stream.flush()
        except Exception:
            status = 120
    if isinstance(exc, KeyboardInterrupt):
        status = 130
        if sys.platform == "win32":
            status = -1073741510  # STATUS_CONTROL_C_EXIT
        elif here is main_thread:
            signal.signal(signal.SIGINT, signal.SIG_DFL)
            os.kill(os.getpid(), signal.SIGINT)
    os._exit(status)


def _command() -> NoReturn:
    """The `cantus` command: `main()`, and then the end of the process.

    When OpenSSL is still at work in a TLS thread of `cantus tui`, Python's clean-up must not run
    beside it: there the program was seen to crash (T-0080). So the command waits a moment, and if the
    thread goes on it ends the process without that clean-up. A program that calls `main()` is not
    ended. The name has to stay: the scripts of installed versions import it.
    """
    if [word for word in sys.argv[1:] if word != "--"][:1] != ["tui"]:
        sys.exit(main())
    try:
        status = main()
    except SystemExit:  # a wrong option: nothing has run
        raise
    except BaseException as exc:
        _end_if_tls_is_at_work(1, exc)  # it is not swallowed (ADR-0002): the process ends with it
        raise
    _end_if_tls_is_at_work(status)
    sys.exit(status)
