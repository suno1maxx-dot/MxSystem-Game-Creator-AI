"""Définition d'un jeu (`GameSpec`) et parsing d'une description en langage naturel.

Le `GameSpec` est le contrat central de MxSystem : l'utilisateur (ou un LLM)
produit un `GameSpec`, et les générateurs de moteur (Godot / Unity / Unreal) le
transforment en projet jouable.

Le parseur heuristique `parse_prompt` fonctionne SANS aucune IA : il déduit le
moteur, la dimension et le genre à partir de mots-clés. C'est ce qui garantit
que MxSystem produit toujours un jeu, même 100 % hors-ligne.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import List, Optional


class Engine(str, Enum):
    """Moteur de jeu cible."""

    GODOT = "godot"
    UNITY = "unity"
    UNREAL = "unreal"


class Dimension(str, Enum):
    """Dimension du jeu."""

    D2 = "2d"
    D3 = "3d"


# Genres (archétypes) reconnus. Chaque générateur documente lesquels il gère
# de façon totalement déterministe.
KNOWN_GENRES = ("platformer", "topdown", "shooter", "runner", "collector")


@dataclass
class GameSpec:
    """Description structurée d'un jeu à générer."""

    title: str = "MxGame"
    engine: Engine = Engine.GODOT
    dimension: Dimension = Dimension.D2
    genre: str = "platformer"
    description: str = ""
    features: List[str] = field(default_factory=list)
    author: str = "MxSystem"

    # Versions de moteur ciblées (modifiables selon votre installation).
    godot_version: str = "4.3"
    unity_version: str = "2022.3.40f1"
    unreal_version: str = "5.4"

    def __post_init__(self) -> None:
        # Tolérance : accepter des chaînes brutes en plus des enums.
        if isinstance(self.engine, str):
            self.engine = Engine(self.engine.lower())
        if isinstance(self.dimension, str):
            self.dimension = Dimension(self.dimension.lower())
        self.genre = (self.genre or "platformer").lower().strip()

    @property
    def slug(self) -> str:
        """Nom de dossier / d'identifiant sûr, dérivé du titre."""
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", self.title).strip("_")
        return slug or "MxGame"

    @property
    def class_name(self) -> str:
        """Nom de classe PascalCase (utile pour Unity/Unreal)."""
        parts = re.split(r"[^a-zA-Z0-9]+", self.title)
        name = "".join(p.capitalize() for p in parts if p)
        return name or "MxGame"

    def to_dict(self) -> dict:
        data = asdict(self)
        data["engine"] = self.engine.value
        data["dimension"] = self.dimension.value
        return data

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict) -> "GameSpec":
        allowed = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        clean = {k: v for k, v in data.items() if k in allowed}
        return cls(**clean)


# --------------------------------------------------------------------------- #
# Parsing heuristique (sans IA)                                               #
# --------------------------------------------------------------------------- #

_ENGINE_HINTS = {
    Engine.GODOT: ("godot",),
    Engine.UNITY: ("unity",),
    Engine.UNREAL: ("unreal", "ue4", "ue5", "epic"),
}

_D3_HINTS = ("3d", "trois dimensions", "3 dimensions", "fps", "first person",
             "troisième personne", "third person")

_GENRE_HINTS = {
    "platformer": ("plateforme", "platformer", "platform", "mario", "saut",
                   "sauter", "jump"),
    "topdown": ("vue de dessus", "top-down", "topdown", "zelda", "rpg",
                "dungeon", "donjon", "aérienne"),
    "shooter": ("tir", "shoot", "shooter", "fps", "space invaders",
                "vaisseau", "spaceship"),
    "runner": ("runner", "course", "endless", "infini", "temple run"),
    "collector": ("collect", "ramass", "pièces", "coins", "récolt"),
}


def _detect(text: str, hints: dict) -> Optional[str]:
    low = text.lower()
    for key, words in hints.items():
        if any(w in low for w in words):
            return key.value if isinstance(key, Enum) else key
    return None


def _guess_title(text: str) -> str:
    """Essaie d'extraire un titre entre guillemets, sinon renvoie un défaut."""
    m = re.search(r'["«]([^"»]{2,40})["»]', text)
    if m:
        return m.group(1).strip()
    m = re.search(r"(?:appel[ée]e?|nomm[ée]e?|intitul[ée]e?|titre[:\s])\s+([A-Za-z0-9 ]{2,40})", text, re.I)
    if m:
        return m.group(1).strip().title()
    return ""


def parse_prompt(
    prompt: str,
    engine: Optional[Engine] = None,
    dimension: Optional[Dimension] = None,
    title: Optional[str] = None,
) -> GameSpec:
    """Déduit un `GameSpec` d'une description en langage naturel.

    Les paramètres explicites (engine, dimension, title) ont priorité sur ce
    qui est détecté dans le texte.
    """
    prompt = prompt.strip()

    if engine is None:
        detected = _detect(prompt, _ENGINE_HINTS)
        engine = Engine(detected) if detected else Engine.GODOT

    if dimension is None:
        low = prompt.lower()
        dimension = Dimension.D3 if any(h in low for h in _D3_HINTS) else Dimension.D2

    genre = _detect(prompt, _GENRE_HINTS) or (
        "platformer" if dimension == Dimension.D2 else "collector"
    )

    if not title:
        title = _guess_title(prompt)
    if not title:
        title = f"Mx{genre.capitalize()}{dimension.value.upper()}"

    # Extraction basique de "fonctionnalités" à partir de listes dans le texte.
    features: List[str] = []
    for chunk in re.split(r"[,\n;]| et ", prompt):
        chunk = chunk.strip()
        if 3 <= len(chunk) <= 60 and any(
            kw in chunk.lower()
            for kw in ("ennemi", "score", "vie", "niveau", "boss", "pièce",
                       "saut", "double saut", "musique", "menu", "timer")
        ):
            features.append(chunk)

    return GameSpec(
        title=title,
        engine=engine,
        dimension=dimension,
        genre=genre,
        description=prompt,
        features=features[:8],
    )
