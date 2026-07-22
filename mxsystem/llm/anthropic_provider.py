"""Fournisseur LLM cloud optionnel : API Claude (Anthropic).

Ce fournisseur est **facultatif**. Le mode local (Ollama) et le mode hors-ligne
n'en ont pas besoin. Pour l'utiliser :

    pip install anthropic
    export ANTHROPIC_API_KEY="sk-ant-..."

Le paquet `anthropic` est importé de façon paresseuse pour ne jamais casser
l'installation de base.
"""

from __future__ import annotations

import os

from .base import LLMError, LLMProvider

DEFAULT_MODEL = os.environ.get("MXSYSTEM_ANTHROPIC_MODEL", "claude-sonnet-5")


class AnthropicProvider(LLMProvider):
    """Client optionnel pour l'API Messages d'Anthropic."""

    name = "anthropic"

    def __init__(self, model: str = DEFAULT_MODEL, api_key: str = "") -> None:
        super().__init__(model)
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")

    def available(self) -> bool:
        if not self.api_key:
            return False
        try:
            import anthropic  # noqa: F401
        except Exception:
            return False
        return True

    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        try:
            import anthropic
        except Exception as exc:  # pragma: no cover - dépendance absente
            raise LLMError(
                "Le paquet 'anthropic' n'est pas installé (pip install anthropic)."
            ) from exc
        if not self.api_key:
            raise LLMError("ANTHROPIC_API_KEY manquante.")

        client = anthropic.Anthropic(api_key=self.api_key)
        msg = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
        )
        parts = [b.text for b in msg.content if getattr(b, "type", None) == "text"]
        return "".join(parts).strip()
