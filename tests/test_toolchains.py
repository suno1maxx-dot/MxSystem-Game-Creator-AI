"""Tests des toolchains de compilation réelle (avec binaires stub)."""

from mxsystem.autopilot.toolchains import (
    GodotToolchain,
    UnityToolchain,
    UnrealToolchain,
    detect_toolchain,
)
from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator


def _stub(path, body):
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(0o755)
    return str(path)


def test_toolchain_absent_without_binary(monkeypatch):
    monkeypatch.delenv("MXSYSTEM_GODOT_BIN", raising=False)
    monkeypatch.setattr("shutil.which", lambda name: None)
    assert detect_toolchain(Engine.GODOT) is None


def test_godot_toolchain_passes_with_ok_stub(tmp_path, monkeypatch):
    stub = _stub(tmp_path / "godot_ok", "exit 0")
    monkeypatch.setenv("MXSYSTEM_GODOT_BIN", stub)
    spec = GameSpec(engine=Engine.GODOT, dimension=Dimension.D2, title="T")
    project = get_generator(Engine.GODOT).generate(spec, tmp_path)

    tc = GodotToolchain()
    assert tc.available()
    results = tc.check(project.root, spec)
    assert results and all(c.ok for c in results)


def test_godot_toolchain_detects_script_error(tmp_path, monkeypatch):
    stub = _stub(tmp_path / "godot_ko", 'echo "SCRIPT ERROR: boom" 1>&2\nexit 1')
    monkeypatch.setenv("MXSYSTEM_GODOT_BIN", stub)
    spec = GameSpec(engine=Engine.GODOT, dimension=Dimension.D2, title="T")
    project = get_generator(Engine.GODOT).generate(spec, tmp_path)

    results = GodotToolchain().check(project.root, spec)
    assert any(not c.ok for c in results)


def test_unity_and_unreal_gated(monkeypatch):
    monkeypatch.delenv("MXSYSTEM_UNITY_BIN", raising=False)
    monkeypatch.delenv("MXSYSTEM_UE_ROOT", raising=False)
    assert UnityToolchain().available() is False
    assert UnrealToolchain().available() is False
