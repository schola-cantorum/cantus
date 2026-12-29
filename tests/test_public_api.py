"""Verify the public import surface of cantus v0.3.0."""

import pytest

from tests.version_form import is_release_or_dev


# --- Tool and core entries (top-level) ---------------------------------


def test_tool_decorator_importable():
    from cantus import debug, tool

    assert callable(tool)
    assert callable(debug)


def test_register_tool_importable():
    from cantus import register_tool

    assert callable(register_tool)


def test_class_first_base_classes_importable():
    """Only Tool and Memory are top-level; Analyzer/Validator moved to cantus.hooks."""
    from cantus import Memory, Tool

    for cls in (Tool, Memory):
        assert isinstance(cls, type)


def test_runtime_types_importable():
    from cantus import (
        Action,
        Agent,
        CallToolAction,
        EventStream,
        FinalAnswerAction,
        Inspector,
        MaxIterationsObservation,
        Observation,
        Result,
        ToolErrorObservation,
        ToolObservation,
        ValidationErrorObservation,
    )

    assert all(
        isinstance(t, type)
        for t in (
            Action,
            Observation,
            EventStream,
            Agent,
            Inspector,
            Result,
            CallToolAction,
            FinalAnswerAction,
            ToolObservation,
            ToolErrorObservation,
            ValidationErrorObservation,
            MaxIterationsObservation,
        )
    )


def test_loader_callable():
    from cantus import load_gemma, mount_drive_and_load

    assert callable(mount_drive_and_load)
    assert callable(load_gemma)


def test_public_mount_drive_and_load_accepts_drive_root(tmp_path):
    from cantus import mount_drive_and_load
    from cantus.model.loader import ModelNotFoundError

    with pytest.raises(ModelNotFoundError):
        mount_drive_and_load(
            variant="E4B",
            drive_root=str(tmp_path),
            allow_hub_fallback=False,
        )


def test_public_load_gemma_accepts_drive_root(tmp_path):
    from cantus import load_gemma
    from cantus.model.loader import ModelNotFoundError

    with pytest.raises(ModelNotFoundError):
        load_gemma(
            variant="E4B",
            drive_root=str(tmp_path),
            allow_hub_fallback=False,
        )


# --- v0.3.0: removed top-level imports ----------------------------------


def test_workflow_removed_from_top_level():
    with pytest.raises(ImportError):
        from cantus import Workflow  # noqa: F401


def test_workflow_decorator_removed_from_top_level():
    with pytest.raises(ImportError):
        from cantus import workflow  # noqa: F401


def test_register_workflow_removed_from_top_level():
    with pytest.raises(ImportError):
        from cantus import register_workflow  # noqa: F401


def test_analyzer_decorator_no_longer_top_level():
    """v0.3.0: @analyzer moved to cantus.hooks; top-level import SHALL fail."""
    with pytest.raises(ImportError):
        from cantus import analyzer  # noqa: F401


def test_validator_decorator_no_longer_top_level():
    with pytest.raises(ImportError):
        from cantus import validator  # noqa: F401


def test_Analyzer_class_no_longer_top_level():
    with pytest.raises(ImportError):
        from cantus import Analyzer  # noqa: F401


def test_Validator_class_no_longer_top_level():
    with pytest.raises(ImportError):
        from cantus import Validator  # noqa: F401


def test_register_analyzer_no_longer_top_level():
    with pytest.raises(ImportError):
        from cantus import register_analyzer  # noqa: F401


def test_register_validator_no_longer_top_level():
    with pytest.raises(ImportError):
        from cantus import register_validator  # noqa: F401


def test_workflow_protocol_module_removed():
    """v0.3.0: cantus.protocols.workflow file SHALL be hard-removed."""
    with pytest.raises(ImportError):
        import cantus.protocols.workflow  # noqa: F401


# --- v0.3.0: new submodule surface --------------------------------------


def test_cantus_hooks_importable():
    from cantus.hooks import (  # noqa: F401
        Analyzer,
        Result,
        Validator,
        analyzer,
        validator,
    )


def test_cantus_workflows_importable():
    from cantus.workflows import (  # noqa: F401
        EvaluatorOptimizer,
        OrchestratorWorker,
        Parallel,
        PromptChain,
        Router,
    )


# --- Memory (unchanged) -------------------------------------------------


def test_memory_has_no_decorator_entry():
    """Memory is class-only — `from cantus import memory` must fail."""
    with pytest.raises(ImportError):
        from cantus import memory  # noqa: F401


