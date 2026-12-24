"""`load_chat_model` — factory that dispatches a provider spec to an adapter.

The factory parses `"<provider>/<model_id>"` and lazy-imports the matching
adapter module so users who only need one provider don't pay the import
cost of the others (and so missing optional extras surface as actionable
`ImportError` messages instead of import-time crashes).

cantus ships eight providers — `openai`, `anthropic`, `google`, `groq`,
`nvidia`, `ollama`, `mlx`, and `omlx`. NVIDIA NIM, the local Ollama daemon, and
the local omlx / mlx-omni-server are all OpenAI-compatible at the wire layer
(subclasses of `OpenAIChatModel`), so their missing-extras hints point at
`cantus-agent[openai]`. There is no `cantus-agent[nvidia]` extra; `cantus-agent[ollama]`
and `cantus-agent[omlx]` exist only as aliases of the same dependency set. The
`mlx` adapter runs mlx-lm in-process on Apple Silicon and has its own
`cantus-agent[mlx]` extra.
"""

from __future__ import annotations

import importlib
from typing import Any

from cantus._install_hint import install_command
from cantus.model.chat import ChatModel


_REGISTRY: dict[str, tuple[str, str]] = {
    "openai": ("cantus.model.providers.openai", "OpenAIChatModel"),
    "anthropic": ("cantus.model.providers.anthropic", "AnthropicChatModel"),
    "google": ("cantus.model.providers.google", "GoogleChatModel"),
    "groq": ("cantus.model.providers.groq", "GroqChatModel"),
    "nvidia": ("cantus.model.providers.nvidia", "NvidiaChatModel"),
    "ollama": ("cantus.model.providers.ollama", "OllamaChatModel"),
    "mlx": ("cantus.model.providers.mlx", "MLXChatModel"),
    "omlx": ("cantus.model.providers.omlx", "OmlxChatModel"),
}

# NVIDIA's adapter runs on the openai SDK (NIM exposes an OpenAI-compatible
# endpoint), so its missing-extras hint must point at the openai extras group:
# there is no `cantus-agent[nvidia]`. Ollama and omlx point there too (the
# local Ollama daemon and the local omlx / mlx-omni-server both expose
# OpenAI-compatible endpoints), though their own extras exist as aliases of
# it. Keeping the map explicit makes the special cases auditable. The `mlx`
# adapter is in-process (mlx-lm on Apple Silicon), not OpenAI-compatible, so it
# carries its own `cantus-agent[mlx]` extras closure rather than aliasing
# `openai`.
_EXTRAS_HINT: dict[str, str] = {
    "openai": "openai",
    "anthropic": "anthropic",
    "google": "google",
    "groq": "groq",
    "nvidia": "openai",
    "ollama": "openai",
    "mlx": "mlx",
    "omlx": "openai",
}


def load_chat_model(spec: str, **kwargs: Any) -> ChatModel:
    """Construct a `ChatModel` from a provider/model_id spec string.

    Args:
        spec: ``"<provider>/<model_id>"``, e.g. ``"anthropic/claude-sonnet-4-6"``.
            Supported providers: {supported_providers}.
        **kwargs: forwarded to the adapter constructor (``api_key``,
            ``base_url``, etc.).

    Raises:
        ValueError: if `spec` is malformed or the provider prefix is
            unsupported.
        ImportError: for ``ollama``, ``omlx`` and ``mlx``, if the optional
            dependency is not installed; the message contains the exact
            installation hint ``pip install "cantus-agent[<extras-group>]"``.
            The other providers import their SDK on the first call, which
            then raises Python's own import error, without that hint.
    """
    provider, model_id = _parse_spec(spec)

    if provider not in _REGISTRY:
        supported = ", ".join(sorted(_REGISTRY))
        raise ValueError(
            f"unsupported provider {provider!r}; supported providers: {supported}"
        )

    module_path, class_name = _REGISTRY[provider]
    extras_group = _EXTRAS_HINT[provider]
    try:
        module = importlib.import_module(module_path)
    except ImportError as exc:
        raise ImportError(
            f"adapter for provider {provider!r} requires its optional extras. "
            f"Run: {install_command(extras_group)}"
        ) from exc

    adapter_cls = getattr(module, class_name)
    instance: ChatModel = adapter_cls(model_id=model_id, **kwargs)
    return instance


assert load_chat_model.__doc__ is not None
load_chat_model.__doc__ = load_chat_model.__doc__.format(
    supported_providers=", ".join(sorted(_REGISTRY))
)


def _parse_spec(spec: str) -> tuple[str, str]:
    if "/" not in spec:
        raise ValueError(
            f"spec {spec!r} must be of the form 'provider/model_id' "
            f"(e.g. 'openai/gpt-4o-mini')"
        )
    provider, model_id = spec.split("/", 1)
    if not provider or not model_id:
        raise ValueError(
            f"spec {spec!r} must have a non-empty provider and model_id"
        )
    return provider, model_id
