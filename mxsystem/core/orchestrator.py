"""Orchestrateur : de la description au projet de jeu jouable.

Chaîne complète :

    description texte
        │
        ├─ (LLM dispo ?) → extraction d'un GameSpec JSON   ┐
        │                                                   ├─ fusion
        └─ parsing heuristique (toujours) ──────────────────┘
        │
        ▼
    générateur du moteur (Godot / Unity / Unreal) → écriture des fichiers
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from ..engines import GeneratedProject, get_generator
from ..llm import get_provider
from ..llm.base import LLMProvider
from .prompts import SPEC_SYSTEM, spec_prompt
from .spec import Dimension, Engine, GameSpec, parse_prompt


@dataclass
class BuildResult:
    """Résultat complet d'une génération."""

    project: GeneratedProject
    spec: GameSpec
    provider_name: str  # "ollama", "anthropic" ou "hors-ligne (déterministe)"


def _extract_json(text: str) -> Optional[dict]:
    """Récupère le premier objet JSON présent dans une réponse LLM."""
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def refine_spec(
    provider: Optional[LLMProvider],
    description: str,
    base: GameSpec,
) -> GameSpec:
    """Améliore `base` (issu du parsing heuristique) avec le LLM si possible."""
    if provider is None:
        return base
    try:
        raw = provider.complete(
            spec_prompt(description), system=SPEC_SYSTEM,
            temperature=0.2, max_tokens=600,
        )
    except Exception:
        return base

    data = _extract_json(raw)
    if not data:
        return base

    # On part du spec heuristique et on écrase avec ce que le LLM a fourni
    # (en restant tolérant : toute valeur invalide est ignorée).
    merged = base.to_dict()
    for key in ("title", "genre", "features"):
        if data.get(key):
            merged[key] = data[key]
    if str(data.get("engine", "")).lower() in (e.value for e in Engine):
        merged["engine"] = data["engine"].lower()
    if str(data.get("dimension", "")).lower() in (d.value for d in Dimension):
        merged["dimension"] = data["dimension"].lower()
    try:
        return GameSpec.from_dict(merged)
    except Exception:
        return base


def create_game(
    description: str,
    out_dir: str = "output",
    engine: Optional[Engine] = None,
    dimension: Optional[Dimension] = None,
    title: Optional[str] = None,
    backend: str = "auto",
    model: Optional[str] = None,
    use_llm: bool = True,
) -> BuildResult:
    """Génère un projet de jeu complet à partir d'une description.

    Fonctionne toujours : si aucun LLM n'est disponible, la génération reste
    entièrement déterministe.
    """
    provider = get_provider(backend, model) if use_llm else None

    base_spec = parse_prompt(description, engine=engine, dimension=dimension, title=title)
    spec = refine_spec(provider, description, base_spec)

    # Les surcharges explicites de l'utilisateur restent prioritaires.
    if engine is not None:
        spec.engine = engine
    if dimension is not None:
        spec.dimension = dimension
    if title:
        spec.title = title

    generator = get_generator(spec.engine, llm=provider)
    project = generator.generate(spec, out_dir)

    provider_name = provider.name if provider else "hors-ligne (déterministe)"
    return BuildResult(project=project, spec=spec, provider_name=provider_name)
