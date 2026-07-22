"""MxSystem Game Creator AI.

Une IA locale qui transforme une simple description en un projet de jeu 2D/3D
jouable pour Godot, Unity ou Unreal — seule (Niveau 1) ou via une **équipe
d'agents** (Niveau 2) pilotée par un mode **Autopilot** (Niveau 3).

Exemples :

    # Niveau 1 — génération directe
    from mxsystem import create_game
    create_game("un platformer 2D avec des pièces", out_dir="output")

    # Niveau 3 — Autopilot (équipe d'agents, build, tests, rapport)
    from mxsystem import Autopilot
    report = Autopilot(backend="auto").build("Crée un jeu de survie coopératif")
    print(report.project_root, report.passed)
"""

from .core import (
    BuildResult,
    Dimension,
    Engine,
    GameSpec,
    create_game,
    parse_prompt,
)

# Niveaux 2 & 3 (équipe d'agents + autopilot). Importés après le cœur.
from .agents import AgentTeam, roster, team_for
from .autopilot import Autopilot, BuildReport
from .llm import ModelRouter
from .memory import History, ProjectMemory

__version__ = "0.2.0"

__all__ = [
    # Niveau 1
    "create_game", "parse_prompt", "GameSpec", "Engine", "Dimension", "BuildResult",
    # Niveau 2
    "AgentTeam", "roster", "team_for",
    # Niveau 3
    "Autopilot", "BuildReport",
    # Infra
    "ModelRouter", "ProjectMemory", "History",
    "__version__",
]
