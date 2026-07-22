"""Routeur de modèles : un modèle (potentiellement) différent par agent.

Chaque agent de l'équipe peut être servi par un fournisseur/modèle distinct.
Priorité de résolution pour un rôle donné :

1. surcharge explicite passée au constructeur (`overrides={"programmer": ("openai", "gpt-4o")}`) ;
2. variable d'environnement `MXSYSTEM_MODEL_<ROLE>` (ex : `MXSYSTEM_MODEL_PROGRAMMER="ollama:qwen2.5-coder:7b"`) ;
3. backend/modèle par défaut (souvent `auto`).

La valeur d'une surcharge est `"backend:model"` ou juste `"backend"`.
Les fournisseurs sont mis en cache pour ne pas re-sonder le réseau à chaque agent.
"""

from __future__ import annotations

import os
from typing import Dict, Optional, Tuple

from .base import LLMProvider
from .factory import get_provider

_ENV_PREFIX = "MXSYSTEM_MODEL_"


def _parse_spec(value: str) -> Tuple[str, Optional[str]]:
    """'backend:model' -> ('backend', 'model'); 'backend' -> ('backend', None)."""
    value = value.strip()
    if ":" in value:
        backend, model = value.split(":", 1)
        return backend.strip(), model.strip() or None
    return value, None


class ModelRouter:
    """Distribue les fournisseurs LLM aux agents, avec surcharges par rôle."""

    def __init__(self, backend: str = "auto", model: Optional[str] = None,
                 overrides: Optional[Dict[str, str]] = None) -> None:
        self.backend = backend
        self.model = model
        self.overrides = {k.lower(): v for k, v in (overrides or {}).items()}
        self._cache: Dict[Tuple[str, Optional[str]], Optional[LLMProvider]] = {}

    def _resolve_spec(self, role_key: str) -> Tuple[str, Optional[str]]:
        role_key = role_key.lower()
        if role_key in self.overrides:
            return _parse_spec(self.overrides[role_key])
        env = os.environ.get(_ENV_PREFIX + role_key.upper())
        if env:
            return _parse_spec(env)
        return self.backend, self.model

    def for_role(self, role_key: str) -> Optional[LLMProvider]:
        spec = self._resolve_spec(role_key)
        if spec not in self._cache:
            self._cache[spec] = get_provider(spec[0], spec[1])
        return self._cache[spec]

    def default_provider(self) -> Optional[LLMProvider]:
        return self.for_role("_default")

    def describe(self, role_key: str) -> str:
        backend, model = self._resolve_spec(role_key)
        provider = self.for_role(role_key)
        name = provider.name if provider else "hors-ligne"
        detail = f"{backend}" + (f":{model}" if model else "")
        return f"{name} ({detail})"
