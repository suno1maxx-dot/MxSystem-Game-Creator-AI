"""Tests du mode Autopilot (Niveau 3)."""

import pytest

from mxsystem.autopilot import Autopilot
from mxsystem.autopilot.checks import run_checks, validate_tscn
from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator


@pytest.mark.parametrize("engine,dim,n_agents", [
    (Engine.GODOT, Dimension.D2, 12),
    (Engine.GODOT, Dimension.D3, 12),
    (Engine.UNITY, Dimension.D2, 12),
    (Engine.UNREAL, Dimension.D3, 13),  # + Expert Blueprint
])
def test_autopilot_build_offline(tmp_path, engine, dim, n_agents):
    report = Autopilot(backend="offline").build(
        "un jeu où l'on ramasse des pièces",
        out_dir=str(tmp_path), engine=engine, dimension=dim,
    )
    assert report.passed
    assert report.project_root.exists()
    assert (report.project_root / "AUTOPILOT_REPORT.md").exists()
    assert len(report.agent_results) == n_agents
    assert all(t.status == "done" for t in report.tasks)
    assert report.duration_s >= 0.0


def test_autopilot_report_markdown_sections(tmp_path):
    report = Autopilot(backend="offline").build(
        "platformer 2D", out_dir=str(tmp_path),
        engine=Engine.GODOT, dimension=Dimension.D2,
    )
    md = report.to_markdown()
    for section in ("Rapport Autopilot", "Plan & tâches", "Contributions",
                    "Tests automatisés", "Fichiers générés"):
        assert section in md


def test_autopilot_creates_memory_and_history(tmp_path):
    report = Autopilot(backend="offline").build(
        "un jeu 3D de collecte", out_dir=str(tmp_path),
        engine=Engine.GODOT, dimension=Dimension.D3,
    )
    assert (report.project_root / ".mxsystem" / "memory.json").exists()
    assert (report.project_root / ".mxsystem" / "history").exists()


def test_checks_pass_on_valid_output():
    spec = GameSpec(engine=Engine.GODOT, dimension=Dimension.D2)
    files = get_generator(Engine.GODOT).build_files(spec)
    assert all(c.ok for c in run_checks(files, spec))


def test_validate_tscn_detects_broken_reference():
    broken = ('[gd_scene load_steps=2 format=3]\n'
              '[node name="Main" type="Node2D"]\n'
              'script = ExtResource("missing")\n')
    ok, _ = validate_tscn(broken)
    assert not ok


def test_validate_tscn_detects_bad_parent():
    bad = ('[gd_scene format=3]\n'
           '[node name="Main" type="Node2D"]\n'
           '[node name="X" type="Node2D" parent="Ghost"]\n')
    ok, _ = validate_tscn(bad)
    assert not ok
