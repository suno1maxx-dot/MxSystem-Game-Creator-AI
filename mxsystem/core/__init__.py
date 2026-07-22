"""Coeur de MxSystem : spécification de jeu et orchestration."""

from .orchestrator import BuildResult, create_game, refine_spec
from .spec import Dimension, Engine, GameSpec, parse_prompt

__all__ = [
    "GameSpec",
    "Engine",
    "Dimension",
    "parse_prompt",
    "create_game",
    "refine_spec",
    "BuildResult",
]
