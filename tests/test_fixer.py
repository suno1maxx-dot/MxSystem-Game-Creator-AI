"""Tests du correcteur automatique (boucle détecte → corrige → re-teste)."""

from mxsystem.autopilot import AutoFixer, run_checks
from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator


def _godot_spec():
    return GameSpec(engine=Engine.GODOT, dimension=Dimension.D2, genre="platformer")


def test_fixer_repairs_corrupted_scene():
    spec = _godot_spec()
    files = get_generator(Engine.GODOT).build_files(spec)
    files["scenes/main.tscn"] = files["scenes/main.tscn"].replace(
        'ExtResource("1_game")', 'ExtResource("BROKEN")')
    checks = run_checks(files, spec)
    assert not all(c.ok for c in checks)

    result = AutoFixer(spec).repair(files, checks)
    assert result.passed
    assert any("main.tscn" in f for f in result.fixes)


def test_fixer_restores_missing_file():
    spec = _godot_spec()
    files = get_generator(Engine.GODOT).build_files(spec)
    del files["project.godot"]

    result = AutoFixer(spec).repair(files)
    assert result.passed
    assert "project.godot" in result.files


def test_fixer_noop_on_valid_project():
    spec = _godot_spec()
    files = get_generator(Engine.GODOT).build_files(spec)
    result = AutoFixer(spec).repair(files)
    assert result.passed
    assert result.fixes == []
    assert result.iterations == 0


def test_fixer_repairs_unity_and_unreal_brace_imbalance():
    for engine in (Engine.UNITY, Engine.UNREAL):
        spec = GameSpec(engine=engine, dimension=Dimension.D3)
        files = get_generator(engine).build_files(spec)
        target = next(n for n in files if n.endswith((".cs", ".cpp")))
        files[target] = files[target] + "\n{"  # accolade en trop

        result = AutoFixer(spec).repair(files)
        assert result.passed, f"{engine} non réparé"
        assert any(target in f for f in result.fixes)
