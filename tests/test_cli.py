"""Tests de bout en bout du CLI (mode hors-ligne)."""

from mxsystem.cli import main
from mxsystem.core.orchestrator import create_game
from mxsystem.core.spec import Dimension, Engine


def test_cli_generate_offline(tmp_path, capsys):
    code = main([
        "generate", "un platformer 2D avec des pièces",
        "--no-llm", "-o", str(tmp_path),
    ])
    assert code == 0
    out = capsys.readouterr().out
    assert "Jeu généré" in out
    # Un projet Godot a bien été écrit.
    assert (tmp_path / "MxPlatformer2D" / "project.godot").exists()


def test_cli_engines_and_doctor(capsys):
    assert main(["engines"]) == 0
    assert main(["doctor"]) == 0


def test_create_game_all_engines(tmp_path):
    combos = [
        (Engine.GODOT, Dimension.D2),
        (Engine.GODOT, Dimension.D3),
        (Engine.UNITY, Dimension.D2),
        (Engine.UNITY, Dimension.D3),
        (Engine.UNREAL, Dimension.D3),
    ]
    for engine, dim in combos:
        result = create_game(
            "un jeu où l'on ramasse des pièces",
            out_dir=str(tmp_path), engine=engine, dimension=dim,
            use_llm=False,
        )
        assert result.project.root.exists()
        assert result.project.file_count >= 5
        assert result.provider_name == "hors-ligne (déterministe)"


def test_no_command_shows_help(capsys):
    assert main([]) == 0
    assert "MxSystem" in capsys.readouterr().out
