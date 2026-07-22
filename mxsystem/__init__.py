"""MxSystem Game Creator AI.

Une IA locale qui transforme une simple description en un projet de jeu 2D/3D
jouable pour Godot, Unity ou Unreal.

Exemple rapide :

    from mxsystem import create_game
    result = create_game("un platformer 2D avec des pièces", out_dir="output")
    print(result.project.root)
"""

from .core import (
    BuildResult,
    Dimension,
    Engine,
    GameSpec,
    create_game,
    parse_prompt,
)

__version__ = "0.1.0"

__all__ = [
    "create_game",
    "parse_prompt",
    "GameSpec",
    "Engine",
    "Dimension",
    "BuildResult",
    "__version__",
]
