"""Sélection automatique du fournisseur LLM.

Ordre de préférence, pensé « local d'abord » :

1. Le fournisseur explicitement demandé (paramètre `backend`).
2. Ollama en local s'il est joignable.
3. L'API Anthropic si une clé est présente.
4. `None`  →  mode 100 % hors-ligne déterministe (toujours possible).
"""

from __future__ import annotations

import os
from typing import Optional

from .base import LLMProvider


def _try_ollama(model: Optional[str]) -> Optional[LLMProvider]:
    from .ollama import DEFAULT_MODEL, OllamaProvider

    provider = OllamaProvider(model=model or DEFAULT_MODEL)
    return provider if provider.available() else None


def _try_anthropic(model: Optional[str]) -> Optional[LLMProvider]:
    from .anthropic_provider import DEFAULT_MODEL, AnthropicProvider

    provider = AnthropicProvider(model=model or DEFAULT_MODEL)
    return provider if provider.available() else None


def get_provider(
    backend: str = "auto",
    model: Optional[str] = None,
) -> Optional[LLMProvider]:
    """Renvoie un fournisseur prêt à l'emploi, ou `None` (mode hors-ligne).

    `backend` ∈ {"auto", "local", "ollama", "anthropic", "offline", "none"}.
    """
    backend = (backend or "auto").lower()

    if backend in ("offline", "none"):
        return None

    if backend in ("ollama", "local"):
        return _try_ollama(model)

    if backend == "anthropic":
        return _try_anthropic(model)

    # backend == "auto" : local d'abord, puis cloud, puis hors-ligne.
    provider = _try_ollama(model)
    if provider:
        return provider
    if os.environ.get("ANTHROPIC_API_KEY"):
        provider = _try_anthropic(model)
        if provider:
            return provider
    return None
