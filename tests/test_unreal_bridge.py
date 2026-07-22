"""Tests du pont Unreal (scripts éditeur + client Remote Control)."""

from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator
from mxsystem.unreal_bridge import UnrealBridge, build_level_script, editor_scripts


def test_build_level_script_uses_unreal_api():
    spec = GameSpec(title="T", engine=Engine.UNREAL, dimension=Dimension.D3)
    script = build_level_script(spec)
    assert "import unreal" in script
    assert "unreal.StaticMeshActor" in script
    assert "spawn(" in script
    assert "save_level()" in script


def test_editor_scripts_keys():
    spec = GameSpec(title="T", engine=Engine.UNREAL, dimension=Dimension.D3)
    scripts = editor_scripts(spec)
    assert "Scripts/Python/mx_build_level.py" in scripts
    assert "Scripts/Python/README.md" in scripts


def test_unreal_generator_includes_python_scripts():
    spec = GameSpec(title="My Game", engine=Engine.UNREAL, dimension=Dimension.D3)
    files = get_generator(Engine.UNREAL).build_files(spec)
    assert "Scripts/Python/mx_build_level.py" in files


def test_bridge_unavailable_without_editor():
    # Port fermé : available() doit renvoyer False sans lever d'exception.
    bridge = UnrealBridge(host="http://127.0.0.1:59999")
    assert bridge.available() is False
