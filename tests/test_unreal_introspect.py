"""Tests de la compréhension d'un projet Unreal (scan disque)."""

from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator
from mxsystem.unreal_bridge import asset_registry_script, scan_project


def _unreal_project(tmp_path):
    spec = GameSpec(title="My Game", engine=Engine.UNREAL, dimension=Dimension.D3)
    return get_generator(Engine.UNREAL).generate(spec, tmp_path), spec


def test_scan_finds_cpp_classes(tmp_path):
    project, _ = _unreal_project(tmp_path)
    model = scan_project(project.root)
    for cls in ("AMxCharacter", "AMxCoin", "AMxGameMode"):
        assert cls in model.class_names


def test_scan_reads_class_bases(tmp_path):
    project, _ = _unreal_project(tmp_path)
    bases = {c.name: c.base for c in scan_project(project.root).cpp_classes}
    assert bases["AMxCharacter"] == "ACharacter"
    assert bases["AMxGameMode"] == "AGameModeBase"


def test_scan_reads_gamemode_and_scripts(tmp_path):
    project, _ = _unreal_project(tmp_path)
    model = scan_project(project.root)
    assert model.default_game_mode and "MxGameMode" in model.default_game_mode
    assert any("mx_build_level.py" in p for p in model.python_scripts)
    assert model.modules  # module déclaré dans le .uproject


def test_scan_summary_is_readable(tmp_path):
    project, _ = _unreal_project(tmp_path)
    summary = scan_project(project.root).summary()
    assert "Classes C++" in summary and "GameMode" in summary


def test_asset_registry_script_uses_unreal_api():
    script = asset_registry_script("out.json")
    assert "import unreal" in script
    assert "AssetRegistryHelpers" in script
