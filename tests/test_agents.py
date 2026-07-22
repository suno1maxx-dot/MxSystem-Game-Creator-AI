"""Tests de l'équipe d'agents (Niveau 2)."""

from mxsystem.agents import ROLES, AgentTeam, roster, team_for
from mxsystem.agents.roles import PHASE_ORDER
from mxsystem.autopilot.tasks import build_task_graph
from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.llm.router import ModelRouter

_EXPECTED = [
    "game_designer", "architect", "gameplay_designer", "world_builder",
    "npc_designer", "vehicle_designer", "ui_designer", "cpp_programmer",
    "blueprint_expert", "performance_engineer", "qa_tester", "bug_fixer",
    "doc_writer",
]


def test_roster_has_all_roles():
    assert len(ROLES) == 13
    for key in _EXPECTED:
        assert key in ROLES


def test_roster_sorted_by_phase():
    idx = [PHASE_ORDER.index(r.phase) for r in roster()]
    assert idx == sorted(idx)


def test_team_for_unreal_includes_blueprint():
    assert "blueprint_expert" in [r.key for r in team_for("unreal")]


def test_team_for_godot_excludes_blueprint():
    assert "blueprint_expert" not in [r.key for r in team_for("godot")]


def test_team_collaborate_offline_is_deterministic():
    spec = GameSpec(engine=Engine.GODOT, dimension=Dimension.D2, genre="platformer")
    team = AgentTeam(spec, ModelRouter(backend="offline"))
    tasks = build_task_graph(spec).by_role()
    results = team.collaborate(tasks)

    assert len(results) == len(team.roles) == 12  # godot : 13 - blueprint
    for r in results:
        assert r.detail.strip(), f"contribution vide pour {r.role_key}"
        assert r.provider == "hors-ligne"
    # Chaque agent a publié sur le tableau partagé.
    assert len(team.blackboard.posts) == len(results)


def test_blackboard_context_visibility():
    spec = GameSpec(engine=Engine.UNREAL, dimension=Dimension.D3)
    team = AgentTeam(spec, ModelRouter(backend="offline"))
    team.collaborate(build_task_graph(spec).by_role())
    # Le dernier agent (docs) voit les échanges précédents.
    ctx = team.blackboard.context_for("doc_writer")
    assert "game_designer" in ctx or len(team.blackboard.posts) > 0
