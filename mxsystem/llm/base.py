"""Interface commune à tous les fournisseurs de modèles de langage.

Un fournisseur est *optionnel* dans MxSystem : si aucun n'est disponible, les
générateurs produisent quand même un jeu jouable en mode déterministe. Un
fournisseur sert à enrichir la génération (scripts de gameplay supplémentaires,
analyse fine de la description, variations).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List


class LLMError(RuntimeError):
    """Erreur générique côté fournisseur LLM."""


class LLMProvider(ABC):
    """Contrat minimal d'un fournisseur de complétion de texte."""

    #: Identifiant lisible du fournisseur ("ollama", "anthropic", ...).
    name: str = "base"

    def __init__(self, model: str) -> None:
        self.model = model

    @abstractmethod
    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        """Renvoie la complétion du modèle pour `prompt` (+ `system`)."""

    def available(self) -> bool:
        """Indique si le fournisseur est joignable (serveur up, clé présente...)."""
        return True

    def list_models(self) -> List[str]:
        """Liste des modèles disponibles côté fournisseur (best-effort)."""
        return [self.model] if self.model else []

    def __repr__(self) -> str:  # pragma: no cover - cosmétique
        return f"<{self.__class__.__name__} model={self.model!r}>"
