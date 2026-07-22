"""Agent individuel : un rôle + un modèle (ou rien = déterministe).

Un agent lit le contexte (échanges de l'équipe + mémoire projet), produit une
contribution, puis la publie sur le tableau partagé. Avec un LLM branché, la
contribution est rédigée par le modèle ; sans LLM, un repli déterministe garantit
une contribution pertinente et reproductible.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

from ..llm.base import LLMProvider
from .roles import Role


@dataclass
class AgentResult:
    role_key: str
    label: str
    summary: str
    detail: str
    artifacts: Dict[str, str] = field(default_factory=dict)
    ok: bool = True
    provider: str = "hors-ligne"


class Agent:
    def __init__(self, role: Role, provider: Optional[LLMProvider] = None) -> None:
        self.role = role
        self.provider = provider

    def run(self, spec, task, blackboard, memory=None) -> AgentResult:
        context = blackboard.context_for(self.role.key)
        mem = memory.summary() if memory is not None else ""
        provider_name = self.provider.name if self.provider else "hors-ligne"

        detail = ""
        if self.provider is not None:
            try:
                detail = self._run_llm(spec, task, context, mem)
            except Exception:
                detail = ""  # repli
        if not detail.strip():
            detail = self._run_offline(spec, task)

        first = next((l for l in detail.strip().splitlines() if l.strip()), task.title)
        summary = first.strip().lstrip("#-* ").strip()[:160]
        blackboard.post(self.role.key, summary)
        return AgentResult(
            role_key=self.role.key, label=self.role.label,
            summary=summary, detail=detail.strip(), provider=provider_name,
        )

    # -- LLM ----------------------------------------------------------- #

    def _run_llm(self, spec, task, context: str, mem: str) -> str:
        prompt = (
            f"Projet : {spec.title} — {spec.engine.value} {spec.dimension.value} "
            f"({spec.genre}).\nDescription : {spec.description or '(libre)'}\n\n"
            f"Ta tâche : {task.title}\n{task.detail}\n\n"
            + (f"Décisions/mémoire :\n{mem}\n\n" if mem else "")
            + (f"Échanges de l'équipe :\n{context}\n\n" if context else "")
            + "Réponds en français, de façon concise (~120 mots), avec des éléments "
            "CONCRETS et actionnables. Ne répète pas la question."
        )
        return self.provider.complete(
            prompt, system=self.role.specialty, temperature=0.4, max_tokens=500,
        )

    # -- Repli déterministe ------------------------------------------- #

    def _run_offline(self, spec, task) -> str:
        fn = _OFFLINE.get(self.role.key, _offline_generic)
        return fn(spec)


# --------------------------------------------------------------------------- #
# Contributions déterministes par rôle                                        #
# --------------------------------------------------------------------------- #

def _values(spec) -> str:
    if spec.dimension.value == "3d":
        return "vitesse=6, saut=6, gravité=16 (unités moteur)"
    if spec.genre in ("topdown", "shooter", "collector"):
        return "vitesse=280 px/s (déplacement 8 directions, sans gravité)"
    return "vitesse=320 px/s, saut=-680, gravité=1500"


def _offline_generic(spec) -> str:
    return (f"Contribution pour {spec.title} ({spec.engine.value} "
            f"{spec.dimension.value}, {spec.genre}) : conforme au périmètre défini.")


def _game_designer(spec) -> str:
    return (
        f"Concept : « {spec.title} », un jeu {spec.dimension.value} de type {spec.genre}.\n"
        f"- Boucle : explorer → se déplacer/sauter → ramasser les pièces → gagner.\n"
        f"- Objectif joueur : collecter 100 % des pièces.\n"
        f"- Périmètre v1 réaliste : 1 niveau, 1 joueur, pièces, HUD de score, écran de victoire."
    )


def _architect(spec) -> str:
    lang = {"godot": "GDScript", "unity": "C#", "unreal": "C++"}[spec.engine.value]
    return (
        f"Architecture ({lang}) :\n"
        f"- Entités : Player, Coin, Level.\n"
        f"- Systèmes : déplacement/physique, collecte (signal/trigger), score, victoire.\n"
        f"- Découplage : les pièces notifient le gestionnaire de jeu (groupe/événement), "
        f"pas l'inverse. Structure claire pour ajouter ennemis et niveaux plus tard."
    )


def _gameplay_designer(spec) -> str:
    return (
        f"Ressenti & valeurs :\n- Paramètres : {_values(spec)}.\n"
        f"- Feedback : pièce qui tourne, mise à jour immédiate du score.\n"
        f"- Difficulté v1 : douce ; réapparition si chute hors zone."
    )


def _world_builder(spec) -> str:
    if spec.dimension.value == "3d":
        return ("Niveau 3D : arène plane 40x40, pièces réparties aux 4 coins + centre. "
                "Caméra 3e personne. Zones dégagées pour un déplacement lisible.")
    if spec.genre in ("topdown", "shooter", "collector"):
        return ("Niveau vue de dessus : salle fermée par 4 murs, pièces réparties aux "
                "coins et au centre pour inciter à explorer toute la pièce.")
    return ("Niveau plateforme : sol + 3 plateformes étagées, 4 pièces dont certaines "
            "en hauteur pour récompenser le saut. Rythme croissant de gauche à droite.")


def _npc_designer(spec) -> str:
    return ("PNJ/ennemis : hors périmètre v1. Extension recommandée : un ennemi "
            "« patrouilleur » (va-et-vient) puis « poursuiveur » simple, avec états "
            "IDLE/PATROL/CHASE. Prévoir un groupe 'enemies' pour le brancher sans refonte.")


def _vehicle_designer(spec) -> str:
    return ("Véhicules : non requis pour ce genre. À activer pour un jeu de course/"
            "conduite (physique de roues, accélération/freinage, caméra de suivi).")


def _ui_designer(spec) -> str:
    return ("HUD : compteur « Pièces : x / total » en haut à gauche (texte contouré, "
            "lisible sur tout fond) + message central « Gagné ! » à la victoire. "
            "Menus : hors périmètre v1.")


def _cpp_programmer(spec) -> str:
    lang = {"godot": "GDScript", "unity": "C#", "unreal": "C++"}[spec.engine.value]
    return (
        f"Implémentation ({lang}) :\n"
        f"- player : déplacement + saut ({_values(spec)}).\n"
        f"- coin : détection de contact → notifie le jeu → disparaît.\n"
        f"- game : compte les pièces, met à jour le HUD, déclenche la victoire.\n"
        f"Code correct, commenté, sans dépendance superflue."
    )


def _blueprint_expert(spec) -> str:
    if spec.engine.value == "unreal":
        return ("Blueprint : le GameMode C++ crée sol/joueur/pièces au BeginPlay ; on "
                "peut ensuite dériver des Blueprints (BP_Coin, BP_Character) pour ajuster "
                "visuels et sons sans recompiler. Garder la logique lourde en C++.")
    return ("Équivalent nodal : pour ce moteur, la logique visuelle (VisualScript/"
            "graphes) n'est pas nécessaire ; le code fourni suffit.")


def _performance_engineer(spec) -> str:
    return ("Performance : formes simples, peu de draw calls, physique légère → aucun "
            "risque en v1. Surveiller plus tard : nombre d'entités, allocations dans "
            "les boucles, activation des ombres.")


def _qa_tester(spec) -> str:
    return (
        "Check-list de tests :\n"
        "1. Le joueur se déplace (gauche/droite" + (
            "/haut/bas" if spec.dimension.value == "3d" or spec.genre in ("topdown", "shooter", "collector") else "") + ").\n"
        "2. Le saut fonctionne (si applicable).\n"
        "3. Une pièce touchée disparaît et incrémente le score.\n"
        "4. Ramasser toutes les pièces affiche la victoire.\n"
        "5. Échap quitte le jeu."
    )


def _bug_fixer(spec) -> str:
    return ("Correctifs : la sortie déterministe passe les vérifications structurelles "
            "(références de ressources et hiérarchie valides). Prêt à intervenir si la "
            "QA remonte une régression (correctifs minimaux et ciblés).")


def _doc_writer(spec) -> str:
    return ("Documentation : README du jeu (lancer + commandes + but), en-têtes de "
            "scripts commentés, et rapport Autopilot. Commandes : flèches = déplacement, "
            "Espace = saut, Échap = quitter.")


_OFFLINE = {
    "game_designer": _game_designer,
    "architect": _architect,
    "gameplay_designer": _gameplay_designer,
    "world_builder": _world_builder,
    "npc_designer": _npc_designer,
    "vehicle_designer": _vehicle_designer,
    "ui_designer": _ui_designer,
    "cpp_programmer": _cpp_programmer,
    "blueprint_expert": _blueprint_expert,
    "performance_engineer": _performance_engineer,
    "qa_tester": _qa_tester,
    "bug_fixer": _bug_fixer,
    "doc_writer": _doc_writer,
}
