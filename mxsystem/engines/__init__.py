"""Registre des générateurs de moteur."""

from __future__ import annotations

from typing import Optional

from ..core.spec import Engine
from ..llm.base import LLMProvider
from .base import EngineGenerator, GeneratedProject
from .godot import GodotGenerator
from .unity import UnityGenerator
from .unreal import UnrealGenerator

_REGISTRY = {
    Engine.GODOT: GodotGenerator,
    Engine.UNITY: UnityGenerator,
    Engine.UNREAL: UnrealGenerator,
}


def get_generator(engine: Engine, llm: Optional[LLMProvider] = None) -> EngineGenerator:
    """Renvoie une instance du générateur pour le moteur demandé."""
    try:
        cls = _REGISTRY[engine]
    except KeyError as exc:  # pragma: no cover - garde-fou
        raise ValueError(f"Moteur non supporté : {engine}") from exc
    return cls(llm=llm)


__all__ = [
    "EngineGenerator",
    "GeneratedProject",
    "GodotGenerator",
    "UnityGenerator",
    "UnrealGenerator",
    "get_generator",
]
