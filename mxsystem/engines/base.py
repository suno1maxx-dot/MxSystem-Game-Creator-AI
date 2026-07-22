"""Contrat commun aux générateurs de moteur (Godot / Unity / Unreal).

Chaque générateur expose deux niveaux :

* `build_files(spec)`  → dict {chemin_relatif: contenu} — **pur**, sans I/O,
  donc facilement testable.
* `generate(spec, out_dir)` → écrit réellement les fichiers sur le disque et
  renvoie un `GeneratedProject`.

Les générateurs fonctionnent de façon **déterministe** (sans IA). Si un
fournisseur LLM est fourni, ils peuvent l'utiliser pour enrichir le résultat,
mais ne s'en remettent jamais entièrement à lui pour produire un jeu jouable.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from ..core.spec import Dimension, Engine, GameSpec
from ..llm.base import LLMProvider


@dataclass
class GeneratedProject:
    """Résultat d'une génération de projet."""

    root: Path
    engine: Engine
    spec: GameSpec
    files: List[str] = field(default_factory=list)
    instructions: str = ""

    @property
    def file_count(self) -> int:
        return len(self.files)


class EngineGenerator(ABC):
    """Base d'un générateur de projet pour un moteur donné."""

    engine: Engine
    supported_dimensions: Tuple[Dimension, ...] = (Dimension.D2, Dimension.D3)

    def __init__(self, llm: Optional[LLMProvider] = None) -> None:
        self.llm = llm

    # -- À implémenter par chaque moteur ---------------------------------- #

    @abstractmethod
    def build_files(self, spec: GameSpec) -> Dict[str, str]:
        """Construit l'ensemble des fichiers du projet (chemin -> contenu)."""

    @abstractmethod
    def instructions(self, spec: GameSpec) -> str:
        """Explique comment ouvrir / lancer le projet généré."""

    # -- Écriture disque --------------------------------------------------- #

    def generate(self, spec: GameSpec, out_dir) -> GeneratedProject:
        """Construit puis écrit le projet (raccourci build_files + write)."""
        files = self.build_files(spec)
        return self.write(spec, out_dir, files)

    def write(self, spec: GameSpec, out_dir, files: Dict[str, str]) -> GeneratedProject:
        """Écrit sur le disque un ensemble de fichiers déjà construits.

        Séparé de `build_files` pour permettre à l'Autopilot de valider les
        fichiers (tests) avant/après écriture sans régénérer inutilement.
        """
        if spec.dimension not in self.supported_dimensions:
            raise ValueError(
                f"{self.engine.value} ne gère pas encore la dimension "
                f"{spec.dimension.value} dans cette version."
            )
        root = Path(out_dir) / spec.slug
        written: List[str] = []
        for rel_path, content in files.items():
            dest = root / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            written.append(rel_path)
        written.sort()
        return GeneratedProject(
            root=root,
            engine=self.engine,
            spec=spec,
            files=written,
            instructions=self.instructions(spec),
        )
