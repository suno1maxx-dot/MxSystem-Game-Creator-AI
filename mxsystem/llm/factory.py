"""Sélection automatique du fournisseur LLM.

Ordre de préférence, pensé « local d'abord » :

1. Le fournisseur explicitement demandé (paramètre `backend`).
2. Ollama en local s'il est joignable.
3. Un serveur local compatible OpenAI (LM Studio, vLLM…), si configuré.
4. L'API Anthropic, puis OpenAI, si une clé est présente.
5. `None`  →  mode 100 % hors-ligne déterministe (toujours possible).

Backends reconnus : "auto", "local", "ollama", "openai", "local-openai",
"anthropic", "offline"/"none".
"""

from __future__ import annotations

import os
from typing import Optional

from .base import LLMProvider


def _try_ollama(model: Optional[str]) -> Optional[LLMProvider]:
    from .ollama import DEFAULT_MODEL, OllamaProvider

    provider = OllamaProvider(model=model or DEFAULT_MODEL)
    return provider if provider.available() else None


def _try_openai(model: Optional[str], base_url: Optional[str] = None) -> Optional[LLMProvider]:
    from .openai_provider import DEFAULT_BASE, DEFAULT_MODEL, OpenAIProvider

    provider = OpenAIProvider(model=model or DEFAULT_MODEL, base_url=base_url or DEFAULT_BASE)
    return provider if provider.available() else None


def _try_anthropic(model: Optional[str]) -> Optional[LLMProvider]:
    from .anthropic_provider import DEFAULT_MODEL, AnthropicProvider

    provider = AnthropicProvider(model=model or DEFAULT_MODEL)
    return provider if provider.available() else None


def get_provider(backend: str = "auto", model: Optional[str] = None) -> Optional[LLMProvider]:
    """Renvoie un fournisseur prêt à l'emploi, ou `None` (mode hors-ligne)."""
    backend = (backend or "auto").lower()

    if backend in ("offline", "none"):
        return None
    if backend in ("ollama", "local"):
        return _try_ollama(model)
    if backend == "openai":
        return _try_openai(model)
    if backend == "local-openai":
        # Force un serveur local compatible OpenAI (défaut : LM Studio).
        base = os.environ.get("OPENAI_BASE_URL", "http://localhost:1234/v1")
        return _try_openai(model, base_url=base)
    if backend == "anthropic":
        return _try_anthropic(model)

    # backend == "auto" : local d'abord, puis cloud, puis hors-ligne.
    provider = _try_ollama(model)
    if provider:
        return provider
    if os.environ.get("OPENAI_BASE_URL"):  # serveur local compatible OpenAI déclaré
        provider = _try_openai(model, base_url=os.environ["OPENAI_BASE_URL"])
        if provider:
            return provider
    if os.environ.get("ANTHROPIC_API_KEY"):
        provider = _try_anthropic(model)
        if provider:
            return provider
    if os.environ.get("OPENAI_API_KEY"):
        provider = _try_openai(model)
        if provider:
            return provider
    return None