def test_memory_has_no_function_pass_entry():
    with pytest.raises(ImportError):
        from cantus import register_memory  # noqa: F401


# --- v0.3.1: new public surface -----------------------------------------


def test_v031_memory_implementations_importable():
    from cantus import AutoMemory, MarkdownMemory
    from cantus.protocols.memory import AutoMemory as A2
    from cantus.protocols.memory import MarkdownMemory as M2

    assert AutoMemory is A2
    assert MarkdownMemory is M2


def test_v031_identity_module_importable():
    from cantus import Soul, SoulParseError
    from cantus.identity import Soul as S2
    from cantus.identity import SoulParseError as E2

    assert Soul is S2
    assert SoulParseError is E2


def test_v031_event_stream_persistence_importable():
    from cantus import JsonLinesPersistence
    from cantus.core.event_stream_persistence import JsonLinesPersistence as J2

    assert JsonLinesPersistence is J2


def test_v031_all_includes_new_names():
    import cantus

    for name in (
        "MarkdownMemory",
        "AutoMemory",
        "Soul",
        "SoulParseError",
        "JsonLinesPersistence",
        "CantusDeprecationWarning",
    ):
        assert name in cantus.__all__, f"{name} missing from cantus.__all__"


def test_v030_names_still_in_all():
    """v0.3.1 is additive; the v0.3.0 public surface must not regress."""
    import cantus

    # The legacy functions that stay in __all__ are asserted under tests/legacy/.
    for name in (
        "tool",
        "debug",
        "register_tool",
        "Tool",
        "Memory",
        "ShortTermMemory",
        "BM25Memory",
        "EmbeddingMemory",
        "Action",
        "CallToolAction",
        "FinalAnswerAction",
        "Observation",
        "ToolObservation",
        "ToolErrorObservation",
        "ValidationErrorObservation",
        "MaxIterationsObservation",
        "EventStream",
        "Agent",
        "AgentState",
        "Inspector",
        "Registry",
        "Result",
        "ChatModel",
        "Message",
        "ToolCall",
        "ChatResponse",
        "ChatModelAsHandle",
        "load_chat_model",
        "ColabEnvironment",
        "LocalEnvironment",
        "CloudOnlyEnvironment",
    ):
        assert name in cantus.__all__, f"v0.3.0 name {name!r} dropped from __all__"


# --- v0.3.2: cantus.adapters subpackage ---------------------------------


def test_v032_adapters_three_callables_importable():
    from cantus.adapters import (
        expose_as_anthropic_memory_tool,
        export_as_mcp_server,
        import_mcp_server,
    )

    assert callable(export_as_mcp_server)
    assert callable(import_mcp_server)
    assert callable(expose_as_anthropic_memory_tool)


def test_v032_anthropic_memory_works_without_mcp_sdk():
    """`expose_as_anthropic_memory_tool` MUST NOT require the mcp SDK."""
    from cantus import ShortTermMemory
    from cantus.adapters import expose_as_anthropic_memory_tool

    tool_dict = expose_as_anthropic_memory_tool(ShortTermMemory(n=2))
    assert set(tool_dict.keys()) == {"type", "name", "description", "commands"}


def test_v032_mcp_gate_requires_extras(monkeypatch):
    """`cantus.adapters.mcp` (the gate module) raises ImportError without mcp SDK."""
    import sys

    for mod_name in list(sys.modules.keys()):
        if mod_name == "cantus.adapters.mcp" or mod_name.startswith("cantus.adapters.mcp."):
            del sys.modules[mod_name]
    monkeypatch.setitem(sys.modules, "mcp", None)

    with pytest.raises(ImportError, match=r'pip install "cantus-agent\[mcp\]"'):
        import cantus.adapters.mcp  # noqa: F401


# --- v0.3.3: cantus.adapters batch2 cross-framework callables -----------


def test_v033_adapters_six_batch2_callables_importable():
    """The six batch2 callables are importable as lazy stubs from cantus.adapters."""
    from cantus.adapters import (
        expose_as_dspy_tool,
        expose_as_hf_tool,
        expose_as_langchain_tool,
        expose_as_openhands_action,
        import_dspy_tool,
        import_langchain_tool,
    )

    for fn in (
        expose_as_langchain_tool,
        import_langchain_tool,
        expose_as_dspy_tool,
        import_dspy_tool,
        expose_as_hf_tool,
        expose_as_openhands_action,
    ):
        assert callable(fn)


