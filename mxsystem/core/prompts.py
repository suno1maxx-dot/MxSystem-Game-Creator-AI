"""Gabarits de prompts pour la couche LLM (facultative).

Deux usages :

* `spec_prompt`      : transformer une description libre en `GameSpec` JSON.
* `design_doc_prompt`: rédiger un petit document de game design en Markdown.

Ces prompts sont pensés pour de petits modèles de code locaux (Ollama). Ils sont
robustes : si le modèle répond mal, l'orchestrateur retombe sur le parsing
heuristique déterministe.
"""

from __future__ import annotations

from .spec import GameSpec

SPEC_SYSTEM = (
    "Tu es un assistant de game design. Tu convertis une demande en une fiche "
    "technique JSON stricte. Réponds UNIQUEMENT par un objet JSON valide, sans "
    "texte autour, sans bloc de code."
)


def spec_prompt(description: str) -> str:
    return f"""À partir de la description de jeu ci-dessous, renvoie un JSON avec EXACTEMENT ces clés :
- "title": titre court (string)
- "engine": un de "godot", "unity", "unreal"
- "dimension": "2d" ou "3d"
- "genre": un de "platformer", "topdown", "shooter", "runner", "collector"
- "features": liste de 2 à 6 mécaniques courtes (strings)

Description :
\"\"\"{description}\"\"\"

Réponds uniquement par le JSON."""


DESIGN_DOC_SYSTEM = (
    "Tu es game designer. Tu rédiges des documents clairs et concis en français, "
    "au format Markdown."
)


def design_doc_prompt(spec: GameSpec) -> str:
    return f"""Rédige un court document de game design (Markdown, ~250 mots) pour ce jeu :

- Titre : {spec.title}
- Moteur : {spec.engine.value}
- Dimension : {spec.dimension.value}
- Genre : {spec.genre}
- Description : {spec.description or "(libre)"}

Structure attendue : ## Pitch, ## Boucle de gameplay, ## Contrôles,
## Progression, ## Idées d'extension. Reste réaliste pour un développeur solo."""