@pytest.mark.parametrize(
    "module_name, extras",
    [
        ("cantus.adapters.langchain", "langchain"),
        ("cantus.adapters.dspy", "dspy"),
        ("cantus.adapters.huggingface", "huggingface"),
        ("cantus.adapters.openhands", "openhands"),
    ],
)
def test_v033_batch2_gates_require_extras(monkeypatch, module_name, extras):
    """Each batch2 adapter module raises actionable ImportError without its SDK."""
    import importlib
    import sys

    # Map the cantus adapter module to the underlying framework SDK module.
    sdk_module = {
        "cantus.adapters.langchain": "langchain_core",
        "cantus.adapters.dspy": "dspy",
        "cantus.adapters.huggingface": "smolagents",
        "cantus.adapters.openhands": "openhands",
    }[module_name]

    # Remove via monkeypatch (restored on teardown): deleting the SDK's
    # submodules outright would make a later import re-execute the package
    # and mint duplicate classes, breaking isinstance checks elsewhere.
    for mod_name in list(sys.modules.keys()):
        if mod_name == module_name:
            monkeypatch.delitem(sys.modules, mod_name)
        elif mod_name == sdk_module or mod_name.startswith(f"{sdk_module}."):
            monkeypatch.delitem(sys.modules, mod_name)
    monkeypatch.setitem(sys.modules, sdk_module, None)

    with pytest.raises(ImportError, match=rf'pip install "cantus-agent\[{extras}\]"'):
        importlib.import_module(module_name)


# --- version stamp ------------------------------------------------------


def test_the_version_is_a_release_or_a_development_version() -> None:
    import cantus

    assert is_release_or_dev(cantus.__version__), (
        f"cantus.__version__ must be X.Y.Z or X.Y.Z.devN; got {cantus.__version__!r}"
    )


@pytest.mark.parametrize("version", ["0.7.2", "0.10.0", "0.8.0.dev0", "0.8.0.dev12"])
def test_x_y_z_and_x_y_z_dev_n_are_accepted(version: str) -> None:
    assert is_release_or_dev(version)


@pytest.mark.parametrize(
    "version",
    [
        "", "0.8", "0.8.0.1", "v0.8.0", "0.8.0\n", "0.8.0.dev", "0.8.0a1", "0.8.0rc1", "0.8.0.post1", "0.8.0.dev0+x",
        # Packaging tools take these and write them in another way.
        "0.8.0dev0", "0.8.0-dev0", "0.8.0.DEV0", "0.8.0.dev01",
        "00.8.0", "0.08.0", "0.8.00", "0.08.0.dev0", "0.8.0.dev\uff11", "0.\uff18.0",
    ],
)  # fmt: skip
def test_any_other_version_text_is_refused(version: str) -> None:
    assert not is_release_or_dev(version)


# --- T-0009: the event classes are CallToolAction / ToolObservation ------------


def _run_python(args, *, cwd):
    """Run ``python *args`` without the warning and path variables of the test process."""
    import os
    import subprocess
    import sys

    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONPATH", "PYTHONWARNINGS", "PYTHONDEVMODE"}
    }
    return subprocess.run(
        [sys.executable, *args], capture_output=True, text=True, cwd=str(cwd), env=env, timeout=120
    )


def test_event_classes_are_in_all_and_are_attributes():
    import cantus

    for name in ("CallToolAction", "ToolObservation", "ToolErrorObservation"):
        assert name in cantus.__all__, f"{name} missing from cantus.__all__"
        assert isinstance(getattr(cantus, name), type)
    assert cantus.CallToolAction.__module__ == "cantus.core.action"
    assert cantus.ToolObservation.__module__ == "cantus.core.observation"
    assert cantus.ToolErrorObservation.__module__ == "cantus.core.observation"


def test_star_import_binds_the_event_classes_and_is_silent(tmp_path):
    script = (
        "from cantus import *\n"
        "assert CallToolAction.__name__ == 'CallToolAction'\n"
        "assert ToolObservation.__name__ == 'ToolObservation'\n"
        "assert ToolErrorObservation.__name__ == 'ToolErrorObservation'\n"
    )
    result = _run_python(["-c", script], cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert "DeprecationWarning" not in result.stderr


def test_importing_the_event_modules_is_silent_under_error_filter(tmp_path):
    result = _run_python(
        [
            "-W",
            "error::DeprecationWarning",
            "-c",
            "import cantus, cantus.core.action, cantus.core.observation, cantus.core.agent",
        ],
        cwd=tmp_path,
    )
    assert result.returncode == 0, result.stderr
